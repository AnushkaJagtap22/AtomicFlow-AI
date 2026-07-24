#!/usr/bin/env python3
"""
AtomicFlow AI — Quick Start Script
Run this script to start the backend locally without Docker.
"""
import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(ROOT, "backend")

def run():
    print("\n⚡ AtomicFlow AI — Local Backend Startup")
    print("=" * 50)

    # Check Python version
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ required")
        sys.exit(1)

    # Install dependencies
    print("\n📦 Installing dependencies...")
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"],
        cwd=BACKEND, check=True
    )

    # Create .env if not exists
    env_file = os.path.join(ROOT, ".env")
    if not os.path.exists(env_file):
        import shutil
        shutil.copy(os.path.join(ROOT, ".env.example"), env_file)
        print("✅ Created .env from .env.example")

    print("\n🚀 Starting AtomicFlow AI backend on http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("   Press Ctrl+C to stop\n")

    # Start the server
    os.environ.setdefault("DEMO_MODE", "true")
    subprocess.run(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--host", "0.0.0.0", "--port", "8000", "--reload"],
        cwd=BACKEND
    )

if __name__ == "__main__":
    run()
