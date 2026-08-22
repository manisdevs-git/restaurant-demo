# Deployment Plan — Railway + Vercel (fixed)

> **Project:** `restaurant-demo`  
> **Reference:** [Architecture](./architecture.md) §10 | [Implementation Plan](./implementation-plan.md) Phases 8–11  
> **Fixed:** FastAPI on Railway, React/Next on Vercel. Streamlit local-only. **No database.**

Phase 8–9 coding is done. Phase 10 deploys this stack.

---

## 1. Goal

| Host | Role | Status |
|---|---|---|
| **[Railway](https://railway.com/)** | FastAPI, parquet cache, Hugging Face ingest, LLM | Code ready; deploy in Phase 10 |
| **[Vercel](https://vercel.com/)** | React/Next UI → Railway via `API_BASE_URL` | `frontend/` built; deploy in Phase 10 |

The browser never holds an LLM key. Vercel only knows the backend URL.

**Out of scope:** Streamlit Cloud. Do not deploy `ui/` to Vercel. Do not add Postgres.

---

## 2. Topology

```mermaid
flowchart LR
    User --> Vercel[Vercel<br/>React / Next.js]
    Vercel -->|API_BASE_URL| Railway[Railway<br/>FastAPI]
    Railway --> Cache[(Parquet cache)]
    Railway --> LLM[Gemini / OpenAI / Groq]
    Railway -.-> HF[Hugging Face on first boot]
```

Local today: `uvicorn` + Streamlit. After Phase 8: also `frontend/` → `http://localhost:8000`.

---

## 3. What runs where

| Concern | Railway | Vercel | Local Streamlit |
|---|---|---|---|
| Restaurant dataset | Yes | No | No (calls API) |
| `/health`, `/metadata/*`, `/recommendations` | Yes | No | No |
| LLM SDK + `LLM_API_KEY` | Yes | **No** | No |
| Preference form + result cards | No | Yes (Stitch UI) | Yes (demo only) |

---

## 4. Railway (backend)

### 4.1 Runtime (Phase 9)

- Python 3.10+
- Start: `uvicorn src.main:app --host 0.0.0.0 --port $PORT`
- Wired in repo: `Procfile` and `railway.toml`

### 4.2 Environment variables (Railway)

| Variable | Required | Notes |
|---|---|---|
| `LLM_PROVIDER` | Yes | `google`, `openai`, or `groq` |
| `LLM_API_KEY` | Yes for LLM path | Missing key → fallback ranking |
| `LLM_MODEL` | Yes | `gemini-3.5-flash-lite` — not retired `gemini-2.5-flash` |
| `DATASET_NAME` | No | Default Hugging Face id |
| `CACHE_PATH` | No | Default `data/processed/restaurants.parquet` |
| `MAX_CANDIDATES` | No | Default `30` |
| `TOP_K` | No | Default `5` |
| `CORS_ORIGINS` | Yes in prod | Comma-separated Vercel URL(s). Local default: `http://localhost:3000,http://127.0.0.1:3000` |

### 4.3 Data on first boot (file cache, not a DB)

1. Prefer a valid parquet cache if the image/volume has one (`CACHE_PATH`, default `data/processed/restaurants.parquet`).
2. Otherwise download `ManikaSaini/zomato-restaurant-recommendation` and write the cache.
3. If both fail: `/health` stays up (`200` / `{ "status": "ok" }`); data routes return **503**.

Railway disk is ephemeral unless you persist the file. Pick one:

| Option | How | Trade-off |
|---|---|---|
| **Re-download on cold start** | Default if no parquet in the image | Slow first request; can OOM on small Railway plans |
| **Baked parquet (current)** | `data/processed/restaurants.parquet` is committed so Nixpacks ships the cache | Fast boot; refresh needs a rebuild |
| **Volume** | Attach a Railway volume and set `CACHE_PATH` to a path on that volume | Survives redeploys; still a file |
| **Bake into image** | Copy a built `restaurants.parquet` into the deploy artifact | Faster boot; image is larger; refresh needs a rebuild |

Do not add Postgres or SQLite for this milestone.

### 4.4 CORS (Phase 9)

`CORS_ORIGINS` is a comma-separated allow-list. `allow_origins=["*"]` is removed.

Local default: `http://localhost:3000`, `http://127.0.0.1:3000`. In production set Railway `CORS_ORIGINS` to the Vercel URL(s). Unknown origins are rejected.

---

## 5. Vercel (frontend)

### 5.1 App (Phase 8)

- Source: `frontend/` (Next.js or Vite React) — **create in Phase 8**
- Visual source of truth: [zomato_sample](./zomato_sample/README.md)
- Calls Railway, not Streamlit

### 5.2 Environment variables (Vercel)

| Variable | Required | Notes |
|---|---|---|
| `API_BASE_URL` | Yes | Railway public URL, no trailing slash |

Do **not** set `LLM_API_KEY`, `LLM_PROVIDER`, or `LLM_MODEL` on Vercel.

### 5.3 Client behavior

- `GET {API_BASE_URL}/health`
- `GET {API_BASE_URL}/metadata/locations`
- `GET {API_BASE_URL}/metadata/cuisines?location=...`
- `POST {API_BASE_URL}/recommendations`
- States: idle, loading, success, fallback, empty, error (Stitch)

---

## 6. Deploy sequence (Phase 10 only)

1. Phase 8 and 9 complete.
2. Push to GitHub.
3. Railway from repo; set backend env; deploy.
4. `GET https://<railway>/health` → `{ "status": "ok" }`.
5. Vercel from `frontend/`; set `API_BASE_URL`; deploy.
6. Set Railway `CORS_ORIGINS` to the Vercel URL; redeploy API if needed.
7. Smoke tests below.

---

## 7. Smoke tests (Phase 11)

| Check | Action | Pass |
|---|---|---|
| API live | `curl https://<railway>/health` | `200` + `ok` |
| Metadata | `curl https://<railway>/metadata/locations` | JSON list |
| Recommend | `POST /recommendations` Bangalore / medium / Italian | 200 |
| UI | Vercel URL, same prefs | Cards render |
| CORS | Browser from Vercel | No CORS error |
| Fallback | Unset Railway `LLM_API_KEY` | `llm_used: false` |
| Secrets | Vercel env | No LLM key |

Also [eval.md](./eval.md) hosted rows.

---

## 8. Local vs hosted

| Mode | API | UI |
|---|---|---|
| Local now | `uvicorn src.main:app --reload` | Streamlit `ui/app.py` |
| Local after Phase 8 | same | `frontend/` + optional Streamlit |
| Hosted | Railway | Vercel only |

---

## 9. Remaining coding (before you click Deploy)

| Phase | Item |
|---|---|
| 8 | `frontend/` matching zomato_sample |
| 9 | `CORS_ORIGINS` in config + FastAPI — **done** |
| 9 | `$PORT` start file — **done** (`Procfile`, `railway.toml`) |
| 9 | 503 when store not ready — **done** |
| 10 | Railway + Vercel env and hosts |
| 10 | README hosted env tables |

---

## 10. Related documents

- [Implementation Plan](./implementation-plan.md) — **start Phase 8**
- [Problem Statement](./problemStatement.md)
- [Architecture](./architecture.md)
- [Edge Cases](./edge-case.md)
- [Evaluation](./eval.md)
- [Frontend design (Stitch)](./zomato_sample/README.md)
