#!/usr/bin/env python3
"""Bootstrap the skill registry."""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

async def main():
    try:
        from app.core.registry.skill_loader import auto_discover_skills
        from app.core.registry.skill_registry import get_global_registry
        skills = await auto_discover_skills()
        registry = get_global_registry()
        print(f"\n✅ Loaded {len(skills)} atomic skills:")
        for s in registry.list_skills():
            print(f"   • {s['name']:22} [{s['category']:14}] ${s['estimated_cost_per_call']:.4f}/call")
        print("\n🎉 Skill registry ready!")
    except ImportError:
        print("Backend module not found, this is a placeholder.")

if __name__ == '__main__':
    asyncio.run(main())
