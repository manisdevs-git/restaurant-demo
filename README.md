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

On Railway the process binds `$PORT` via `Procfile` / `railway.toml`:

```bash
uvicorn src.main:app --host 0.0.0.0 --port $PORT
```

Browser callers are limited by `CORS_ORIGINS` (local default: `http://localhost:3000`, `http://127.0.0.1:3000`). If the parquet cache or Hugging Face download fails, `/health` still returns `200` and data routes return `503`.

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

## Run the UI

The FastAPI backend must be running first.

**Terminal 1 — API**
```bash
uvicorn src.main:app --reload
```

### Production UI (Phase 8 — Next.js)

Matches the Stitch design pack in `@data/zomato_sample/`. This is the Vercel frontend.

**Terminal 2 — Next.js**
```bash
cd frontend
copy .env.example .env.local
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Default `API_BASE_URL` is `http://localhost:8000`.

Do not put `LLM_API_KEY` in the frontend. The browser only calls FastAPI.

### Local Streamlit demo (Phase 5)

Optional local demo. Not deployed to Vercel.

```bash
streamlit run ui/app.py
```

Open [http://localhost:8501](http://localhost:8501).

## Project Structure

```
restaurant-demo/
├── @data/              # Problem statement and planning docs
├── src/                # Application source code
├── frontend/           # Next.js production UI (Phase 8)
├── ui/                 # Streamlit demo app (local only)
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
| 5 — Streamlit demo | Complete (local only) |
| 6 — Hardening | Complete |
| 8 — Production frontend | Complete (`frontend/`) |
| 9 — API CORS / `$PORT` / 503 | Complete |
| 10 — Railway + Vercel | In progress |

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

## Hosted deploy (Phase 10)

Split stack: FastAPI on [Railway](https://railway.com/), Next.js on [Vercel](https://vercel.com/). Streamlit stays local.

### Railway (backend)

Create a service from this repo root (not `frontend/`). Nixpacks is forced to Python via `nixpacks.toml`. Start command is in `Procfile` / `railway.toml`.

| Variable | Required | Notes |
|---|---|---|
| `LLM_PROVIDER` | Yes | `google`, `openai`, or `groq` |
| `LLM_API_KEY` | Yes for AI explanations | Missing key → fallback ranking |
| `LLM_MODEL` | Yes | e.g. `gemini-3.5-flash-lite` |
| `CORS_ORIGINS` | Yes in prod | Vercel URL(s), comma-separated. `https://*.vercel.app` is also allowed |
| `DATASET_NAME` | No | Hugging Face dataset id |
| `CACHE_PATH` | No | Default `data/processed/restaurants.parquet` |
| `MAX_CANDIDATES` | No | Default `30` |
| `TOP_K` | No | Default `5` |

First boot downloads the dataset if no parquet volume is attached. `/health` stays up during ingest; data routes return 503 until the store is ready.

### Vercel (frontend)

Set the Vercel **Root Directory** to `frontend`.

| Variable | Required | Notes |
|---|---|---|
| `API_BASE_URL` | Yes | Railway public URL, no trailing slash |

Do **not** set `LLM_API_KEY`, `LLM_PROVIDER`, or `LLM_MODEL` on Vercel.

## CI

GitHub Actions runs `pytest tests/` on push/PR to `main` or `master` (see `.github/workflows/ci.yml`).
