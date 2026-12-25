#!/usr/bin/env python3
"""
Setup verification script - checks if everything is ready to run.
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Check Python version >= 3.10."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10+ required")
        print(f"   Current: Python {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_venv():
    """Check if virtual environment exists."""
    venv_path = Path(".venv")
    if not venv_path.exists():
        print("❌ Virtual environment not found")
        print("   Run: python3 -m venv .venv")
        return False
    print("✅ Virtual environment exists")
    return True


def check_env_file():
    """Check if .env file exists."""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found")
        print("   Run: cp .env.example .env")
        print("   Then: Edit .env and add your OPENAI_API_KEY")
        return False
    print("✅ .env file exists")
    
    # Check if API key is set
    with open(env_path) as f:
        content = f.read()
        if "YOUR_KEY_HERE" in content or "OPENAI_API_KEY=" not in content:
            print("⚠️  OPENAI_API_KEY may not be configured")
            print("   Edit .env and add your actual API key")
            return False
    
    print("✅ OPENAI_API_KEY appears to be set")
    return True


def check_dependencies():
    """Check if dependencies are installed."""
    try:
        import fastapi
        import uvicorn
        import pydantic
        import openai
        print("✅ Core dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e.name}")
        print("   Run: source .venv/bin/activate && pip install -r requirements.txt")
        return False


def check_directories():
    """Check if required directories exist."""
    required = ["app", "data", "research", "scientific_papers"]
    missing = []
    
    for dir_name in required:
        if not Path(dir_name).exists():
            missing.append(dir_name)
    
    if missing:
        print(f"❌ Missing directories: {', '.join(missing)}")
        return False
    
    print("✅ Required directories exist")
    return True


def check_research_files():
    """Check if research files are present."""
    research_files = [
        "fitnessAI one.txt",
        "diet bs.txt",
        "economic lies.txt",
    ]
    
    missing = []
    for file_name in research_files:
        # Support both legacy root placement and canonical research/ placement.
        if not Path(file_name).exists() and not (Path("research") / file_name).exists():
            missing.append(file_name)
    
    if missing:
        print(f"⚠️  Missing research files: {', '.join(missing)}")
        print("   These are optional but recommended for full functionality")
        return True  # Not critical
    
    print("✅ Research files present")
    return True


def check_rag_index():
    """Check if RAG index exists."""
    index_path = Path("data/db/rag_index.sqlite")
    if not index_path.exists():
        print("⚠️  RAG index not built yet")
        print("   Run: ./run.sh --index")
        return True  # Not critical for setup check
    
    print("✅ RAG index exists")
    return True


def main():
    """Run all checks."""
    print("=" * 60)
    print("FITNESS COACH - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Virtual Environment", check_venv),
        (".env File", check_env_file),
        ("Dependencies", check_dependencies),
        ("Directories", check_directories),
        ("Research Files", check_research_files),
        ("RAG Index", check_rag_index),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\nChecking {name}...")
        result = check_func()
        results.append((name, result))
    
    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print()
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print()
        print("🎉 All checks passed! Ready to run.")
        print()
        print("Next steps:")
        print("  1. ./run.sh --index  (build knowledge base)")
        print("  2. ./run.sh --cli    (test via CLI)")
        print("  3. ./run.sh          (start API server)")
        return 0
    else:
        print()
        print("⚠️  Some checks failed. Fix issues above before running.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
