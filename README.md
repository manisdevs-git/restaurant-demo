# restaurant-demo

AI-powered restaurant recommendation system inspired by Zomato. Combines structured restaurant data (Hugging Face dataset) with an LLM to produce personalized, explained recommendations.

## Documentation

| Document | Description |
|---|---|
| [Problem Statement](@data/problemStatement.md) | Project scope and requirements |
| [Architecture](@data/architecture.md) | Detailed system architecture |
| [Implementation Plan](@data/implementation-plan.md) | Phase-wise build plan |
| [Edge Cases](@data/edge-case.md) | Corner scenarios and test cases |
| [Evaluation](@data/eval.md) | Functional test checklist per phase |

## Prerequisites

- Python 3.10+
- pip

## Setup

```bash
# Clone and enter the project
cd restaurant-demo

# Create and activate a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env        # Windows
# cp .env.example .env        # macOS / Linux
```

### LLM API key (important)

**Cursor’s LLM key and this app’s key are separate.**

| Where | Used for |
|---|---|
| **Cursor Settings → Models / API Keys** | Cursor chat, agent, autocomplete |
| **`.env` → `LLM_API_KEY`** | This project’s `/recommendations` endpoint |

Adding a key in Cursor does **not** inject it into your Python app. You must set it in the project:

1. Copy `.env.example` to `.env`
2. Paste your API key into `.env` (OpenAI **or** Google Gemini):

**OpenAI**
```env
LLM_PROVIDER=openai
LLM_API_KEY=sk-proj-...
LLM_MODEL=gpt-4o-mini
```

**Google Gemini** — get a key at https://aistudio.google.com/apikey
```env
LLM_PROVIDER=google
LLM_API_KEY=AIza...
LLM_MODEL=gemini-3.5-flash-lite
```

`gemini-2.5-flash` and `gemini-2.0-flash` are retired for new Gemini API users. Use `gemini-3.5-flash-lite` (fast, JSON-capable replacement). Restart the API after changing `.env`.

3. **Restart the API** after editing `.env` (`uvicorn` must reload)

Verify the key is loaded:

- http://localhost:8000/config → `"llm_configured": true`

Without `LLM_API_KEY` in `.env`, the app still runs but uses **fallback** ranking (no AI-written explanations).

## Run the API

```bash
uvicorn src.main:app --reload
```

- Health check: [http://localhost:8000/health](http://localhost:8000/health)
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Config summary: [http://localhost:8000/config](http://localhost:8000/config)

## Run Tests

```bash
pytest tests/ -v
```

## Load Restaurant Data (Phase 1)

The app downloads the Hugging Face dataset on first run, preprocesses it, and caches to `data/processed/restaurants.parquet`. Subsequent runs load from cache.

```bash
python -c "from src.data.loader import load_restaurants; r=load_restaurants(); print(f'Loaded {len(r)} restaurants')"
```

With the API running, check [http://localhost:8000/restaurants/stats](http://localhost:8000/restaurants/stats) for a data summary.

## Filter Restaurants (Phase 2)

Filter candidates without LLM using user preferences:

```bash
curl -X POST http://localhost:8000/filter ^
  -H "Content-Type: application/json" ^
  -d "{\"location\":\"Bangalore\",\"budget\":\"medium\",\"cuisine\":\"Italian\",\"min_rating\":4.0}"
```

Metadata endpoints for UI dropdowns:

- [http://localhost:8000/metadata/locations](http://localhost:8000/metadata/locations)
- [http://localhost:8000/metadata/cuisines?location=bangalore](http://localhost:8000/metadata/cuisines?location=bangalore)

## Get Recommendations (Phase 3)

Full recommendation flow with LLM ranking and explanations (falls back to rule-based ranking if LLM is unavailable):

```bash
curl -X POST http://localhost:8000/recommendations ^
  -H "Content-Type: application/json" ^
  -d "{\"location\":\"Bangalore\",\"budget\":\"medium\",\"cuisine\":\"Italian\",\"min_rating\":4.0,\"additional_preferences\":\"family-friendly\"}"
```

Set `LLM_API_KEY` in `.env` to enable AI-generated explanations.

## Run the UI (Phase 5)

The Streamlit app calls the FastAPI backend. Run **both** in separate terminals:

**Terminal 1 — API**
```bash
uvicorn src.main:app --reload
```

**Terminal 2 — UI**
```bash
streamlit run ui/app.py
```

Open [http://localhost:8501](http://localhost:8501), set preferences in the sidebar, and click **Get Recommendations**.

Optional: set `API_BASE_URL` in `.env` if the API runs on a different host/port.

## Project Structure

```
restaurant-demo/
├── @data/              # Problem statement and planning docs
├── src/                # Application source code
├── ui/                 # Streamlit demo app
├── tests/              # Unit, integration, and eval tests
├── data/processed/     # Cached dataset (gitignored)
├── .env.example        # Environment variable template
└── requirements.txt
```

## Implementation Status

| Phase | Status |
|---|---|
| 0 — Project Setup | Complete |
| 1 — Data Ingestion | Complete |
| 2 — Filter Engine | Complete |
| 3 — LLM Integration | Complete |
| 4 — API Layer | Complete |
| 5 — UI | Complete |
| 6 — Hardening | Complete |

See [@data/implementation-plan.md](@data/implementation-plan.md) for details.

## Known Limitations

- **Dataset coverage:** The Hugging Face dataset is primarily Bangalore restaurants; other cities may return few or no results.
- **Location metadata:** Some location values in the dataset are noisy (locality names, typos); the UI prioritizes `bangalore`.
- **LLM dependency:** AI explanations require a valid `LLM_API_KEY`; the system falls back to rule-based ranking without it.
- **No user accounts:** Preferences are not persisted between sessions.
- **Single-process demo:** Streamlit and FastAPI run as separate processes for local demo purposes.

## Evaluation

Run the automated evaluation suite:

```bash
pytest tests/eval/ tests/integration/test_api_hardening.py tests/integration/test_stability.py -v
```

Full functional checklist: [@data/eval.md](@data/eval.md)

## CI

GitHub Actions runs `pytest tests/` on push/PR to `main` or `master` (see `.github/workflows/ci.yml`).
