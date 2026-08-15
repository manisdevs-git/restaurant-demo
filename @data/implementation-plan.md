# Implementation Plan — AI-Powered Restaurant Recommendation System

> **Project:** `restaurant-demo`  
> **Reference:** [Architecture](./architecture.md) | [Problem Statement](./problemStatement.md)

---

## Overview

This plan breaks the project into **6 phases**, each delivering a testable increment. Complete phases in order; each phase has entry criteria, tasks, deliverables, and exit criteria.

**Estimated total effort:** 3–5 days (solo developer, MVP scope)

---

## Phase Summary

| Phase | Name | Duration | Outcome |
|---|---|---|---|
| 0 | Project Setup | 0.5 day | Runnable skeleton, dependencies, config |
| 1 | Data Ingestion & Preprocessing | 0.5–1 day | Clean dataset loaded and cached |
| 2 | Filter Engine & Domain Models | 0.5–1 day | Deterministic candidate selection works |
| 3 | LLM Integration | 0.5–1 day | Ranked recommendations with explanations |
| 4 | API Layer | 0.5 day | REST endpoints functional |
| 5 | UI & End-to-End Demo | 0.5–1 day | User-facing app complete |
| 6 | Hardening & Evaluation | 0.5 day | Edge cases, tests, eval checklist passed |

---

## Phase 0 — Project Setup

### Goal
Establish project structure, tooling, and configuration so later phases can build incrementally.

### Entry Criteria
- Repository cloned
- Python 3.10+ available

### Tasks

- [ ] Create folder structure per [architecture.md](./architecture.md) §7
- [ ] Add `requirements.txt`:
  - `fastapi`, `uvicorn`
  - `pandas`, `datasets`, `pyarrow`
  - `pydantic`, `python-dotenv`
  - `httpx` or provider SDK (`openai`)
  - `streamlit` (if using Streamlit UI)
  - `pytest`, `pytest-asyncio`
- [ ] Add `.env.example` with `LLM_API_KEY`, `LLM_MODEL`, etc.
- [ ] Add `.gitignore` (`data/processed/`, `.env`, `__pycache__/`)
- [ ] Create `src/config.py` — load env vars with defaults
- [ ] Create placeholder `src/main.py` with health endpoint stub
- [ ] Update `README.md` with setup and run instructions

### Deliverables
- Project skeleton
- `pip install -r requirements.txt` succeeds
- App starts without errors

### Exit Criteria
- [ ] `GET /health` returns `{ "status": "ok" }`
- [ ] Config loads from environment

---

## Phase 1 — Data Ingestion & Preprocessing

### Goal
Load the Hugging Face Zomato dataset, normalize it, and cache for fast reuse.

### Entry Criteria
- Phase 0 complete

### Tasks

- [ ] Implement `src/data/loader.py`
  - Use `datasets.load_dataset("ManikaSaini/zomato-restaurant-recommendation")`
  - Convert to pandas DataFrame
- [ ] Implement `src/data/preprocessor.py`
  - Map raw columns to canonical schema (name, location, cuisine, rating, cost)
  - Parse cost strings (e.g. `"300"`, `"₹800"`) → integer
  - Derive `budget_tier` (low / medium / high) using percentile or fixed thresholds
  - Normalize location and cuisine strings (trim, lowercase for matching)
  - Handle missing ratings and costs
- [ ] Cache processed data to `data/processed/restaurants.parquet`
  - Skip re-download if cache exists and is valid
- [ ] Create `src/models/restaurant.py` — Pydantic model
- [ ] Write unit tests for preprocessor (cost parsing, budget tier, null handling)

### Deliverables
- Cached parquet file
- `load_restaurants()` function returning typed records

### Exit Criteria
- [ ] Dataset loads successfully from Hugging Face (first run)
- [ ] Subsequent runs load from cache in < 5 seconds
- [ ] At least 1000+ valid restaurant records after cleaning
- [ ] Unit tests for preprocessor pass

### Sample validation script

```python
from src.data.loader import load_restaurants

restaurants = load_restaurants()
assert len(restaurants) > 0
assert all(r.name for r in restaurants)
print(f"Loaded {len(restaurants)} restaurants")
print(f"Locations: {sorted(set(r.location for r in restaurants))[:10]}")
```

---

## Phase 2 — Filter Engine & Domain Models

### Goal
Accept user preferences and return a filtered, ranked candidate list without LLM.

### Entry Criteria
- Phase 1 complete (restaurants in memory)

### Tasks

- [ ] Create `src/models/preferences.py` — UserPreferences model with validation
- [ ] Implement `src/data/filter.py`
  - Filter by location (case-insensitive, partial match)
  - Filter by cuisine (token / substring match)
  - Filter by `min_rating`
  - Filter by budget tier
  - Cap results to `MAX_CANDIDATES` (sort by rating desc before cap)
- [ ] Add metadata helpers:
  - `get_available_locations()`
  - `get_available_cuisines(location?)`
- [ ] Write unit tests for each filter dimension and combined filters

### Deliverables
- `filter_restaurants(preferences) -> list[Restaurant]`
- Metadata endpoints data ready

### Exit Criteria
- [ ] Valid preferences return non-empty candidate list for known cities
- [ ] Overly strict filters return empty list (not an error)
- [ ] Filter completes in < 500 ms on full dataset
- [ ] All filter unit tests pass

### Example test case

```python
prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=4.0)
candidates = filter_restaurants(prefs, restaurants)
assert all(c.rating >= 4.0 for c in candidates if c.rating is not None)
```

---

## Phase 3 — LLM Integration

### Goal
Send filtered candidates to LLM; receive ranked recommendations with explanations.

### Entry Criteria
- Phase 2 complete
- LLM API key configured

### Tasks

- [ ] Create `src/models/recommendation.py` — Recommendation, RecommendationResponse
- [ ] Implement `src/llm/prompts.py`
  - System prompt with JSON output schema
  - User prompt template with preferences + candidate JSON
- [ ] Implement `src/llm/client.py`
  - Provider abstraction (start with one: OpenAI)
  - Timeout, retry, error handling
  - JSON parse and validate response
- [ ] Implement `src/llm/fallback.py`
  - Rule-based top-K by rating when LLM fails
  - Template explanations
- [ ] Implement `src/services/recommendation_service.py` — orchestrator
- [ ] Write integration test with mocked LLM response

### Deliverables
- `get_recommendations(preferences) -> RecommendationResponse`
- Fallback path when LLM unavailable

### Exit Criteria
- [ ] LLM returns valid JSON matching schema
- [ ] Top 5 recommendations include name, cuisine, rating, cost, explanation
- [ ] Fallback works when API key is missing or request times out
- [ ] Prompt includes ≤ `MAX_CANDIDATES` restaurants (token control)

---

## Phase 4 — API Layer

### Goal
Expose recommendation functionality via REST API.

### Entry Criteria
- Phase 3 complete

### Tasks

- [ ] Implement `src/api/schemas.py` — request/response DTOs
- [ ] Implement `src/api/routes.py`:
  - `GET /health`
  - `GET /metadata/locations`
  - `GET /metadata/cuisines`
  - `POST /recommendations`
- [ ] Wire routes in `src/main.py`
- [ ] Add input validation and error responses (400, 422, 500)
- [ ] Add CORS if UI is separate origin
- [ ] Write API integration tests with `TestClient`

### Deliverables
- Running FastAPI server on port 8000
- OpenAPI docs at `/docs`

### Exit Criteria
- [ ] All endpoints respond correctly
- [ ] Invalid input returns 422 with clear message
- [ ] `POST /recommendations` returns full response in < 15 seconds
- [ ] Integration tests pass

### Sample API call

```bash
curl -X POST http://localhost:8000/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Bangalore",
    "budget": "medium",
    "cuisine": "Italian",
    "min_rating": 4.0,
    "additional_preferences": "family-friendly"
  }'
```

---

## Phase 5 — UI & End-to-End Demo

### Goal
Build a user-facing interface that collects preferences and displays recommendations.

### Entry Criteria
- Phase 4 complete

### Tasks

**Option A — Streamlit (recommended for speed)**

- [ ] Create `ui/app.py` or `src/ui/streamlit_app.py`
- [ ] Form fields: location (dropdown), budget, cuisine, min rating, additional prefs
- [ ] Populate dropdowns from `/metadata/*` endpoints
- [ ] Submit → call `/recommendations` → display results
- [ ] Loading spinner during LLM call
- [ ] Empty state when no results

**Option B — React frontend**

- [ ] Create simple form + results components
- [ ] Call FastAPI backend

### Deliverables
- Runnable demo app
- End-to-end flow: user input → recommendations displayed

### Exit Criteria
- [ ] User can select preferences and get recommendations without using curl
- [ ] Results show all required fields (name, cuisine, rating, cost, explanation)
- [ ] Error and empty states handled in UI
- [ ] Demo runnable via documented commands in README

---

## Phase 6 — Hardening & Evaluation

### Goal
Handle edge cases, complete test suite, and pass functional evaluation checklist.

### Entry Criteria
- Phase 5 complete

### Tasks

- [ ] Implement edge case handling per [edge-case.md](./edge-case.md)
- [ ] Run full eval checklist in [eval.md](./eval.md)
- [ ] Add logging across pipeline stages
- [ ] Document known limitations in README
- [ ] Optional: add GitHub Actions CI for tests

### Deliverables
- Edge cases handled
- Eval checklist completed
- Production-ready MVP demo

### Exit Criteria
- [ ] All items in `eval.md` marked pass
- [ ] No unhandled exceptions on common bad inputs
- [ ] README documents setup, run, and test commands

---

## Dependency Graph

```mermaid
flowchart TD
    P0[Phase 0: Setup] --> P1[Phase 1: Data]
    P1 --> P2[Phase 2: Filter]
    P2 --> P3[Phase 3: LLM]
    P3 --> P4[Phase 4: API]
    P4 --> P5[Phase 5: UI]
    P5 --> P6[Phase 6: Hardening]
```

---

## Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Hugging Face dataset schema differs from expected | High | Inspect columns on first load; map flexibly |
| LLM returns invalid JSON | Medium | Retry + JSON repair; fallback ranking |
| No restaurants match filters | Medium | Return helpful message + relax suggestions |
| LLM API costs / rate limits | Low | Cap candidates; use smaller model |
| Cost field inconsistently formatted | Medium | Robust parser with tests |

---

## Definition of Done (Project)

The project is complete when:

1. All 6 phases exit criteria are met
2. `eval.md` functional checklist is 100% pass
3. README allows a new developer to run the demo in < 10 minutes
4. Core flow works: **preferences → filter → LLM → display**

---

## Related Documents

- [Architecture](./architecture.md)
- [Edge Cases](./edge-case.md)
- [Evaluation](./eval.md)
