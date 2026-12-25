"""App Brain - Contextual knowledge about the Fitness Coach app."""

from __future__ import annotations

from pathlib import Path

from app.config import Settings


APP_BRAIN_SUMMARY = """\
App Map Summary
- Runs locally from ~/Desktop/Fitness_Coach/run.sh
- Web UI lives at http://127.0.0.1:8000
- Left panel: Chat interface for all questions
- Right panel: Conversation stats, recent tools, recent sources
- Features: Nutrition tools, workout generation, research Q&A with citations
"""


APP_BRAIN_SECTIONS = {
    "run": """\
Run the app
1) Open a terminal.
2) Run: ~/Desktop/Fitness_Coach/run.sh
3) Open: http://127.0.0.1:8000
4) Start chatting in the web interface.
""",
    "nutrition": """\
Nutrition tools
I can help you with:
- Calculate BMR (basal metabolic rate) using Mifflin-St Jeor equation
- Calculate TDEE (total daily energy expenditure) with activity levels
- Calculate protein targets (1.2-1.6g per kg bodyweight)
- Calculate complete macros (protein/fat/carbs/calories)
- Approve foods for carnivore or keto compliance
- Track macros for multiple foods
- Suggest meals based on time available and equipment

Examples:
- "Calculate my protein target. I'm 90kg, moderately active"
- "Calculate my macros. 90kg, 180cm, 35yo, male, moderate activity"
- "Is ribeye steak carnivore approved?"
- "Track macros for: ribeye steak, eggs, bacon"
- "Suggest a meal. 70g protein, 20 minutes, air fryer"
""",
    "workouts": """\
Workout tools
I can help you with:
- Generate workouts based on location (in-cab, catwalk, parking lot)
- Generate workouts based on duration (5-60 minutes)
- Filter by equipment (none, resistance bands)
- Filter by difficulty (beginner, intermediate, advanced)
- List available exercises with filters
- Suggest exercise progressions
- Calculate workout volume

Examples:
- "Generate a workout. In-cab, 15 minutes"
- "Generate a workout. Parking lot, 30 minutes, full body"
- "List all exercises"
- "List in-cab exercises"
- "How do I progress from beginner push-ups?"
""",
    "research": """\
Research Q&A with citations
I can answer questions about:
- Seed oils and PUFA toxicity
- Insulin resistance and metabolic health
- Energy Model of metabolism
- Carnivore diet science
- Membrane lipid replacement
- Warburg Effect
- Diet policy history (McGovern Committee, Dietary Guidelines)
- Economic context of food industry

IMPORTANT: Every factual claim MUST cite sources (filename:line-line)
If I don't have evidence in my knowledge base, I will say so clearly.

Examples:
- "Why are seed oils toxic?"
- "What is the Energy Model of insulin resistance?"
- "How did the 1977 McGovern Committee affect American diet?"
- "Explain PUFA accumulation in adipose tissue"
""",
    "citation_gate": """\
Citation enforcement
This app uses a "citation gate" to prevent hallucinations:
1. Every factual claim MUST cite: filename.ext:start-end
2. If no evidence retrieved, I will say: "I don't have sufficient evidence"
3. Source priority: Your research > Scientific papers > USDA data > App code
4. I never guess, speculate, or use general knowledge
5. Citations are validated by code before responses are shown

Violations are automatically REJECTED. This ensures zero hallucination.
""",
    "diet_modes": """\
Diet modes
Two diet modes supported:
1. Strict Carnivore (default)
   - Animal foods only
   - Zero carbs
   - Approved: meat, fish, eggs, butter, cheese, heavy cream
   - Forbidden: all plants, seed oils, grains, sugar

2. Keto (transitional)
   - Low carb (<20g net per day)
   - Allows low-carb vegetables
   - Approved: carnivore foods + avocado, spinach, broccoli, olive oil, almonds
   - Forbidden: grains, sugar, seed oils, high-carb foods

Use diet_mode parameter in nutrition tools to specify.
""",
    "truck_driver": """\
Truck driver focus
This app is designed for commercial truck drivers:
- Limited cooking equipment (air fryer, slow cooker, hot plate)
- Limited exercise space (in-cab, catwalk, parking lot)
- Time constraints (5-60 minute workouts)
- No gym required
- Bodyweight and resistance band exercises
- Quick meal suggestions (10-30 minutes)
- High protein, low carb focus for metabolic health
""",
    "files": """\
Data storage
- data/knowledge/              (research files, papers)
- data/db/rag_index.sqlite     (RAG vector index)
- data/db/chat_memory.sqlite   (conversation memory)
- app/services/nutrition.py    (nutrition calculations)
- app/services/workouts.py     (workout generation)
- app/agents/fitness_coach.py  (main agent brain)
""",
    "errors": """\
Common errors
- Missing OPENAI_API_KEY: app will not start
- RAG index not built: run ./run.sh --index first
- Empty research files: add files to data/knowledge/
- Invalid food name: use exact names from food database
- Invalid location: use in_cab, catwalk, or parking_lot
- Invalid equipment: use none or resistance_bands
""",
}


KEYWORD_MAP = {
    "run": {"run", "start", "launch", "open", "url", "browser", "how do i use"},
    "nutrition": {"nutrition", "macro", "macros", "protein", "calories", "bmr", "tdee", "food", "meal", "eat"},
    "workouts": {"workout", "exercise", "exercises", "training", "fitness", "gym", "movement"},
    "research": {"research", "science", "why", "study", "paper", "evidence", "cite", "source"},
    "citation_gate": {"citation", "hallucination", "verify", "evidence", "sources"},
    "diet_modes": {"diet", "carnivore", "keto", "approved", "allowed", "forbidden"},
    "truck_driver": {"truck", "driver", "driving", "cab", "catwalk", "parking lot", "road", "equipment"},
    "files": {"files", "folder", "where", "data", "database", "db", "storage"},
    "errors": {"error", "fail", "broken", "issue", "not working", "problem"},
}


def _collect_sections(message: str) -> list[str]:
    """Collect relevant app brain sections based on message keywords."""
    lowered = message.lower()
    
    # If asking for general help, return all sections
    if any(phrase in lowered for phrase in {"help", "how do i", "what can you do", "manual", "guide"}):
        return list(APP_BRAIN_SECTIONS.values())
    
    # Collect sections matching keywords
    selected = []
    for key, keywords in KEYWORD_MAP.items():
        if any(word in lowered for word in keywords):
            selected.append(APP_BRAIN_SECTIONS[key])
    
    return selected


def build_app_context(settings: Settings, message: str, rag_db_path: Path) -> str:
    """
    Build contextual app information based on the user's message.
    
    Returns:
        String with app context including:
        - App map summary
        - Relevant feature documentation
        - Live system state
    """
    sections = _collect_sections(message)
    app_map = APP_BRAIN_SUMMARY
    if sections:
        app_map = app_map + "\n\n" + "\n\n".join(sections)
    
    # Count RAG chunks
    rag_chunks = 0
    if rag_db_path.exists():
        import sqlite3
        try:
            conn = sqlite3.connect(str(rag_db_path))
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM chunks")
            rag_chunks = cursor.fetchone()[0]
            conn.close()
        except Exception:
            pass
    
    # Count chat messages
    chat_messages = 0
    chat_db_path = Path("data/db/chat_memory.sqlite")
    if chat_db_path.exists():
        import sqlite3
        try:
            conn = sqlite3.connect(str(chat_db_path))
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM chat_memory")
            chat_messages = cursor.fetchone()[0]
            conn.close()
        except Exception:
            pass
    
    # Live state
    live_state = (
        "Live State\n"
        f"- model: {settings.openai_model}\n"
        f"- embedding_model: {settings.embedding_model}\n"
        f"- rag_chunks_indexed: {rag_chunks}\n"
        f"- chat_messages_stored: {chat_messages}\n"
        f"- citation_gate: ENABLED\n"
        f"- function_tools: 7 available\n"
    )
    
    return f"{app_map}\n\n{live_state}"
