import sys, asyncio, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

os.environ.setdefault('DEMO_MODE', 'true')

async def test():
    from app.config import get_settings
    from app.core.registry.skill_loader import auto_discover_skills
    from app.core.intent.analyzer import IntentAnalyzer
    from app.core.router.dag_builder import DAGBuilder

    settings = get_settings()
    print(f'[CONFIG] DEMO_MODE={settings.DEMO_MODE}')

    skills = await auto_discover_skills()
    print(f'[REGISTRY] {len(skills)} atomic skills loaded:')
    from app.core.registry.skill_registry import get_global_registry
    for s in get_global_registry().list_skills():
        print(f'   • {s["name"]:<22} [{s["category"]:<14}] ${s["estimated_cost_per_call"]:.4f}/call')

    print()
    analyzer = IntentAnalyzer()
    query = 'Read a PDF invoice, summarize it, generate SQL, and send email report'
    intent = await analyzer.analyze(query)
    skills_detected = intent['skills']
    print(f'[INTENT] Query: "{query}"')
    print(f'[INTENT] Skills: {skills_detected}')
    print(f'[INTENT] Confidence: {intent["confidence"]}')

    dag = DAGBuilder().build(skills_detected, intent, {})
    print(f'[DAG] Nodes: {list(dag["nodes"].keys())}')
    print(f'[DAG] Parallel groups: {dag["parallel_groups"]}')
    print(f'[DAG] Estimated cost: ${dag["total_estimated_cost_usd"]}')
    print(f'[DAG] Estimated latency: {dag["total_estimated_latency_ms"]}ms')

    print()
    print('=' * 50)
    print('ALL SYSTEMS GO! Backend is ready to serve.')
    print('Run: uvicorn app.main:app --reload (from backend/)')

asyncio.run(test())
