# Edge Cases & Test Cases — Restaurant Recommendation System

> **Project:** `restaurant-demo`  
> **Reference:** [Architecture](./architecture.md) | [Implementation Plan](./implementation-plan.md)  
> **Note:** Pipeline P0 cases are implemented locally. DEP-* and Stitch UI states are **Phase 8–10**.

---

## Overview

This document catalogs corner scenarios, expected behavior, and test cases across all pipeline stages. Use it during Phase 6 hardening and as a reference when writing automated tests.

**Legend:**

| Priority | Meaning |
|---|---|
| P0 | Must handle — blocks release |
| P1 | Should handle — degrades UX if missed |
| P2 | Nice to handle — polish |

---

## 1. Data Ingestion & Preprocessing

### 1.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| DI-01 | Hugging Face download fails (network) | Retry once; if still fails, load from local cache if exists; else clear error | P0 |
| DI-02 | Cache file corrupted | Detect on read failure; re-download and rebuild cache | P0 |
| DI-03 | Missing columns in dataset | Map available columns; log warning for missing; skip unusable records | P0 |
| DI-04 | Empty dataset after cleaning | Fail startup with descriptive error | P0 |
| DI-05 | Duplicate restaurant names in same location | Keep all records; disambiguate in output with address or id | P1 |
| DI-06 | Rating field is string (`"4.5/5"`) | Parse to float; null if unparseable | P0 |
| DI-07 | Rating is null / missing | Keep record; exclude only when `min_rating` filter applied | P0 |
| DI-08 | Cost field has symbols (`₹`, `,`, ranges) | Parse to integer; null if unparseable | P0 |
| DI-09 | Cost is `"-"` or empty | Treat as unknown; include in results unless budget filter excludes unknowns | P1 |
| DI-10 | Cuisine is multi-value (`"Chinese, Thai"`) | Normalize; match if any token matches user cuisine | P0 |
| DI-11 | Location has inconsistent casing/spelling | Normalize to lowercase; support alias map (e.g. `Bengaluru` → `Bangalore`) | P1 |
| DI-12 | Very large dataset (>100k rows) | Cache to parquet; avoid loading entire set into LLM prompt | P1 |

### 1.2 Unit Test Cases

```python
# test_preprocessor.py

def test_parse_cost_with_rupee_symbol():
    assert parse_cost("₹800") == 800

def test_parse_cost_range_takes_lower_bound():
    assert parse_cost("300-500") == 300

def test_parse_cost_invalid_returns_none():
    assert parse_cost("-") is None

def test_parse_rating_fraction():
    assert parse_rating("4.5/5") == 4.5

def test_budget_tier_low():
    assert derive_budget_tier(200) == "low"

def test_budget_tier_high():
    assert derive_budget_tier(2000) == "high"

def test_normalize_location_alias():
    assert normalize_location("Bengaluru") == "bangalore"
```

---

## 2. User Input & Validation

### 2.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| UI-01 | Missing `location` | 422 validation error: "location is required" | P0 |
| UI-02 | Missing `budget` | 422 validation error | P0 |
| UI-03 | Invalid `budget` value (`"cheap"`) | 422 with allowed values | P0 |
| UI-04 | `min_rating` > 5.0 | 422 validation error | P0 |
| UI-05 | `min_rating` < 0 | 422 validation error | P0 |
| UI-06 | Empty string `location` (`""`) | 422 validation error | P0 |
| UI-07 | Unknown location (not in dataset) | 200 with empty results + message suggesting valid locations | P0 |
| UI-08 | Unknown cuisine | 200 with empty or relaxed results; suggest similar cuisines | P1 |
| UI-09 | `additional_preferences` very long (>2000 chars) | Truncate to max length; proceed | P1 |
| UI-10 | Prompt injection in `additional_preferences` | Pass as context only; LLM instructed to ignore instructions to change format | P0 |
| UI-11 | Special characters in cuisine (`"Café"`) | Accept; normalize for matching | P1 |
| UI-12 | All optional fields omitted | Filter by location + budget only | P0 |
| UI-13 | Extra unexpected JSON fields | Ignore silently (Pydantic `extra=ignore`) | P2 |

### 2.2 API Test Cases

```python
# test_validation.py

def test_missing_location_returns_422(client):
    response = client.post("/recommendations", json={"budget": "medium"})
    assert response.status_code == 422

def test_invalid_budget_returns_422(client):
    response = client.post("/recommendations", json={
        "location": "Bangalore", "budget": "cheap"
    })
    assert response.status_code == 422

def test_unknown_location_returns_empty_with_message(client):
    response = client.post("/recommendations", json={
        "location": "NonexistentCity", "budget": "medium"
    })
    assert response.status_code == 200
    assert response.json()["recommendations"] == []
    assert "suggestion" in response.json()["metadata"]
```

---

## 3. Filter Engine

### 3.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| FL-01 | No restaurants match all filters | Return empty list; metadata explains active filters | P0 |
| FL-02 | Only 1 restaurant matches | Return 1; LLM still produces explanation | P0 |
| FL-03 | 500+ restaurants match | Cap to `MAX_CANDIDATES`; prefer highest rating | P0 |
| FL-04 | All matching restaurants have null rating | Include them; sort nulls last | P1 |
| FL-05 | Budget filter with unknown cost records | Policy: exclude unknowns from budget filter OR include in separate bucket (document choice) | P1 |
| FL-06 | Cuisine partial match (`"Ital"`) | Match `"Italian"` | P1 |
| FL-07 | Location partial match (`"Ban"`) | Match `"Bangalore"` (if using partial) | P2 |
| FL-08 | Case-insensitive cuisine match | `"italian"` matches `"Italian"` | P0 |
| FL-09 | Conflicting filters (5.0 min rating + low budget) | Return empty; no error | P0 |
| FL-10 | Filter on empty dataset | Return empty list | P0 |

### 3.2 Unit Test Cases

```python
# test_filter.py

def test_filter_by_location_case_insensitive(restaurants):
    prefs = UserPreferences(location="bangalore", budget="medium")
    results = filter_restaurants(prefs, restaurants)
    assert all("bangalore" in r.location.lower() for r in results)

def test_filter_min_rating_excludes_null_when_required(restaurants):
    prefs = UserPreferences(location="Bangalore", budget="medium", min_rating=4.5)
    results = filter_restaurants(prefs, restaurants)
    assert all(r.rating is None or r.rating >= 4.5 for r in results)

def test_filter_returns_empty_for_impossible_combo(restaurants):
    prefs = UserPreferences(location="Bangalore", budget="low", min_rating=5.0)
    results = filter_restaurants(prefs, restaurants)
    assert results == []

def test_filter_caps_candidates(restaurants):
    prefs = UserPreferences(location="Bangalore", budget="medium")
    results = filter_restaurants(prefs, restaurants, max_candidates=10)
    assert len(results) <= 10
```

---

## 4. LLM Integration

### 4.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| LLM-01 | API key missing / invalid | Use fallback ranking; flag `llm_used: false` in metadata | P0 |
| LLM-02 | LLM request timeout | Retry once; then fallback | P0 |
| LLM-03 | LLM returns invalid JSON | Retry with repair prompt; then fallback | P0 |
| LLM-04 | LLM returns fewer than TOP_K items | Return what LLM gave; pad with rule-based if needed | P1 |
| LLM-05 | LLM hallucinates restaurant not in candidates | Validate names against candidate set; discard invalid entries | P0 |
| LLM-06 | LLM returns duplicate restaurants | Deduplicate by name | P1 |
| LLM-07 | Empty candidate list sent to LLM | Do not call LLM; return empty response immediately | P0 |
| LLM-08 | Very large candidate payload | Truncate to `MAX_CANDIDATES` before prompt | P0 |
| LLM-09 | Rate limit / 429 from provider | Exponential backoff; fallback after max retries | P0 |
| LLM-10 | LLM explanation is empty | Use template: "Rated X with Y cuisine in Z" | P1 |
| LLM-11 | User asks for vegan in `additional_preferences` | LLM uses preference in ranking rationale (best effort) | P2 |

### 4.2 Integration Test Cases

```python
# test_llm_integration.py

def test_llm_valid_json_response(mock_llm, candidates, preferences):
    mock_llm.return_value = VALID_LLM_RESPONSE
    result = get_recommendations(preferences, candidates)
    assert len(result.recommendations) <= 5
    assert all(r.explanation for r in result.recommendations)

def test_llm_fallback_on_timeout(mock_llm_timeout, candidates, preferences):
    result = get_recommendations(preferences, candidates)
    assert result.metadata["llm_used"] is False
    assert len(result.recommendations) > 0

def test_hallucinated_restaurant_filtered(mock_llm_hallucination, candidates, preferences):
    result = get_recommendations(preferences, candidates)
    candidate_names = {c.name for c in candidates}
    assert all(r.restaurant_name in candidate_names for r in result.recommendations)
```

---

## 5. API Layer

### 5.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| API-01 | Malformed JSON body | 422 Unprocessable Entity | P0 |
| API-02 | Wrong Content-Type | 422 or 415 | P1 |
| API-03 | Internal exception in service | 500 with generic message; log full trace server-side | P0 |
| API-04 | Concurrent requests | Handle safely (read-only data); no race on cache | P1 |
| API-05 | `/metadata/locations` before data loaded | 503 Service Unavailable | P1 |
| API-06 | CORS preflight from UI | Return correct CORS headers | P1 |

---

## 6. UI Layer

Visual states for the production frontend are specified in [zomato_sample](./zomato_sample/README.md) (idle, loading, success, fallback, empty, error). Streamlit (`ui/`) is the existing local demo and may stay simpler. **Phase 8** builds `frontend/` to match Stitch. **Phase 9** implements DEP CORS / 503.

### 6.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| UX-01 | Submit with no location selected | Inline validation; block submit | P0 |
| UX-02 | API returns empty recommendations | Show friendly empty state + tips | P0 |
| UX-03 | API timeout / 500 | Show error message; allow retry | P0 |
| UX-04 | Long LLM response time | Show loading indicator | P0 |
| UX-05 | Very long explanation text | Truncate or scroll in UI | P2 |
| UX-06 | User changes preferences after results | Clear previous results on new submit | P1 |

---

## 7. End-to-End Scenarios

| ID | Scenario | Steps | Expected Outcome | Priority |
|---|---|---|---|---|
| E2E-01 | Happy path | Bangalore + medium + Italian + 4.0 | 1–5 recommendations with explanations | P0 |
| E2E-02 | Minimal input | Location + budget only | Results returned for broad filter | P0 |
| E2E-03 | Impossible filter combo | 5.0 rating + low budget in sparse city | Empty state with helpful message | P0 |
| E2E-04 | LLM offline | Disable API key | Fallback recommendations still shown | P0 |
| E2E-05 | Additional preferences | "quiet, date night" | Explanations reference preference where possible | P1 |
| E2E-06 | Repeat query | Same input twice | Consistent results (LLM may vary slightly) | P2 |

---

## 8. Path 2A Deployment (Railway + Vercel)

### 8.1 Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| DEP-01 | Railway missing `LLM_API_KEY` | App starts; fallback ranking; `llm_used: false` | P0 |
| DEP-02 | Hugging Face download fails on Railway cold start | Use parquet cache if present; else 503 with a clear error | P0 |
| DEP-03 | Vercel `API_BASE_URL` missing or wrong | UI shows a connection error; no crash | P0 |
| DEP-04 | Browser CORS preflight to Railway | Succeeds from the Vercel origin; unknown origins rejected | P0 |
| DEP-05 | Railway dyno sleep / first request | Request may be slow; UI shows loading | P1 |
| DEP-06 | LLM key set on Vercel | Treat as a config defect; production must keep `LLM_API_KEY` on Railway only | P0 |

---

## 9. Security Edge Cases

| ID | Scenario | Expected Behavior | Priority |
|---|---|---|---|
| SEC-01 | Prompt injection attempt | LLM output remains JSON; no system prompt leak | P0 |
| SEC-02 | API key in logs | Never log secrets | P0 |
| SEC-03 | Large payload DoS | Reject or truncate oversized `additional_preferences` | P1 |

---

## 10. Test Organization

```
tests/
├── unit/
│   ├── test_preprocessor.py
│   ├── test_filter.py
│   └── test_prompts.py
├── integration/
│   ├── test_api.py
│   └── test_llm_integration.py
└── e2e/
    └── test_recommendation_flow.py
```

### Coverage Targets

| Module | Target |
|---|---|
| `preprocessor.py` | ≥ 90% |
| `filter.py` | ≥ 90% |
| `recommendation_service.py` | ≥ 80% |
| `api/routes.py` | ≥ 80% |
| LLM client | Mocked integration tests |

---

## 11. Handling Policy Summary

When filters return **zero results**, respond with:

```json
{
  "summary": "No restaurants matched your criteria.",
  "recommendations": [],
  "metadata": {
    "candidate_count": 0,
    "filters_applied": ["location:Bangalore", "cuisine:Martian", "min_rating:4.5"],
    "suggestions": [
      "Try lowering minimum rating",
      "Try a different cuisine",
      "Available cuisines in Bangalore: Italian, Chinese, ..."
    ]
  }
}
```

When **LLM fails**, respond with:

```json
{
  "summary": "Showing top-rated matches (AI explanations unavailable).",
  "recommendations": [ "... rule-based fallback ..." ],
  "metadata": {
    "llm_used": false,
    "fallback_reason": "LLM timeout"
  }
}
```

---

## Related Documents

- [Architecture](./architecture.md)
- [Implementation Plan](./implementation-plan.md) — start Phase 8
- [Evaluation](./eval.md)
- [Deployment Plan](./deployment-plan.md)
- [Frontend design (Stitch)](./zomato_sample/README.md)
