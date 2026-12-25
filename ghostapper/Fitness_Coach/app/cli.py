"""Command-line interface for testing the Fitness Coach agent."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from app.agents.fitness_coach_v2 import run_chat_with_brain_and_memory
from app.config import get_settings


def print_banner():
    """Print CLI banner."""
    print("=" * 70)
    print("FITNESS COACH - Complete AI Health Assistant")
    print("Citation gate enforced - zero hallucination guaranteed")
    print("=" * 70)
    print()
    print("FEATURES:")
    print("  🍖 Nutrition: Macro calculations, food approval, meal planning")
    print("  💪 Workouts: Exercise generation, progression tracking")
    print("  📖 Knowledge: Research-backed answers with citations")
    print()
    print("Type 'quit' or 'exit' to stop")
    print("Type 'help' for all features")
    print("=" * 70)
    print()


def print_help():
    """Print help message."""
    print()
    print("AVAILABLE FEATURES:")
    print()
    print("📖 KNOWLEDGE Q&A (with citations):")
    print("  • Why are seed oils toxic?")
    print("  • What is the Energy Model of insulin resistance?")
    print("  • How did the McGovern Committee affect American diet?")
    print()
    print("🍖 NUTRITION TOOLS:")
    print("  • Calculate my protein target (I'm 90kg, moderately active)")
    print("  • Calculate my macros (90kg, 180cm, 35yo, male, moderate activity)")
    print("  • Is ribeye steak carnivore approved?")
    print("  • Track macros for: ribeye steak, eggs, bacon")
    print("  • Suggest a meal (70g protein, 20 minutes, air fryer)")
    print()
    print("💪 WORKOUT TOOLS:")
    print("  • Generate a workout (in-cab, 15 minutes)")
    print("  • Generate a workout (parking lot, 30 minutes, full body)")
    print("  • List all exercises")
    print("  • List in-cab exercises")
    print("  • How do I progress from beginner push-ups?")
    print()
    print("The agent will automatically use the right tools based on your question!")
    print()


async def main():
    """Run CLI chat loop."""
    print_banner()
    
    # Load settings
    try:
        settings = get_settings()
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        print("Make sure .env file exists with OPENAI_API_KEY")
        sys.exit(1)
    
    # Check if RAG index exists
    if not settings.rag_db_path.exists():
        print(f"⚠️  WARNING: RAG index not found at {settings.rag_db_path}")
        print("Run indexing first:")
        print("  python -m app.rag.indexer")
        print("  OR")
        print("  curl -X POST http://localhost:8000/api/index")
        print()
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
        print()
    
    # Chat loop
    while True:
        try:
            user_input = input("\n🧑 You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["quit", "exit", "q"]:
                print("\n👋 Goodbye!")
                break
            
            if user_input.lower() == "help":
                print_help()
                continue
            
            # Run chat with app brain and memory
            print("\n🤖 Agent: ", end="", flush=True)
            
            result = await run_chat_with_brain_and_memory(
                message=user_input,
                settings=settings,
                runtime_mode=settings.default_chat_mode,
            )
            
            if result["success"]:
                print(result["reply"])
                
                # Show tools used
                if result.get("tools_used"):
                    print(f"\n🔧 Tools Used:")
                    for tool in result["tools_used"]:
                        print(f"   • {tool['name']}({', '.join(f'{k}={v}' for k, v in tool['args'].items())})")
                
                # Show chunks used
                if result.get("chunks_used") and len(result["chunks_used"]) > 0:
                    print(f"\n📚 Sources: {', '.join(result['chunks_used'][:3])}")
                    if len(result['chunks_used']) > 3:
                        print(f"   ... and {len(result['chunks_used']) - 3} more")
                
                # Show metadata
                if result.get("metadata"):
                    meta = result["metadata"]
                    tools_called = meta.get('tools_called', 0)
                    recent_chat = meta.get('recent_chat_count', 0)
                    memory_count = meta.get('memory_count', 0)
                    
                    print(f"\n📊 Stats:")
                    if tools_called > 0:
                        print(f"   Tools: {tools_called}")
                    print(f"   RAG Chunks: {meta.get('chunks_count', 0)} (similarity: {meta.get('max_similarity', 0):.3f})")
                    print(f"   Recent Chat: {recent_chat} messages")
                    if memory_count > 0:
                        print(f"   Relevant Memory: {memory_count} snippets")
            
            else:
                print(f"❌ {result['reply']}")
                if result.get("reason"):
                    print(f"\n⚠️  Reason: {result['reason']}")
                if result.get("metadata"):
                    print(f"   Metadata: {result['metadata']}")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
