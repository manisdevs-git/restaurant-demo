# Frontend (Phase 8)

Single-page Next.js UI that matches the Google Stitch design pack in `@data/zomato_sample/`. It talks to the existing FastAPI backend. Streamlit in `ui/` stays available for local demos.

## Run locally

Terminal 1 — API:

```bash
uvicorn src.main:app --reload
```

Terminal 2 — frontend:

```bash
cd frontend
copy .env.example .env.local
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Default `API_BASE_URL` is `http://localhost:8000`.

Do not set `LLM_API_KEY` in this app. The browser only calls FastAPI.

## Environment

| Variable | Where | Notes |
|---|---|---|
| `API_BASE_URL` or `NEXT_PUBLIC_API_BASE_URL` | `frontend/.env.local` / Vercel | FastAPI origin, no trailing slash |
| `LLM_API_KEY` | Railway / backend `.env` only | Never put this on Vercel |

## UI states

Idle, loading, success, fallback, empty, and error — one page, no extra routes.
