from typing import Dict, List, Set
from app.core.registry.skill_registry import get_global_registry
import structlog

logger = structlog.get_logger()

SKILL_DEPENDENCIES: Dict[str, List[str]] = {
    "OCR": ["PDFReader"], "Summarization": [], "Translation": [], "FactChecker": [],
    "SQLQueryGen": [], "EmailSender": ["Summarization"], "SlideGenerator": ["Summarization"],
    "CodeGeneration": [], "WebSearch": [], "ImageCaptioning": [], "SpeechToText": [], "PDFReader": [],
}

class DAGBuilder:
    def __init__(self):
        self.registry = get_global_registry()

    def build(self, required_skills: List[str], intent: Dict, constraints: Dict = None) -> Dict:
        constraints = constraints or {}
        all_skills = self._resolve_dependencies(required_skills)
        nodes = {}
        for skill_name in all_skills:
            skill = self.registry.get_skill(skill_name)
            if not skill:
                continue
            nodes[skill_name] = {
                "id": skill_name, "skill_name": skill_name,
                "category": skill.metadata.category, "description": skill.metadata.description,
                "selected_model": self._select_model(skill, constraints),
                "estimated_cost": skill.metadata.estimated_cost_per_call,
                "estimated_latency_ms": skill.metadata.estimated_latency_ms,
                "depends_on": [d for d in SKILL_DEPENDENCIES.get(skill_name, []) if d in all_skills],
                "status": "pending", "output": None,
            }
        edges = [{"from": dep, "to": s} for s, node in nodes.items() for dep in node["depends_on"] if dep in nodes]
        parallel_groups = self._compute_groups(nodes, edges)
        total_cost = sum(n["estimated_cost"] for n in nodes.values())
        total_latency = sum(max((nodes[s]["estimated_latency_ms"] for s in g if s in nodes), default=0) for g in parallel_groups)
        return {"nodes": nodes, "edges": edges, "parallel_groups": parallel_groups,
                "total_estimated_cost_usd": round(total_cost, 6),
                "total_estimated_latency_ms": total_latency, "skill_count": len(nodes)}

    def _resolve_dependencies(self, skills: List[str]) -> List[str]:
        resolved = set(skills)
        changed = True
        while changed:
            changed = False
            for skill in list(resolved):
                for dep in SKILL_DEPENDENCIES.get(skill, []):
                    if dep not in resolved:
                        resolved.add(dep); changed = True
        return list(resolved)

    def _compute_groups(self, nodes: Dict, edges: List[Dict]) -> List[List[str]]:
        deps: Dict[str, Set[str]] = {n: set() for n in nodes}
        for e in edges:
            if e["to"] in deps and e["from"] in nodes:
                deps[e["to"]].add(e["from"])
        completed: Set[str] = set()
        groups = []
        remaining = set(nodes.keys())
        while remaining:
            ready = {s for s in remaining if deps[s].issubset(completed)}
            if not ready:
                groups.append(list(remaining)); break
            groups.append(list(ready)); completed.update(ready); remaining -= ready
        return groups

    def _select_model(self, skill, constraints: Dict) -> str:
        budget = constraints.get("budget_usd", 0.10)
        quality = constraints.get("quality_priority", 0.5)
        if quality > 0.7 and budget > 0.05:
            return skill.metadata.primary_model
        return skill.metadata.fallback_model or skill.metadata.primary_model

_dag_builder = None
def get_dag_builder() -> DAGBuilder:
    global _dag_builder
    if _dag_builder is None:
        _dag_builder = DAGBuilder()
    return _dag_builder