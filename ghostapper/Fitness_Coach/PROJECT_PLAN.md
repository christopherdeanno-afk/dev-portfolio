ARCHIVE NOTE (2026-04-29): This is a historical planning/status artifact and may contain outdated implementation details.
Use README.md, QUICKSTART.md, USER_MANUAL.md, and TECHNICAL_README.md for current behavior.

# Fitness Coach - Complete Implementation Plan

Detailed roadmap for building your self-aware fitness AI.

## Project Status: SCAFFOLDED ✅

**Created**:
- ✅ Directory structure
- ✅ Documentation (README, USER_MANUAL, LAYMAN_GUIDE, TECHNICAL_README, RESEARCH_INDEX)
- ✅ Configuration files (.env.example, requirements.txt, .gitignore)
- ✅ Launch script (run.sh)
- ✅ Research files copied from source

**Next Steps**: Implement core application code (see Phase 1 below)

---

## Implementation Phases

### Phase 1: Core Infrastructure (Priority 1)

#### 1.1 Configuration System
**File**: `app/config.py`

**Purpose**: Centralized settings management

**Implementation**:
```python
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # API Keys
    openai_api_key: str
    
    # Models
    openai_model: str = "gpt-5.5"
    embedding_model: str = "text-embedding-3-small"
    rerank_model: str = "gpt-5.4-mini"
    
    # Paths
    data_dir: Path = Path("data")
    db_dir: Path = Path("data/db")
    rag_db_path: Path = Path("data/db/rag_index.sqlite")
    chat_memory_db_path: Path = Path("data/db/chat_memory.sqlite")
    
    class Config:
        env_file = ".env"
```

**Status**: ⏳ TODO

---

#### 1.2 RAG Indexer
**File**: `app/rag/indexer.py`

**Purpose**: Chunk and embed all knowledge base files

**Key Functions**:
- `build_index()` - Main indexing function
- `_iter_files()` - Walk directory tree
- `_chunk_text()` - Split into 1200-char chunks with 200 overlap
- `_embed_texts()` - Batch embed via OpenAI API
- `RagIndex` class - SQLite storage

**Implementation**: Copy from Budget Coach with modifications:
- Include `research/`, `scientific_papers/`, `recipes/`, `workouts/`
- Add metadata tags (category, diet_mode, equipment_needed)

**Status**: ⏳ TODO

---

#### 1.3 RAG Retriever
**File**: `app/rag/retriever.py`

**Purpose**: Semantic search with reranking

**Key Functions**:
- `retrieve_app_context()` - Main retrieval
- `_cosine_similarity()` - Vector similarity
- `_embed_query()` - Query embedding
- `format_retrieved_chunks()` - Format for prompt injection

**Status**: ⏳ TODO

---

#### 1.4 Chat Memory System
**Files**: `app/rag/chat_index.py`, `app/rag/chat_retriever.py`

**Purpose**: Persistent conversation memory

**Features**:
- Auto-embed every message
- Semantic search over history
- 365-day retention window
- Reranking for relevance

**Status**: ⏳ TODO

---

### Phase 2: Agent System (Priority 1)

#### 2.1 Main Agent
**File**: `app/agents/fitness_coach.py`

**Purpose**: Core AI agent with tools

**Components**:
- `BASE_INSTRUCTIONS` - Identity and rules
- `dynamic_instructions()` - Assemble mega-prompt
- `build_agent()` - Create agent with tools
- `run_chat_message()` - Execute conversation

**Tools to Implement**:
```python
@function_tool
def calculate_protein_target(weight_kg: float) -> dict:
    """1.2-1.6g per kg bodyweight"""
    
@function_tool
def track_macros(food_items: list[str]) -> dict:
    """Sum protein/fat/carbs"""
    
@function_tool
def approve_food(food_name: str, diet_mode: str) -> dict:
    """Check carnivore/keto compliance"""
    
@function_tool
def suggest_meal(time_min: int, equipment: str) -> dict:
    """Generate meal plan"""
    
@function_tool
def generate_workout(location: str, duration: int, equipment: str, level: str) -> dict:
    """Create workout routine"""
```

**Status**: ⏳ TODO

---

#### 2.2 App Brain (Keyword Routing)
**File**: `app/agents/app_brain.py`

**Purpose**: Fast context injection without RAG search

**Keyword Maps**:
- `nutrition` → protein, macros, carnivore, food, meal
- `workout` → exercise, fitness, training, gym
- `cooking` → recipe, air fryer, slow cooker, 12v
- `science` → why, explain, research, study, paper
- `features` → help, capabilities, tools

**Live State Injection**:
- Current model
- RAG chunks indexed
- Chat memory records
- User stats (if provided)

**Status**: ⏳ TODO

---

#### 2.3 Rerankers
**Files**: `app/agents/rag_reranker.py`, `app/agents/memory_reranker.py`

**Purpose**: LLM-based relevance ranking

**Implementation**: Copy from Budget Coach

**Status**: ⏳ TODO

---

### Phase 3: Services (Priority 2)

#### 3.1 Nutrition Service
**File**: `app/services/nutrition.py`

**Functions**:
```python
def calculate_protein_target(weight_kg: float) -> dict:
    """1.2-1.6g per kg"""
    
def calculate_bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """Mifflin-St Jeor equation"""
    
def track_macros(food_items: list[str]) -> dict:
    """Query USDA database, sum macros"""
    
def approve_food(food_name: str, diet_mode: str) -> dict:
    """Check against approved lists"""
    
def suggest_meal(time_min: int, equipment: str, protein_target: float) -> dict:
    """Generate meal from recipes database"""
```

**Status**: ⏳ TODO

---

#### 3.2 Workout Service
**File**: `app/services/workouts.py`

**Functions**:
```python
def generate_workout(location: str, duration: int, equipment: str, level: str) -> dict:
    """Query workout database, build routine"""
    
def list_exercises(category: str, equipment: str) -> list[dict]:
    """Filter exercise database"""
    
def suggest_progression(current_level: str, exercise: str) -> dict:
    """Recommend next difficulty level"""
```

**Status**: ⏳ TODO

---

#### 3.3 Paper Downloader
**File**: `app/services/paper_downloader.py`

**Purpose**: Fetch scientific papers from PubMed/journals

**Functions**:
```python
def download_papers() -> dict:
    """Download all papers listed in RESEARCH_INDEX.md"""
    
def fetch_pmc_article(pmcid: str) -> str:
    """Fetch from PubMed Central API"""
    
def fetch_doi_article(doi: str) -> str:
    """Fetch from journal via DOI"""
    
def pdf_to_text(pdf_path: Path) -> str:
    """Convert PDF to plain text"""
```

**Papers to Download**:
- PMC8707623 (Nicolson MLR)
- PMC4642429 (Nicolson MLR clinical)
- Shanahan Energy Model (Frontiers in Nutrition)
- Guyenet linoleic acid (PMID: 26567190)

**Status**: ⏳ TODO

---

#### 3.4 USDA Converter
**File**: `app/services/usda_converter.py`

**Purpose**: Convert USDA CSV to natural language

**Functions**:
```python
def download_usda_database() -> Path:
    """Download FoodData Central CSV"""
    
def convert_to_natural_language(csv_path: Path) -> list[str]:
    """Convert rows to readable text"""
    
def filter_carnivore_foods() -> list[str]:
    """Extract meat, eggs, seafood, animal fats"""
```

**Output Format**:
```
Food Item: Ribeye Steak, raw
Nutritional Profile per 100g:
- Protein: 24g
- Fat: 22g
- Carbohydrates: 0g
- Calories: 291
Carnivore Status: ✅ Strict Carnivore Approved
```

**Status**: ⏳ TODO

---

### Phase 4: Web Interface (Priority 2)

#### 4.1 FastAPI Backend
**File**: `app/main.py`

**Endpoints**:
```python
GET  /                          # Main UI
GET  /api/status                # System status
POST /api/chat                  # Chat with agent
POST /api/rag/reindex           # Rebuild index
POST /api/papers/download       # Download papers
GET  /api/models                # List available models
POST /api/settings              # Update settings
```

**Status**: ⏳ TODO

---

#### 4.2 HTML Template
**File**: `app/templates/index.html`

**Layout**:
- Left panel: Status, settings, controls
- Right panel: Chat interface
- Model selector dropdown
- Help Mode toggle
- Reindex button

**Status**: ⏳ TODO

---

#### 4.3 JavaScript UI
**File**: `app/static/app.js`

**Features**:
- Chat message handling
- Model selection
- Help mode toggle
- Status updates
- Error handling

**Status**: ⏳ TODO

---

#### 4.4 CSS Styling
**File**: `app/static/app.css`

**Design**: Clean, minimal, functional (copy from Budget Coach)

**Status**: ⏳ TODO

---

### Phase 5: Content Creation (Priority 3)

#### 5.1 Recipe Database
**Location**: `recipes/carnivore/`, `recipes/keto/`

**Files to Create**:
- `air_fryer_ribeye.md`
- `air_fryer_ground_beef.md`
- `air_fryer_bacon_eggs.md`
- `slow_cooker_brisket.md`
- `slow_cooker_chuck_roast.md`
- `slow_cooker_pork_shoulder.md`
- `hot_plate_scrambled_eggs.md`
- `hot_plate_burger_patties.md`

**Format**:
```markdown
# Air Fryer Ribeye Steak

**Equipment**: Air fryer (12V or inverter-powered)
**Time**: 15 minutes
**Difficulty**: Beginner

## Ingredients
- 12oz ribeye steak
- Salt
- (Optional) butter for finishing

## Instructions
1. Pat steak dry
2. Season generously with salt
3. Preheat air fryer to 400°F
4. Cook 6 minutes per side for medium-rare
5. Rest 5 minutes
6. Optional: top with butter

## Macros (per 12oz steak)
- Protein: 70g
- Fat: 54g
- Carbs: 0g
- Calories: 726
```

**Status**: ⏳ TODO

---

#### 5.2 Workout Database
**Location**: `workouts/in_cab/`, `workouts/catwalk/`, `workouts/parking_lot/`, `workouts/resistance_bands/`

**Files to Create**:

**In-Cab**:
- `seated_core_activation.md`
- `steering_wheel_isometrics.md`
- `seated_leg_lifts.md`

**Catwalk**:
- `incline_pushups.md`
- `step_ups.md`
- `tricep_dips.md`

**Parking Lot**:
- `bodyweight_circuit.md`
- `walking_lunges.md`
- `air_squats.md`

**Resistance Bands**:
- `band_rows.md`
- `band_presses.md`
- `band_pull_aparts.md`

**Format**:
```markdown
# Catwalk Incline Push-Ups

**Location**: Truck catwalk
**Equipment**: None
**Level**: Beginner
**Muscles**: Chest, triceps, shoulders

## Setup
1. Stand facing truck
2. Place hands on catwalk rail
3. Walk feet back until body is at 45-degree angle

## Execution
1. Lower chest to rail (3 seconds)
2. Push back up (1 second)
3. Repeat for reps

## Progression
- Beginner: 3 sets x 10 reps
- Intermediate: 3 sets x 15 reps
- Advanced: Move to floor push-ups

## Notes
- Keep core tight
- Don't let hips sag
- Full range of motion
```

**Status**: ⏳ TODO

---

### Phase 6: Testing & Refinement (Priority 4)

#### 6.1 Unit Tests
**Location**: `tests/`

**Files**:
- `test_nutrition.py`
- `test_workouts.py`
- `test_rag.py`
- `test_agent.py`

**Status**: ⏳ TODO

---

#### 6.2 Integration Tests
**Purpose**: Test full RAG → Agent → Response flow

**Status**: ⏳ TODO

---

#### 6.3 User Acceptance Testing
**Purpose**: Verify all features work as expected

**Checklist**:
- [ ] Protein calculation accurate
- [ ] Macro tracking correct
- [ ] Food approval logic sound
- [ ] Meal suggestions relevant
- [ ] Workout generation appropriate
- [ ] Citations include file:line numbers
- [ ] Chat memory persists across sessions
- [ ] Help mode retrieves code correctly
- [ ] Reindexing updates knowledge base

**Status**: ⏳ TODO

---

## File Checklist

### Core Application Files

#### Configuration
- [x] `.env.example` - Environment template
- [ ] `app/config.py` - Settings management

#### RAG System
- [ ] `app/rag/__init__.py`
- [ ] `app/rag/indexer.py` - Document chunking + embedding
- [ ] `app/rag/retriever.py` - Semantic search + rerank
- [ ] `app/rag/chat_index.py` - Chat memory storage
- [ ] `app/rag/chat_retriever.py` - Memory search

#### Agents
- [ ] `app/agents/__init__.py`
- [ ] `app/agents/fitness_coach.py` - Main agent
- [ ] `app/agents/app_brain.py` - Keyword routing
- [ ] `app/agents/rag_reranker.py` - Code/doc reranking
- [ ] `app/agents/memory_reranker.py` - Chat memory reranking

#### Services
- [ ] `app/services/__init__.py`
- [ ] `app/services/nutrition.py` - Macro calculations
- [ ] `app/services/workouts.py` - Exercise generation
- [ ] `app/services/paper_downloader.py` - PubMed fetching
- [ ] `app/services/usda_converter.py` - FoodData processing

#### Web Interface
- [ ] `app/main.py` - FastAPI app
- [ ] `app/templates/index.html` - Main UI
- [ ] `app/static/app.js` - Frontend logic
- [ ] `app/static/app.css` - Styling

### Content Files

#### Recipes
- [ ] `recipes/carnivore/air_fryer_ribeye.md`
- [ ] `recipes/carnivore/air_fryer_ground_beef.md`
- [ ] `recipes/carnivore/air_fryer_bacon_eggs.md`
- [ ] `recipes/carnivore/slow_cooker_brisket.md`
- [ ] `recipes/carnivore/slow_cooker_chuck_roast.md`
- [ ] `recipes/carnivore/slow_cooker_pork_shoulder.md`

#### Workouts
- [ ] `workouts/in_cab/seated_core_activation.md`
- [ ] `workouts/in_cab/steering_wheel_isometrics.md`
- [ ] `workouts/catwalk/incline_pushups.md`
- [ ] `workouts/catwalk/step_ups.md`
- [ ] `workouts/parking_lot/bodyweight_circuit.md`
- [ ] `workouts/resistance_bands/band_rows.md`

### Documentation
- [x] `README.md` - Overview
- [x] `USER_MANUAL.md` - Feature guide
- [x] `LAYMAN_GUIDE.md` - Beginner explanations
- [x] `TECHNICAL_README.md` - Architecture
- [x] `RESEARCH_INDEX.md` - Scientific papers
- [x] `PROJECT_PLAN.md` - This file

### Configuration
- [x] `requirements.txt` - Python dependencies
- [x] `.gitignore` - Git exclusions
- [x] `run.sh` - Launch script

---

## Next Steps (Immediate Actions)

### 1. Set Up Environment
```bash
cd ~/Desktop/Fitness_Coach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 2. Implement Core RAG System
Start with:
1. `app/config.py`
2. `app/rag/indexer.py` (copy from Budget Coach)
3. `app/rag/retriever.py` (copy from Budget Coach)
4. `app/rag/chat_index.py` (copy from Budget Coach)
5. `app/rag/chat_retriever.py` (copy from Budget Coach)

### 3. Implement Paper Downloader
1. `app/services/paper_downloader.py`
2. Test downloading PMC8707623
3. Verify text extraction

### 4. Implement Agent System
1. `app/agents/app_brain.py` (copy from Budget Coach, modify keywords)
2. `app/agents/rag_reranker.py` (copy from Budget Coach)
3. `app/agents/memory_reranker.py` (copy from Budget Coach)
4. `app/agents/fitness_coach.py` (new, based on budget_coach.py)

### 5. Implement Services
1. `app/services/nutrition.py`
2. `app/services/workouts.py`
3. `app/services/usda_converter.py`

### 6. Implement Web Interface
1. `app/main.py` (copy from Budget Coach, modify routes)
2. `app/templates/index.html` (copy from Budget Coach, modify UI)
3. `app/static/app.js` (copy from Budget Coach, modify logic)
4. `app/static/app.css` (copy from Budget Coach)

### 7. Create Content
1. Write 6 recipe files
2. Write 6 workout files
3. Test agent can retrieve and cite them

### 8. Test End-to-End
1. Run `./run.sh --index`
2. Verify papers downloaded
3. Verify indexing completes
4. Run `./run.sh`
5. Test chat interface
6. Verify citations work
7. Verify memory persists

---

## Estimated Timeline

**Phase 1 (Core Infrastructure)**: 2-3 hours
**Phase 2 (Agent System)**: 2-3 hours
**Phase 3 (Services)**: 3-4 hours
**Phase 4 (Web Interface)**: 1-2 hours
**Phase 5 (Content Creation)**: 2-3 hours
**Phase 6 (Testing)**: 1-2 hours

**Total**: 11-17 hours of development

---

## Success Criteria

✅ **Functional**:
- Agent can calculate protein targets
- Agent can track macros
- Agent can approve/reject foods
- Agent can suggest meals
- Agent can generate workouts
- Agent cites sources with file:line numbers
- Chat memory persists across sessions
- Help mode retrieves code correctly

✅ **Content**:
- All research files indexed
- Scientific papers downloaded and indexed
- Recipe database populated
- Workout database populated
- USDA nutrition data converted

✅ **Quality**:
- No hallucinations (all claims cited)
- Fast response times (<5 seconds)
- Accurate calculations
- Relevant search results
- Clean, usable UI

---

## Maintenance Plan

### Weekly
- Check for new research papers
- Add new recipes/workouts
- Review chat logs for improvements

### Monthly
- Update OpenAI models if new releases
- Backup databases
- Review and refine agent instructions

### Quarterly
- Major content updates
- Performance optimization
- Feature additions based on usage

---

This plan provides a complete roadmap from current scaffolded state to fully functional self-aware fitness AI. All documentation is in place. Next step: implement core code.
