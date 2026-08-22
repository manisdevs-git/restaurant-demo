# Implementation Plan — Restaurant Demo

> **Project:** `restaurant-demo`  
> **Locked deploy:** FastAPI on [Railway](https://railway.com/) + React/Next on [Vercel](https://vercel.com/)  
> **Storage:** Parquet file + in-memory list. **No database.**  
> **Production UI design:** [zomato_sample](./zomato_sample/README.md) (Google Stitch)

**References:** [Architecture](./architecture.md) · [Deployment](./deployment-plan.md) · [Eval](./eval.md) · [Edge cases](./edge-case.md)

---

## START HERE (next chat / other app)

Do **not** rebuild Phases 0–9. The local backend, Streamlit demo, Stitch `frontend/`, CORS/`$PORT`/503, tests, and CI already exist.

**Begin at Phase 10 — Deploy Railway + Vercel.**

| Order | Phase | Why it exists |
|---|---|---|
| Done | **8 — Correction: production frontend** | `frontend/` Next.js App Router matches Stitch. |
| Done | **9 — Correction: API for split-origin** | `CORS_ORIGINS`, `$PORT` start files, 503 when store fails. |
| **Start** | **10 — Deploy** | Railway API, then Vercel UI. |
| Last | **11 — Hosted eval** | Smoke the live URLs. |

Hand this file plus [zomato_sample](./zomato_sample/README.md) and [deployment-plan.md](./deployment-plan.md) to the other app.

---

## Current status (2026-08-22)

| Phase | Name | Status | In repo |
|---|---|---|---|
| 0 | Project setup | **Done** | `src/`, `.env.example`, `requirements.txt`, CI |
| 1 | Data ingest + parquet | **Done** | `src/data/loader.py`, `preprocessor.py` |
| 2 | Filter + domain models | **Done** | `src/data/filter.py`, `src/models/` |
| 3 | LLM + fallback | **Done** | `src/llm/` (`openai` + `google-genai`) |
| 4 | FastAPI | **Done** (Phase 9 corrected) | `src/main.py`, `src/api/` |
| 5 | UI | **Partial** | Streamlit `ui/` **done**. `frontend/` **done** (Phase 8) |
| 6 | Hardening + tests | **Done** (local) | `tests/`, `.github/workflows/ci.yml` |
| 7 | *(old deploy number)* | **Superseded** | Work moved to Phases 8–11 |
| **8** | **FE correction (Stitch → React/Next)** | **Done locally** | `frontend/` Next.js App Router |
| **9** | **API correction (CORS, PORT, 503)** | **Done locally** | `CORS_ORIGINS`, `Procfile`, `railway.toml`, 503 |
| **10** | **Railway + Vercel** | **Not started** | No Dockerfile / Procfile |
| **11** | **Hosted eval** | **Not started** | |

Local MVP path **preferences → filter → LLM → Streamlit** already works. Hosted path **Vercel → Railway → LLM** does not.

---

## Completed work (do not redo)

### Phase 0 — Project setup — Done

Skeleton, `src/config.py`, `GET /health`, `.gitignore`, README local run, GitHub Actions.

### Phase 1 — Data ingest — Done

Hugging Face `ManikaSaini/zomato-restaurant-recommendation` → preprocess → `data/processed/restaurants.parquet` → memory. No DB.

### Phase 2 — Filter — Done

Location / cuisine / rating / budget filters, `MAX_CANDIDATES` cap, `/metadata/locations`, `/metadata/cuisines`.

### Phase 3 — LLM — Done

`generate_recommendation_json`, Gemini or OpenAI via `.env`, JSON parse, hallucination drop, rating fallback. Use `gemini-3.5-flash-lite` (not retired `gemini-2.5-flash`).

### Phase 4 — API — Done (local)

| Method | Path |
|---|---|
| `GET` | `/health`, `/config`, `/restaurants/stats` |
| `GET` | `/metadata/locations`, `/metadata/cuisines` |
| `POST` | `/filter`, `/recommendations` |

**Phase 9 correction:** `CORS_ORIGINS` allow-list, Railway `$PORT` start, 503 when the store fails to load.

### Phase 5 — Streamlit demo — Done

`ui/app.py` + `ui/api_client.py` call `API_BASE_URL`. Keep for local testing. **Not** the Vercel app.

### Phase 6 — Hardening — Done (local)

Unit/integration/eval tests, CI, edge-case handling for the pipeline. Manual Stitch-parity UI checks wait for Phase 8.

---

## Remaining phases (build these)

### Phase 8 — Correction: production frontend — Done locally

#### Goal

Replace the Streamlit-shaped production story with a **single-page React/Next app** that matches Google Stitch. Deploy target is Vercel. Streamlit stays local-only.

#### Why a correction phase

Phase 5 delivered a working demo UI. Path 2A + [zomato_sample](./zomato_sample/README.md) now require a different frontend. Do not restyle Streamlit for Vercel.

#### Entry criteria

- Phases 0–6 as above (already true)
- Design pack present: `@data/zomato_sample/`

#### Tasks

- [x] Create `frontend/` (Next.js App Router **or** Vite + React). Pick one and stick to it.
- [x] Theme from `zomato_sample/stitch_ai_restaurant_recommendations_ui/saffron_sage/DESIGN.md` (Saffron & Sage, Inter).
- [x] One page, six states — use `screen.png` + `code.html` in each folder:
  - idle_state_desktop
  - loading_state_desktop
  - success_results_desktop
  - success_results_mobile
  - fallback_state_desktop
  - empty_results_desktop
  - error_states_desktop
- [x] Form fields 1:1 with API: `location*`, `budget*` (`low|medium|high`), `cuisine` optional + Any, `min_rating` 0–5 step 0.5, `additional_preferences`
- [x] Calls (same as Streamlit):
  - `GET {API_BASE_URL}/health`
  - `GET {API_BASE_URL}/metadata/locations`
  - `GET {API_BASE_URL}/metadata/cuisines?location=`
  - `POST {API_BASE_URL}/recommendations`
- [x] Surface `summary`, metrics (`candidate_count`, results shown, `llm_used`), `fallback_reason`, cards (`rank`, `restaurant_name`, `cuisine`, `rating`, `estimated_cost`, `explanation`), empty `suggestions`
- [x] Local default `API_BASE_URL=http://localhost:8000`
- [x] No extra routes (no login, maps, restaurant detail)
- [x] Do not put `LLM_API_KEY` in the frontend

#### Deliverables

- Runnable `frontend/` against local FastAPI
- README snippet: `uvicorn` + frontend start

#### Exit criteria

- [x] All six Stitch states implemented
- [x] Happy path works without curl
- [x] Pixel/layout intent matches `zomato_sample` (E5-11)
- [x] Streamlit still works locally (do not delete `ui/` unless asked)

---

### Phase 9 — Correction: API for Vercel ↔ Railway — Done locally

#### Goal

Make FastAPI safe to call from a browser on another origin and runnable on Railway.

#### Entry criteria

- Phase 8 frontend can hit local API (or develop in parallel against `localhost:8000`)

#### Tasks

- [x] Read `CORS_ORIGINS` from env (comma-separated). Local default: `http://localhost:3000`, `http://127.0.0.1:3000`. Prod: Vercel URL(s).
- [x] Replace hardcoded `allow_origins=["*"]` in `src/main.py`
- [x] Add `CORS_ORIGINS` to `.env.example` and `src/config.py`
- [x] Railway start: `uvicorn src.main:app --host 0.0.0.0 --port $PORT` via `Procfile`, `railway.toml`, or `Dockerfile`
- [x] If dataset/cache fails at boot: keep `/health` up; data routes return **503** (DEP-02). Today `lifespan` preload can take the process down.
- [x] Document parquet on Railway: volume, bake file into image, or re-download on cold start (file cache, not a DB)

#### Deliverables

- Env-driven CORS
- Railway start artifact
- 503 behavior when store is empty/unloaded

#### Exit criteria

- [x] Local React origin can call API
- [x] Unknown origins can be rejected in prod config
- [x] App binds `$PORT` when set

---

### Phase 10 — Deploy Railway + Vercel

#### Goal

Host backend on Railway, frontend on Vercel. Secrets only on Railway.

#### Entry criteria

- Phase 8 + 9 exit criteria
- GitHub repo

#### Tasks

Follow [deployment-plan.md](./deployment-plan.md).

- [ ] Push repo
- [ ] Railway: service from repo, backend env (`LLM_*`, `CACHE_PATH`, `CORS_ORIGINS`, …), deploy
- [ ] Confirm `GET {railway}/health`
- [ ] Vercel: root `frontend/`, `API_BASE_URL=https://….up.railway.app` only
- [ ] Set Railway `CORS_ORIGINS` to the Vercel URL; redeploy API if needed
- [ ] Confirm Vercel has **no** `LLM_API_KEY`

#### Deliverables

- Live Railway URL
- Live Vercel URL

#### Exit criteria

- [ ] Hosted UI loads locations from Railway
- [ ] Submit recommendations shows cards or fallback
- [ ] E7 / Phase 11 smoke list recorded

---

### Phase 11 — Hosted evaluation

#### Goal

Prove Path 2A live, not only locally.

#### Tasks

- [ ] Run [eval.md](./eval.md) Phase 10/11 rows (`E7-*` / hosted checks)
- [ ] Record Railway + Vercel URLs in eval sign-off
- [ ] Confirm fallback if Railway key unset

#### Exit criteria

- [ ] All hosted P0 items Pass

---

## Dependency graph

```mermaid
flowchart TD
    P0[0-6 Done: local MVP] --> P8[8 START: Stitch frontend]
    P8 --> P9[9 API CORS + PORT]
    P9 --> P10[10 Railway then Vercel]
    P10 --> P11[11 Hosted eval]
```

Phase 8 can start immediately. Phase 9 can overlap once the frontend has a local API URL.

---

## What the other app should not do

- Do not reimplement loader, filter, LLM client, or Streamlit
- Do not add Postgres/SQLite
- Do not deploy Streamlit to Vercel
- Do not call Google Maps / Places
- Do not put LLM keys on Vercel
- Do not invent extra pages beyond the Stitch single-page states

---

## Definition of done (remaining)

1. `frontend/` matches [zomato_sample](./zomato_sample/README.md)
2. FastAPI uses `CORS_ORIGINS` and `$PORT`
3. Vercel UI → Railway API → parquet + LLM/fallback
4. Hosted eval P0 items pass

---

## Related documents

- [Architecture](./architecture.md)
- [Deployment Plan](./deployment-plan.md)
- [Edge Cases](./edge-case.md)
- [Evaluation](./eval.md)
- [Frontend design (Stitch)](./zomato_sample/README.md)
- [Problem Statement](./problemStatement.md)
