import asyncio
import time
from datetime import datetime
from typing import Dict, Any, List
from app.core.orchestration.task_store import get_task_store
from app.core.streaming.ws_manager import get_ws_manager
from app.core.intent.analyzer import IntentAnalyzer
from app.core.router.dag_builder import DAGBuilder
from app.core.registry.skill_registry import get_global_registry
from app.core.feedback.feedback_engine import get_feedback_engine
import structlog

logger = structlog.get_logger()


async def run_task_pipeline(task_id: str, raw_input: str, constraints: Dict = None):
    store = get_task_store()
    ws = get_ws_manager()
    constraints = constraints or {}
    start_time = time.perf_counter()

    try:
        # ── Phase 1: Intent Analysis ──────────────────────────────────────────
        store.update_task(task_id, {"status": "routing"})
        await ws.broadcast(task_id, {
            "type": "status_update", "status": "routing", "message": "Analyzing intent..."
        })

        analyzer = IntentAnalyzer()
        intent = await analyzer.analyze(raw_input)
        store.update_task(task_id, {"intent": intent})
        await ws.broadcast(task_id, {
            "type": "intent_detected",
            "skills": intent["skills"],
            "confidence": intent["confidence"],
            "description": intent.get("description", ""),
        })
        await asyncio.sleep(0.3)

        # ── Phase 2: DAG Construction ─────────────────────────────────────────
        dag_builder = DAGBuilder()
        dag = dag_builder.build(intent["skills"], intent, constraints)
        store.update_task(task_id, {"dag": dag, "status": "routing"})
        await ws.broadcast(task_id, {
            "type": "dag_ready",
            "dag": dag,
            "estimated_cost": dag["total_estimated_cost_usd"],
            "estimated_latency_ms": dag["total_estimated_latency_ms"],
            "skill_count": dag["skill_count"],
        })
        await asyncio.sleep(0.2)

        # ── Phase 3: Parallel Skill Execution ─────────────────────────────────
        store.update_task(task_id, {"status": "running"})
        await ws.broadcast(task_id, {
            "type": "status_update", "status": "running", "message": "Executing atomic skills..."
        })

        registry = get_global_registry()
        skill_outputs: Dict[str, Any] = {}
        all_executions = []
        total_tokens = 0
        total_cost = 0.0

        for group_idx, group in enumerate(dag["parallel_groups"]):
            await ws.broadcast(task_id, {
                "type": "group_started",
                "group_idx": group_idx,
                "skills": group,
                "parallel": len(group) > 1,
            })

            # Mark all skills in this group as running
            for skill_name in group:
                if skill_name in dag["nodes"]:
                    dag["nodes"][skill_name]["status"] = "running"
                await ws.broadcast(task_id, {
                    "type": "skill_started",
                    "skill": skill_name,
                    "group": group_idx,
                    "model": dag["nodes"].get(skill_name, {}).get("selected_model", ""),
                })

            async def execute_skill(skill_name: str):
                skill = registry.get_skill(skill_name)
                if not skill:
                    return skill_name, None
                node = dag["nodes"].get(skill_name, {})
                context = {"model": node.get("selected_model", skill.metadata.primary_model)}
                # Build inputs from previous skill outputs
                inputs = {"text": raw_input}
                for prev_output in skill_outputs.values():
                    if prev_output and isinstance(prev_output, dict):
                        inputs.update(prev_output)
                result = await skill.execute_with_metrics(inputs, context)
                return skill_name, result

            # Execute group in parallel
            tasks = [execute_skill(s) for s in group]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for item in results:
                if isinstance(item, Exception):
                    logger.error("Skill execution failed", error=str(item))
                    continue
                skill_name, result = item
                if result is None:
                    continue

                skill_outputs[skill_name] = result.output or {}
                total_tokens += result.tokens_in + result.tokens_out
                total_cost += result.cost_usd

                # Update DAG node state
                dag["nodes"][skill_name].update({
                    "status": "completed" if result.success else "failed",
                    "output": result.output,
                    "actual_latency_ms": result.latency_ms,
                    "actual_cost_usd": result.cost_usd,
                    "tokens": result.tokens_in + result.tokens_out,
                    "model_used": result.model_used,
                })

                exec_record = {
                    "skill_name": skill_name,
                    "status": "completed" if result.success else "failed",
                    "model_used": result.model_used,
                    "tokens_in": result.tokens_in,
                    "tokens_out": result.tokens_out,
                    "cost_usd": result.cost_usd,
                    "latency_ms": result.latency_ms,
                    "parallel_group": group_idx,
                }
                all_executions.append(exec_record)
                store.add_execution(task_id, exec_record)

                await ws.broadcast(task_id, {
                    "type": "skill_completed",
                    "skill": skill_name,
                    "group": group_idx,
                    "success": result.success,
                    "tokens": result.tokens_in + result.tokens_out,
                    "cost": result.cost_usd,
                    "latency_ms": result.latency_ms,
                    "model": result.model_used,
                    "output_preview": str(result.output)[:200] if result.output else None,
                    "total_tokens_so_far": total_tokens,
                    "total_cost_so_far": round(total_cost, 6),
                    "dag": dag,
                })

            await asyncio.sleep(0.1)

        # ── Phase 4: Result Composition ───────────────────────────────────────
        result_text = _compose_result(raw_input, skill_outputs, intent["skills"])
        total_latency = int((time.perf_counter() - start_time) * 1000)

        final_result = {
            "summary": result_text,
            "skill_outputs": skill_outputs,
            "execution_count": len(all_executions),
        }

        store.update_task(task_id, {
            "status": "done",
            "result": final_result,
            "total_cost_usd": round(total_cost, 6),
            "total_tokens": total_tokens,
            "total_latency_ms": total_latency,
            "dag": dag,
            "completed_at": datetime.utcnow().isoformat(),
        })

        await ws.broadcast(task_id, {
            "type": "task_completed",
            "result": final_result,
            "total_cost_usd": round(total_cost, 6),
            "total_tokens": total_tokens,
            "total_latency_ms": total_latency,
            "execution_count": len(all_executions),
            "dag": dag,
        })

        # ── Phase 5: Feedback Recording ───────────────────────────────────────
        get_feedback_engine().record_execution(
            task_id=task_id,
            intent=intent,
            skills_used=intent["skills"],
            cost=total_cost,
            latency=total_latency,
            success=True,
        )
        logger.info("Task pipeline complete", task_id=task_id,
                    cost=round(total_cost, 6), latency_ms=total_latency,
                    skills=len(all_executions))

    except Exception as e:
        logger.error("Task pipeline failed", task_id=task_id, error=str(e))
        store.update_task(task_id, {"status": "failed", "error": str(e)})
        await ws.broadcast(task_id, {"type": "error", "message": str(e), "task_id": task_id})


def _compose_result(raw_input: str, skill_outputs: Dict, skills: List[str]) -> str:
    """Compose a human-readable markdown result from all skill outputs."""
    parts = [
        f"## AtomicFlow AI — Task Complete\n",
        f"**Input:** {raw_input}\n",
        f"**Skills Executed:** {', '.join(skills)}\n",
    ]

    for skill_name, output in skill_outputs.items():
        if not output:
            continue
        parts.append(f"\n### {skill_name}")
        if isinstance(output, dict):
            for k, v in output.items():
                if v is None:
                    continue
                if isinstance(v, str) and len(v) > 5:
                    parts.append(f"**{k.replace('_', ' ').title()}:** {v[:600]}")
                elif isinstance(v, list):
                    parts.append(f"**{k.replace('_', ' ').title()}:** {len(v)} items")
                elif not isinstance(v, dict):
                    parts.append(f"**{k.replace('_', ' ').title()}:** {v}")
        else:
            parts.append(str(output)[:400])

    return "\n".join(parts)
