# Architecture — AI-Powered Restaurant Recommendation System

> **Project:** `restaurant-demo`  
> **Reference:** [Problem Statement](./problemStatement.md)  
> **Status:** Local backend **implemented**. Production `frontend/` and Railway/Vercel **not implemented**.  
> **Start next:** [implementation-plan.md](./implementation-plan.md) **Phase 8**

---

## 0. Implementation status

| Piece | Status |
|---|---|
| FastAPI + filter + parquet + LLM/fallback | Built (`src/`) |
| Streamlit local demo | Built (`ui/`) — not the Vercel app |
| Stitch design pack | Present (`@data/zomato_sample/`) |
| React/Next `frontend/` | **Missing — Phase 8** |
| `CORS_ORIGINS` / `$PORT` start | **Missing — Phase 9** (CORS currently `*`) |
| Railway + Vercel | **Missing — Phase 10** |
| Database | **Out of scope** (parquet + memory only) |

---

## 1. Purpose

This document describes the detailed technical architecture for a Zomato-inspired restaurant recommendation service. The system combines **structured restaurant data** (Hugging Face dataset) with an **LLM API** to produce ranked, explained recommendations based on user preferences.

---

## 2. Architectural Principles

| Principle | Decision |
|---|---|
| **Separation of concerns** | Data filtering is deterministic (code); ranking/explanation is LLM-driven |
| **Dataset as source of truth** | Restaurants come from the Zomato dataset, not from LLM hallucination |
| **Minimal persistence for MVP** | In-memory or file cache; DB is optional enhancement |
| **Prompt with context** | LLM receives only filtered, structured candidate records |
| **Fail gracefully** | Degrade to rule-based ranking if LLM is unavailable |
| **Observable pipeline** | Each stage logs inputs/outputs for debugging and evaluation |

---

## 3. System Context

```mermaid
flowchart TB
    User([User])
    UI[UI / API Layer]
    App[Application Core]
    HF[(Hugging Face Dataset)]
    LLM[LLM Provider API]
    Cache[(Parquet cache + memory)]

    User --> UI
    UI --> App
    App --> HF
    App --> Cache
    App --> LLM
    LLM --> App
    App --> UI
    UI --> User
```

### External Dependencies

| Dependency | Role | Required? |
|---|---|---|
| [Hugging Face Dataset](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation) | Restaurant metadata source | Yes |
| LLM API (OpenAI, Gemini via `google-genai`, Groq, Ollama) | Ranking + explanations | Yes (with fallback) |
| SQLite / PostgreSQL | Persist cleaned dataset | **No — not in this project** |

---

## 4. Layered Architecture

```mermaid
flowchart TB
    subgraph presentation [Presentation Layer]
        UI[Web UI — React / Next on Vercel]
        API[REST API — FastAPI on Railway]
        LocalUI[Local-only Streamlit demo]
    end

    subgraph application [Application Layer]
        PrefSvc[Preference Service]
        RecSvc[Recommendation Service]
        PromptSvc[Prompt Builder]
    end

    subgraph domain [Domain Layer]
        Restaurant[Restaurant Entity]
        UserPref[User Preferences]
        Recommendation[Recommendation Result]
    end

    subgraph infrastructure [Infrastructure Layer]
        DataLoader[Dataset Loader]
        Preprocessor[Preprocessor]
        FilterEngine[Filter Engine]
        LLMClient[LLM Client]
        CacheStore[In-Memory / File Cache]
    end

    UI --> API
    LocalUI --> API
    API --> PrefSvc
    API --> RecSvc
    PrefSvc --> UserPref
    RecSvc --> FilterEngine
    RecSvc --> PromptSvc
    RecSvc --> LLMClient
    FilterEngine --> Restaurant
    LLMClient --> Recommendation
    DataLoader --> Preprocessor
    Preprocessor --> CacheStore
    FilterEngine --> CacheStore
```

---

## 5. Component Design

### 5.1 Data Ingestion & Preprocessing

**Responsibility:** Load raw dataset once, normalize fields, expose a queryable in-memory collection.

```mermaid
sequenceDiagram
    participant App
    participant Loader as Dataset Loader
    participant HF as Hugging Face
    participant Prep as Preprocessor
    participant Store as Data Store

    App->>Loader: initialize()
    Loader->>HF: load_dataset()
    HF-->>Loader: raw records
    Loader->>Prep: normalize(records)
    Prep->>Prep: clean names, parse cost, normalize cuisine
    Prep->>Store: save DataFrame / records
    Store-->>App: ready
```

**Key operations:**

- Download dataset via `datasets` library
- Map raw columns → canonical schema (see §6)
- Handle missing values (`rating`, `cost`, `cuisine`)
- Normalize location strings (case, aliases)
- Map cost to budget tiers: `low` / `medium` / `high`
- Cache processed output to `data/processed/restaurants.parquet` to avoid re-download

**Storage choice (MVP):**

| Option | Pros | Cons |
|---|---|---|
| **In-memory DataFrame** | Simple, fast for demo | Reload on restart |
| **Parquet file cache** | Fast startup after first run | Still local only |
| **SQLite** | Queryable, persistent | Extra setup |

**Recommendation:** Parquet cache + in-memory DataFrame at runtime.

---

### 5.2 Preference Service

**Responsibility:** Accept, validate, and normalize user input.

**Input schema:**

```json
{
  "location": "Bangalore",
  "budget": "medium",
  "cuisine": "Italian",
  "min_rating": 4.0,
  "additional_preferences": "family-friendly, outdoor seating"
}
```

**Validation rules:**

- `location` — required, non-empty string
- `budget` — enum: `low` | `medium` | `high`
- `cuisine` — optional string (partial match allowed)
- `min_rating` — optional float, range 0.0–5.0
- `additional_preferences` — optional free text for LLM context

---

### 5.3 Filter Engine

**Responsibility:** Deterministic narrowing of candidates before LLM call.

**Filter pipeline (ordered):**

1. **Location** — exact or fuzzy match on city/location field
2. **Cuisine** — substring or token match
3. **Minimum rating** — `rating >= min_rating`
4. **Budget** — map `approx_cost(for two people)` to tier and filter
5. **Top-N cap** — limit to 20–50 candidates to control token usage

```mermaid
flowchart LR
    All[All Restaurants] --> L[Location Filter]
    L --> C[Cuisine Filter]
    C --> R[Rating Filter]
    R --> B[Budget Filter]
    B --> N[Cap to Top-N]
    N --> Candidates[Candidate Set]
```

**Output:** List of structured restaurant objects sent to the prompt builder.

---

### 5.4 Prompt Builder

**Responsibility:** Construct a consistent, bounded LLM prompt.

**Prompt structure:**

1. **System message** — role, output format (JSON), constraints
2. **User context** — preferences summary
3. **Candidate data** — compact JSON array of filtered restaurants
4. **Task** — rank top 5, explain each, optional summary

**Example output contract:**

```json
{
  "summary": "Based on your preferences for Italian food in Bangalore...",
  "recommendations": [
    {
      "rank": 1,
      "restaurant_name": "...",
      "cuisine": "...",
      "rating": 4.5,
      "estimated_cost": "₹800 for two",
      "explanation": "..."
    }
  ]
}
```

---

### 5.5 LLM Client

**Responsibility:** Call LLM API, parse response, handle errors.

**Features:**

- Configurable provider via environment variables
- Timeout and retry (exponential backoff, max 2 retries)
- JSON schema validation of response
- **Fallback:** if LLM fails, return top-N by rating with template explanations

---

### 5.6 Recommendation Service (Orchestrator)

**Responsibility:** Coordinate the full recommendation flow.

```mermaid
sequenceDiagram
    participant UI
    participant RecSvc as Recommendation Service
    participant Filter as Filter Engine
    participant Prompt as Prompt Builder
    participant LLM as LLM Client

    UI->>RecSvc: get_recommendations(preferences)
    RecSvc->>Filter: filter(preferences)
    Filter-->>RecSvc: candidates (0..N)
    alt no candidates
        RecSvc-->>UI: empty result + suggestions
    else has candidates
        RecSvc->>Prompt: build(preferences, candidates)
        Prompt-->>RecSvc: messages
        RecSvc->>LLM: complete(messages)
        LLM-->>RecSvc: ranked recommendations
        RecSvc-->>UI: RecommendationResponse
    end
```

---

### 5.7 Presentation Layer

Path 2A locks the hosted interfaces. Streamlit is optional for local demo only.

| Interface | Technology | Host | Use case |
|---|---|---|---|
| **REST API** | FastAPI | Railway | Production backend, integration tests |
| **Web UI** | React / Next.js | Vercel | Production frontend — **Phase 8**, match [zomato_sample](./zomato_sample/README.md) |
| **Local demo UI** | Streamlit | Local only | **Already built** (`ui/`). Not deployed to Vercel |

**Visual source of truth:** [@data/zomato_sample](./zomato_sample/README.md) — Stitch single-page mockups (idle, loading, success, fallback, empty, error) and Saffron & Sage. `frontend/` must follow those screens, not invent extra routes.

**API endpoints (minimum):**

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/metadata/locations` | Available locations (for UI dropdown) |
| `GET` | `/metadata/cuisines` | Available cuisines |
| `POST` | `/recommendations` | Main recommendation endpoint |

---

## 6. Data Model

### 6.1 Restaurant (canonical schema)

| Field | Type | Source / Notes |
|---|---|---|
| `id` | string | Generated or from dataset index |
| `name` | string | Restaurant name |
| `location` | string | City / locality |
| `cuisine` | string | Comma-separated or primary cuisine |
| `rating` | float | 0.0–5.0, nullable |
| `cost_for_two` | int | Parsed numeric cost |
| `budget_tier` | enum | Derived: low / medium / high |
| `address` | string | Optional |
| `url` | string | Optional Zomato link |

### 6.2 UserPreferences

| Field | Type | Required |
|---|---|---|
| `location` | string | Yes |
| `budget` | enum | Yes |
| `cuisine` | string | No |
| `min_rating` | float | No |
| `additional_preferences` | string | No |

### 6.3 RecommendationResponse

| Field | Type |
|---|---|
| `summary` | string |
| `recommendations` | list of Recommendation |
| `metadata` | `{ candidate_count, filters_applied, llm_used }` |

---

## 7. Project Structure (proposed)

```
restaurant-demo/
├── @data/
│   ├── problemStatement.md
│   ├── architecture.md
│   ├── implementation-plan.md
│   ├── edge-case.md
│   ├── eval.md
│   ├── deployment-plan.md
│   └── zomato_sample/          # Stitch UI mockups (source of truth for frontend/)
├── src/
│   ├── main.py                 # App entry point
│   ├── config.py               # Env vars, constants
│   ├── models/
│   │   ├── restaurant.py
│   │   ├── preferences.py
│   │   └── recommendation.py
│   ├── data/
│   │   ├── loader.py           # Hugging Face loader
│   │   ├── preprocessor.py
│   │   └── filter.py
│   ├── llm/
│   │   ├── client.py
│   │   ├── prompts.py
│   │   └── fallback.py
│   ├── services/
│   │   └── recommendation_service.py
│   └── api/
│       ├── routes.py
│       └── schemas.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── eval/
├── ui/                         # Local Streamlit demo (not Vercel)
├── frontend/                   # Phase 8 — React / Next.js from @data/zomato_sample (not in repo yet)
├── data/
│   └── processed/              # Cached parquet (gitignored)
├── .env.example
├── requirements.txt
└── README.md
```

---

## 8. Configuration

| Variable | Description | Example | Where |
|---|---|---|---|
| `LLM_PROVIDER` | Provider identifier | `google` / `openai` / `groq` | Railway only |
| `LLM_API_KEY` | Provider secret | Gemini or OpenAI key | Railway only |
| `LLM_MODEL` | Model name | `gemini-3.5-flash-lite` | Railway only |
| `DATASET_NAME` | Hugging Face dataset ID | `ManikaSaini/zomato-restaurant-recommendation` | Railway |
| `CACHE_PATH` | Processed data path | `data/processed/restaurants.parquet` | Railway |
| `MAX_CANDIDATES` | Max restaurants sent to LLM | `30` | Railway |
| `TOP_K` | Recommendations returned | `5` | Railway |
| `API_BASE_URL` | Backend origin for the UI | `https://….up.railway.app` | Vercel (and local `.env`) |
| `CORS_ORIGINS` | Allowed browser origins | `https://….vercel.app` | Railway — **Phase 9** (today CORS is `*`) |

Retired Gemini IDs such as `gemini-2.5-flash` and `gemini-2.0-flash` are not valid for new Gemini API users. Prefer `gemini-3.5-flash-lite`.

Never put `LLM_API_KEY` on Vercel. The browser only calls Railway.

---

## 9. Security & Operational Concerns

| Concern | Mitigation |
|---|---|
| API key exposure | Store in Railway env / local `.env`, never commit; do not set on Vercel |
| Prompt injection via `additional_preferences` | Sanitize input, constrain LLM to JSON output |
| Token limits | Cap candidate count; truncate long fields |
| LLM latency | Timeout (30s), show loading state in UI |
| Dataset size | Cache locally; filter before LLM |
| CORS | Phase 9: `CORS_ORIGINS` env. Today `src/main.py` allows `*` |
| PII | Dataset is public restaurant data; no user PII stored in MVP |

---

## 10. Deployment View (Path 2A)

**Fixed topology (not deployed yet):** Vercel (React/Next) → Railway (FastAPI) → Parquet + LLM. Streamlit is local-only.

Build order: Phase 8 (`frontend/`) → Phase 9 (CORS + `$PORT`) → Phase 10 (Railway then Vercel).

```mermaid
flowchart LR
    User --> Vercel[Vercel frontend<br/>React / Next.js]
    Vercel -->|API_BASE_URL| Railway[Railway FastAPI]
    Railway --> Parquet[(Parquet cache)]
    Railway --> LLM[Gemini / OpenAI / Groq]
    Railway -.-> HF[Hugging Face ingest on first boot]

    subgraph local [Local only]
        Streamlit[Streamlit demo]
        LocalAPI[uvicorn FastAPI]
    end

    Streamlit --> LocalAPI
```

| Host | Runs | Env |
|---|---|---|
| **Railway** | FastAPI, dataset load/cache, LLM client | `LLM_*`, `CACHE_PATH`, `MAX_CANDIDATES`, `TOP_K`, `CORS_ORIGINS` |
| **Vercel** | React / Next.js UI | `API_BASE_URL` only |
| **Local** | `uvicorn` + optional Streamlit | `.env` as today |

Details, start commands, and smoke tests: [deployment-plan.md](./deployment-plan.md).

**Future production extensions:**

- PostgreSQL for dataset + user session history
- Redis for response caching
- Rate limiting on `/recommendations`

---

## 11. Data vs API — Clarification

| Concern | Approach |
|---|---|
| **Restaurant data** | Loaded from Hugging Face → cached locally → filtered in application code |
| **Recommendations intelligence** | LLM API call with filtered candidates |
| **Database** | Not used. Do not add one for this milestone. |

The LLM does **not** replace the dataset. It ranks and explains pre-filtered, real records.

---

## 12. Non-Functional Requirements

| Requirement | Target |
|---|---|
| Startup time (cached) | < 5 seconds |
| Recommendation latency | < 15 seconds (incl. LLM) |
| Filter stage latency | < 500 ms |
| Availability | Graceful degradation without LLM |
| Test coverage | Unit tests for filter/preprocessor; integration for API |

---

## 13. Related Documents

- [Implementation Plan](./implementation-plan.md) — **start at Phase 8**
- [Edge Cases](./edge-case.md) — corner scenarios and test cases
- [Evaluation](./eval.md) — functional test checklist per phase
- [Deployment Plan](./deployment-plan.md) — Railway + Vercel (Path 2A)
- [Frontend design (Stitch)](./zomato_sample/README.md) — single-page mockups for `frontend/`
