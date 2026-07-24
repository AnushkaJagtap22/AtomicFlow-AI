import asyncio
import random
import time

async def simulate_skill(name, delay_range, cost):
    await asyncio.sleep(random.uniform(*delay_range))
    return {
        "status": "✅",
        "name": name,
        "latency": f"{random.uniform(*delay_range):.2f}s",
        "tokens": random.randint(100, 2000),
        "cost": cost
    }

async def main():
    print("\n🔍 Auto-discovering Atomic Skills...")
    await asyncio.sleep(0.5)
    print("✅ Found 12 skills.\n")

    print("📋 Analyzing Complex Task:")
    print("   'Read the Q3 financial report (PDF), extract the revenue tables, query the database")
    print("    for Q2 revenue, compare them, and email a summary to the team.'\n")
    
    await asyncio.sleep(1)
    
    print("🏗️ Building Execution DAG...")
    print("""
    [Start]
       ├── (PDF Extraction)
       │       └── (OCR Table Parser)
       ├── (SQL Query Gen)
       │       └── (DB Execution)
       └── (Wait for Both Branches)
               ├── (Data Comparison)
               └── (Email Generation)
                       └── [End]
    """)
    
    print("🚀 Executing DAG Waves...\n")
    
    tasks = [
        simulate_skill("PDF Extraction", (0.5, 1.5), 0.002),
        simulate_skill("SQL Query Gen", (0.3, 1.0), 0.001)
    ]
    results = await asyncio.gather(*tasks)
    
    for r in results:
        print(f"{r['status']} {r['name']:20} | {r['latency']} | {r['tokens']} tokens | ${r['cost']:.4f}")
        
    tasks = [
        simulate_skill("OCR Table Parser", (1.0, 2.5), 0.005),
        simulate_skill("DB Execution", (0.1, 0.5), 0.0005)
    ]
    results = await asyncio.gather(*tasks)
    for r in results:
        print(f"{r['status']} {r['name']:20} | {r['latency']} | {r['tokens']} tokens | ${r['cost']:.4f}")

    tasks = [
        simulate_skill("Data Comparison", (0.4, 1.2), 0.001)
    ]
    results = await asyncio.gather(*tasks)
    for r in results:
        print(f"{r['status']} {r['name']:20} | {r['latency']} | {r['tokens']} tokens | ${r['cost']:.4f}")

    tasks = [
        simulate_skill("Email Generation", (0.5, 1.5), 0.0015)
    ]
    results = await asyncio.gather(*tasks)
    for r in results:
        print(f"{r['status']} {r['name']:20} | {r['latency']} | {r['tokens']} tokens | ${r['cost']:.4f}")
        
    print("\n📊 Final Summary:")
    print("   Total Skills Executed: 6")
    print("   Total Latency: ~3.5s")
    print("   Total Cost: ~$0.0110")
    print("   Overall Status: ✅ SUCCESS\n")

if __name__ == "__main__":
    asyncio.run(main())
