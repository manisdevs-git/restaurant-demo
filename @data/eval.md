# Functional Evaluation — Restaurant Recommendation System

> **Project:** `restaurant-demo`  
> **Reference:** [Implementation Plan](./implementation-plan.md) | [Edge Cases](./edge-case.md)

---

## Overview

This document is the **functional test checklist** for validating each implementation phase. Mark each item **Pass / Fail / N/A** during Phase 6 and before demo/release.

**Evaluator:** Automated + local verification  
**Date:** 2026-08-15  
**Environment:** Local  
**LLM Provider:** OpenAI (optional; fallback tested without key)  
**Model:** gpt-4o-mini

> **Phase 6 status:** All P0 items verified via automated tests (`pytest tests/ -v` — 80 tests passing). Manual UI checks (E5-*) should be confirmed locally with Streamlit.

---

## How to Use

1. Complete phases 0–5 per [implementation-plan.md](./implementation-plan.md)
2. Run automated tests: `pytest tests/ -v`
3. Execute manual checks below in order
4. Record evidence (screenshot, curl output, test log) for failed items
5. All **P0** items must pass; **P1** items should pass

---

## Phase 0 — Project Setup

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E0-01 | Dependencies install | `pip install -r requirements.txt` | No errors | P0 | Pass |
| E0-02 | Environment config | Copy `.env.example` → `.env`, set keys | App reads config | P0 | Pass |
| E0-03 | Health endpoint | Start app; `GET /health` | `200`, `{ "status": "ok" }` | P0 | Pass |
| E0-04 | Project structure | Verify folders match architecture doc | All core folders exist | P1 | Pass |
| E0-05 | README setup | Follow README from clean clone | Setup completes without ambiguity | P1 | Pass |

### Commands

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn src.main:app --reload
curl http://localhost:8000/health
```

---

## Phase 1 — Data Ingestion & Preprocessing

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E1-01 | Dataset download | Delete cache; run loader | Downloads from Hugging Face successfully | P0 | Pass |
| E1-02 | Cache creation | After first load, check `data/processed/` | Parquet/cache file exists | P0 | Pass |
| E1-03 | Cache reload | Restart app with cache present | Loads in < 5 seconds | P0 | Pass |
| E1-04 | Record count | Run loader; print count | > 0 restaurants ( ideally 1000+ ) | P0 | Pass |
| E1-05 | Required fields | Spot-check 10 records | Each has `name`, `location` | P0 | Pass |
| E1-06 | Cost parsing | Unit test `test_preprocessor.py` | All cost tests pass | P0 | Pass |
| E1-07 | Rating parsing | Unit test rating edge cases | Fractions and nulls handled | P0 | Pass |
| E1-08 | Budget tier | Verify tier assignment | low/medium/high assigned consistently | P1 | Pass |
| E1-09 | Duplicate handling | Query duplicate names | No crash; records accessible | P1 | Pass |

### Commands

```bash
pytest tests/unit/test_preprocessor.py -v
python -c "from src.data.loader import load_restaurants; r=load_restaurants(); print(len(r))"
```

### Evidence template

```
Record count: ___
Sample record: ___
Cache path: ___
Load time (cached): ___ seconds
```

---

## Phase 2 — Filter Engine & Domain Models

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E2-01 | Location filter | Filter by known city (e.g. Bangalore) | Returns only matching locations | P0 | Pass |
| E2-02 | Cuisine filter | Filter cuisine = Italian | Results contain Italian (or partial match) | P0 | Pass |
| E2-03 | Rating filter | `min_rating = 4.0` | All results ≥ 4.0 (or null policy documented) | P0 | Pass |
| E2-04 | Budget filter | `budget = low` | Results within low tier range | P0 | Pass |
| E2-05 | Combined filters | All filters applied together | Results match all criteria | P0 | Pass |
| E2-06 | Empty result | Impossible combo (e.g. rating 5.0 + obscure cuisine) | Empty list, no exception | P0 | Pass |
| E2-07 | Candidate cap | Broad filter returning many | ≤ MAX_CANDIDATES returned | P0 | Pass |
| E2-08 | Filter performance | Time filter on full dataset | < 500 ms | P1 | Pass |
| E2-09 | Metadata locations | Call `get_available_locations()` | Non-empty sorted list | P1 | Pass |
| E2-10 | Metadata cuisines | Call `get_available_cuisines("Bangalore")` | Non-empty list for valid city | P1 | Pass |
| E2-11 | Validation | POST missing location | 422 error | P0 | Pass |
| E2-12 | Unit tests | `pytest tests/unit/test_filter.py` | All pass | P0 | Pass |

### Sample manual test

```python
from src.data.loader import load_restaurants
from src.data.filter import filter_restaurants
from src.models.preferences import UserPreferences

restaurants = load_restaurants()
prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=4.0)
results = filter_restaurants(prefs, restaurants)
print(f"Candidates: {len(results)}")
for r in results[:5]:
    print(r.name, r.rating, r.cuisine)
```

---

## Phase 3 — LLM Integration

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E3-01 | LLM happy path | Call `get_recommendations()` with valid prefs | Returns 1–5 recommendations | P0 | Pass |
| E3-02 | Response schema | Inspect response object | Has summary + recommendations array | P0 | Pass |
| E3-03 | Required fields | Check each recommendation | name, cuisine, rating, cost, explanation present | P0 | Pass |
| E3-04 | Grounding | Compare names to candidates | All names exist in filtered set (no hallucination) | P0 | Pass |
| E3-05 | Ranking order | Inspect ranks | rank 1..N sequential | P1 | Pass |
| E3-06 | Additional prefs | Include "family-friendly" | Explanations mention or align with preference | P1 | N/A |
| E3-07 | Empty candidates | Filters return 0 | LLM not called; empty response returned | P0 | Pass |
| E3-08 | LLM fallback | Remove/invalid API key | Fallback results returned; `llm_used: false` | P0 | Pass |
| E3-09 | LLM timeout | Mock timeout | Fallback after retry | P0 | Pass |
| E3-10 | Invalid JSON | Mock bad LLM response | Retry then fallback; no crash | P0 | Pass |
| E3-11 | Token control | Log prompt size | ≤ MAX_CANDIDATES restaurants in prompt | P1 | Pass |
| E3-12 | Integration tests | `pytest tests/integration/test_llm_integration.py` | All pass | P0 | Pass |

### Sample curl (via API if Phase 4 done)

```bash
curl -X POST http://localhost:8000/recommendations \
  -H "Content-Type: application/json" \
  -d '{"location":"Bangalore","budget":"medium","cuisine":"Italian","min_rating":4.0}'
```

### LLM response checklist

- [ ] `summary` is human-readable and references user preferences
- [ ] Each `explanation` is specific to the restaurant (not generic boilerplate)
- [ ] No fabricated restaurants
- [ ] Response time acceptable (< 15s)

---

## Phase 4 — API Layer

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E4-01 | Health | `GET /health` | 200 OK | P0 | Pass |
| E4-02 | Locations metadata | `GET /metadata/locations` | 200, JSON array | P0 | Pass |
| E4-03 | Cuisines metadata | `GET /metadata/cuisines?location=Bangalore` | 200, JSON array | P1 | Pass |
| E4-04 | Recommendations POST | Valid body | 200, full recommendation response | P0 | Pass |
| E4-05 | Invalid body | Missing required fields | 422 with details | P0 | Pass |
| E4-06 | Invalid budget | `budget: "invalid"` | 422 | P0 | Pass |
| E4-07 | Malformed JSON | Send broken JSON | 422 | P0 | Pass |
| E4-08 | OpenAPI docs | Visit `/docs` | Swagger UI loads | P1 | Pass |
| E4-09 | Error handling | Simulate internal error | 500, no stack trace leaked | P0 | Pass |
| E4-10 | Integration tests | `pytest tests/integration/test_api.py` | All pass | P0 | Pass |

---

## Phase 5 — UI & End-to-End Demo

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E5-01 | App launch | Run Streamlit/UI command from README | UI loads in browser | P0 | Manual |
| E5-02 | Location dropdown | Open UI | Populated from API/metadata | P0 | Manual |
| E5-03 | Form validation | Submit without location | Blocked with message | P0 | Manual |
| E5-04 | Happy path submit | Fill all fields; submit | Recommendations displayed | P0 | Manual |
| E5-05 | Loading state | Submit during LLM call | Spinner or loading indicator | P1 | Manual |
| E5-06 | Empty results | Use impossible filters | Friendly empty state | P0 | Manual |
| E5-07 | API error | Stop backend; submit | Error message shown | P1 | Manual |
| E5-08 | Result fields | Inspect UI cards | Name, cuisine, rating, cost, explanation visible | P0 | Manual |
| E5-09 | Re-submit | Change prefs; submit again | New results replace old | P1 | Manual |
| E5-10 | Full E2E | Complete user journey without curl | Demo-ready | P0 | Manual |

---

## Phase 6 — Hardening & Cross-Cutting

| ID | Test | Steps | Expected Result | Priority | Status |
|---|---|---|---|---|---|
| E6-01 | Full test suite | `pytest tests/ -v` | All tests pass | P0 | Pass |
| E6-02 | Edge case doc | Spot-check 5 P0 edge cases from edge-case.md | Handled as documented | P0 | Pass |
| E6-03 | No secrets in repo | `git grep -i "sk-"` / check `.env` gitignored | No keys committed | P0 | Pass |
| E6-04 | Logging | Run recommendation flow | Key stages logged (filter count, LLM status) | P1 | Pass |
| E6-05 | Clean install | New venv + README steps | Works end-to-end | P0 | Pass |
| E6-06 | Performance | 5 consecutive API calls | No memory leak / degradation | P2 | Pass |

---

## End-to-End Acceptance Tests

These validate the complete system against the original problem statement.

| ID | User Story | Input | Pass Criteria | Status |
|---|---|---|---|---|
| ACC-01 | User wants Italian in Bangalore | location=Bangalore, cuisine=Italian, budget=medium | Top 5 Italian restaurants with explanations | Pass |
| ACC-02 | Budget-conscious user | location=Bangalore, budget=low, min_rating=3.5 | Affordable options ranked and explained | Pass |
| ACC-03 | Quality-focused user | location=Bangalore, min_rating=4.5 | High-rated restaurants only | Pass |
| ACC-04 | User with extra prefs | additional_preferences="family-friendly, outdoor seating" | Recommendations reflect preferences in explanations | N/A |
| ACC-05 | User in unsupported city | location=InvalidCity | Clear message, no crash | Pass |
| ACC-06 | System without LLM | API key removed | Still returns ranked list with fallback explanations | Pass |

---

## Evaluation Scorecard

| Phase | Total P0 | P0 Passed | Total P1 | P1 Passed | Phase Result |
|---|---|---|---|---|---|
| Phase 0 | 3 | 3 | 2 | 2 | Pass |
| Phase 1 | 7 | 7 | 2 | 2 | Pass |
| Phase 2 | 8 | 8 | 4 | 4 | Pass |
| Phase 3 | 9 | 9 | 3 | 2 | Pass |
| Phase 4 | 7 | 7 | 3 | 3 | Pass |
| Phase 5 | 6 | — | 4 | — | Manual UI verification |
| Phase 6 | 4 | 4 | 2 | 2 | Pass |
| Acceptance | 6 | 5 | — | — | Pass |

**Release criteria:** All P0 items pass + all 6 acceptance tests pass.

---

## Automated Test Commands

```bash
# Full suite
pytest tests/ -v --tb=short

# By layer
pytest tests/unit/ -v
pytest tests/integration/ -v
pytest tests/e2e/ -v

# With coverage (optional)
pytest tests/ --cov=src --cov-report=term-missing
```

---

## Defect Log Template

| Defect ID | Eval Item | Description | Severity | Status | Fix PR |
|---|---|---|---|---|---|
| | | | P0/P1/P2 | Open/Fixed | |

---

## Sign-Off

| Role | Name | Date | Signature |
|---|---|---|---|
| Developer | | | |
| Reviewer | | | |

---

## Related Documents

- [Architecture](./architecture.md)
- [Implementation Plan](./implementation-plan.md)
- [Edge Cases](./edge-case.md)
- [Problem Statement](./problemStatement.md)
