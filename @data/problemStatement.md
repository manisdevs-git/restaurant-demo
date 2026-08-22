# AI-Powered Restaurant Recommendation System

> **Project:** `restaurant-demo`  
> **Use case:** Zomato-inspired restaurant recommendations powered by structured data and an LLM  
> **Status:** Local MVP **done** (FastAPI + parquet + LLM + Streamlit). Remaining: Stitch `frontend/` → Railway + Vercel.  
> **Start next:** [implementation-plan.md](./implementation-plan.md) **Phase 8**

---

## Overview

Build an AI-powered restaurant recommendation service that intelligently suggests restaurants based on user preferences. The system combines a real-world restaurant dataset with a Large Language Model (LLM) to produce personalized, human-like recommendations.

---

## Objective

Design and implement an application that:

- Takes user preferences (location, budget, cuisine, ratings, and more)
- Uses a real-world dataset of restaurants
- Leverages an LLM to generate personalized, human-like recommendations
- Displays clear and useful results to the user

---

## System Workflow

### 1. Data Ingestion

- Load and preprocess the Zomato dataset from Hugging Face:  
  [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)
- Extract relevant fields such as:
  - Restaurant name
  - Location
  - Cuisine
  - Cost
  - Rating
  - Other useful metadata

### 2. User Input

Collect user preferences:

| Preference | Examples |
|---|---|
| **Location** | Delhi, Bangalore |
| **Budget** | Low, medium, high |
| **Cuisine** | Italian, Chinese |
| **Minimum rating** | e.g. 4.0+ |
| **Additional preferences** | Family-friendly, quick service |

### 3. Integration Layer

- Filter and prepare relevant restaurant data based on user input
- Pass structured results into an LLM prompt
- Design a prompt that helps the LLM reason and rank options

### 4. Recommendation Engine

Use the LLM to:

- Rank restaurants
- Provide explanations (why each recommendation fits)
- Optionally summarize choices

### 5. Output Display

Present top recommendations in a user-friendly format:

- Restaurant name
- Cuisine
- Rating
- Estimated cost
- AI-generated explanation

---

## Architecture (High Level)

```mermaid
flowchart LR
    A[Zomato Dataset] --> B[Data Ingestion & Preprocessing]
    C[User Preferences] --> D[Filter & Prepare Data]
    B --> D
    D --> E[LLM Prompt]
    E --> F[Recommendation Engine]
    F --> G[Ranked Results + Explanations]
    G --> H[User Interface]
```

---

## Key Components

| Component | Responsibility |
|---|---|
| **Dataset** | Source of truth for restaurant metadata |
| **Preprocessor** | Clean, normalize, and index restaurant records |
| **Preference collector** | Capture and validate user inputs |
| **Filter layer** | Narrow candidates by location, budget, cuisine, rating |
| **LLM integration** | Rank, explain, and optionally summarize recommendations |
| **UI / output layer** | Present results clearly to the user |

---

## Success Criteria

A successful implementation should:

1. Load and use the Hugging Face Zomato dataset reliably
2. Accept structured user preferences and apply meaningful filters
3. Send filtered, structured context to the LLM (not raw unfiltered data)
4. Return ranked recommendations with clear, personalized explanations
5. Display results in a readable, user-friendly format
6. Deploy as a split stack: FastAPI backend on Railway, React/Next frontend on Vercel

---

## Target Deployment (fixed)

| Host | Role | Secrets | Status |
|---|---|---|---|
| **Railway** | FastAPI, parquet cache, Hugging Face ingest, LLM calls | `LLM_API_KEY` and backend config | Not deployed yet |
| **Vercel** | React / Next.js UI | `API_BASE_URL` only — no LLM keys | `frontend/` not built yet |

Streamlit (`ui/`) is a **local demo only**. It is not hosted on Vercel.

Production UI must match [zomato_sample](./zomato_sample/README.md) (Google Stitch, single page, six states). That is **Phase 8**.

See [implementation-plan.md](./implementation-plan.md) (start Phase 8) and [deployment-plan.md](./deployment-plan.md) (Phases 9–10).

---

## Dataset Reference

- **Source:** Hugging Face  
- **Dataset:** [zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)  
- **Expected fields:** Restaurant name, location, cuisine, cost, rating, and related metadata

---

## Notes

This document is the problem scope. Implementation status and remaining phases live in [implementation-plan.md](./implementation-plan.md).

**Fixed:** Railway (FastAPI) + Vercel (React/Next). No database. LLM provider is configurable (`google` / Gemini, `openai`, Groq). Streamlit is local-only. Do not rebuild Phases 0–6.
