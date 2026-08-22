> **Live project contract (this repo):** sibling files in `@data/`. Workshop text below is historical.  
> **Fixed deploy:** Railway (FastAPI) + Vercel (React/Next). No database.  
> **Done locally:** Phases 0–6 (API, parquet, LLM, Streamlit, tests).  
> **Start next:** [implementation-plan.md](./implementation-plan.md) **Phase 8** using [zomato_sample](./zomato_sample/README.md).

Connect with me → [https://www.linkedin.com/in/sakshamarora9575/](https://www.linkedin.com/in/sakshamarora9575/) [https://topmate.io/sakshamarora](https://topmate.io/sakshamarora) 

### Problem Statement

Problem Statement: AI-Powered Restaurant Recommendation System (Zomato Use Case)

You are tasked with building an **AI-powered restaurant recommendation service** inspired by Zomato. The system should intelligently suggest restaurants based on user preferences by combining structured data with a Large Language Model (LLM).

Objective

Design and implement an application that:

* Takes user preferences (such as location, budget, cuisine, and ratings)  
* Uses a real-world dataset of restaurants  
* Leverages an LLM to generate personalized, human-like recommendations  
* Displays clear and useful results to the user

System Workflow

1. **Data Ingestion**  
   * Load and preprocess the Zomato dataset from Hugging Face ([https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation) )  
   * Extract relevant fields such as restaurant name, location, cuisine, cost, rating, etc.  
2. **User Input**  
   * Collect user preferences:  
     * Location (e.g., Delhi, Bangalore)  
     * Budget (low, medium, high)  
     * Cuisine (e.g., Italian, Chinese)  
     * Minimum rating  
     * Any additional preferences (e.g., family-friendly, quick service)  
3. **Integration Layer**  
   * Filter and prepare relevant restaurant data based on user input  
   * Pass structured results into an LLM prompt  
   * Design a prompt that helps the LLM reason and rank options  
4. **Recommendation Engine**  
   * Use the LLM to:  
     * Rank restaurants  
     * Provide explanations (why each recommendation fits)  
     * Optionally summarize choices  
5. **Output Display**  
   * Present top recommendations in a user-friendly format:  
     * Restaurant Name  
     * Cuisine  
     * Rating  
     * Estimated Cost  
     * AI-generated explanation

### STEPS

1. Create a docs folder   
   1. problemStatement.md / context.md   
      1. Entire problem statement context will stored   
   2. architecture.md   
      1. Generate the detailed architecture for this project using @docs/problemStatement.md   
   3. implementation-plan.md   
      1. phase-wise   
   4. edgecase.md and eval.md   
   5. [https://drive.google.com/file/d/1gEUtG7yRsFhtA1zsqooTulcuS0L7fyL4/view?usp=sharing](https://drive.google.com/file/d/1gEUtG7yRsFhtA1zsqooTulcuS0L7fyL4/view?usp=sharing) 

2. Start the implementation  
   1. Phase-wise implementation properly    
   2. Testing   
   3. Manual testing 

### AI TOOLS

1. **Cursor**   
2. **Antigravity**  
3. **Windsurf**   
4. VS Code \+ Claude/ Github copilot   
5. **Qoder** 

### API KEY

1. [https://aistudio.google.com/](https://aistudio.google.com/)   
2. [https://console.groq.com/keys](https://console.groq.com/keys) 

### Prompts 

1. Update the @docs/problemStatement.md so that proper context of this project and problem that we are solving is stored there    
2. Generate the **detailed** architecture for this project using @docs/problemStatement.md    
3. Generate **phase-wise** implementation plan using @docs/architecture.md @docs/problemStatement.md   
4. Generate edgecase.md for this project using @docs/architecture.md and @docs/[implementation-plan.md](http://implementation-plan.md) and for each phase we can have a eval.md which tells the Evaluation criteria for each phase  
5. Implement phase0 as per the @docs/implementation-plan.md    
6. Implement phase1 as per the @docs/implementation-plan.md    
7. Implement phase2 as per the @docs/implementation-plan.md   
8. LLM used in this project will be Groq update that in @docs/implementation-plan.md and @docs/architecture.md  
   Implement phase3 as per the @docs/implementation-plan.md  
9. Implement phase4 as per the @docs/implementation-plan.md and develop a basic frontend in phase5 as per @docs/implementation-plan.md so that manual testing we can do   
10. Run backend and frontend   
11. We will deploy this project on streamlit create an deploymentPlan.md file with the deployment details   
12. Do the necessary changes for streamlit deployment    
13. Push the project on github **\<YOUR GITHUB REPO LINK\>**  
14. Create an account on streamlit \- [https://share.streamlit.io/](https://share.streamlit.io/) (From github)   
15. Create an app using Github (Select repo link)   
    1. UPDATE env file content in ADVANCE SETTING   
16. You can do testing 

Improving the frontend 

- Generate a prompt for google stitch that I can give there to have proper frontend for this Application  
- Once we have the images, give images to cursor   
- Necessary code changes for that frontend on cursor  
- **Design pack (checked in):** [@data/zomato_sample](./zomato_sample/README.md) — Stitch screens + Saffron & Sage. `frontend/` must match this single-page design. 

### DEPLOYMENT

**Backend \+ Frontend → Streamlit** 

RAG APPLICATION → 

- Generate a deployment-plan.md for deploying this project, backend we can deploy on railway and frontend we can deploy on vercel   
- Implement the coding change necessary for railway deployment as per the @[deployment-plan.md](http://deployment-plan.md)   
- Push to github   
- Railway (env → LLM API key) and deploy URL → xyz.railway.com   
- Implement the coding changes for vercel for frontend deployment   
- Push to github deploy on vercel → env → backend URL → xyz.railway.com

Backend

- Railway → [https://railway.com/](https://railway.com/)  

Frontend 

- **Vercel** [https://vercel.com/](https://vercel.com/) 

### Architecture 

Architecture: AI-Powered Restaurant Recommendation System

This document describes the technical architecture for the Zomato-inspired restaurant recommendation service. It is derived from \[docs/context.md\](./context.md) and defines components, data flows, interfaces, and implementation guidance for a greenfield build.

---

Table of Contents

1. Goals and Constraints  
2. High-Level Architecture  
3. Logical Layers  
4. Component Design  
5. Data Architecture  
6. Request Lifecycle  
7. LLM Integration Architecture  
8. API Design  
9. Presentation Layer  
10. Cross-Cutting Concerns  
11. Proposed Repository Structure  
12. Technology Options  
13. Deployment Topology  
14. Non-Functional Requirements  
15. Future Extensions

---

Goals and Constraints

Primary Goals

| Goal | Description |
| ----- | ----- |
| **Personalization** | Recommendations reflect location, budget, cuisine, rating, and free-text preferences |
| **Explainability** | Each result includes an LLM-generated rationale, not only structured fields |
| **Grounding** | Suggestions must come from the real Zomato dataset—no fabricated restaurants |
| **Usability** | Clear input form and scannable output (name, cuisine, rating, cost, explanation) |

Architectural Constraints

* **Filter before generate**: Apply deterministic filters on structured data before calling the LLM to control cost, latency, and hallucination risk.  
* **Bounded context**: Pass only a capped set of candidate restaurants into the prompt (e.g., top 20–50 after filtering).  
* **Structured \+ generative**: Dataset fields are source of truth; LLM ranks and explains within that candidate set.  
* **Single-tenant MVP**: No multi-user auth required for initial milestone; design should allow adding it later.

Out of Scope (Initial Milestone)

* User accounts, saved favorites, or order placement  
* Real-time restaurant availability or live Zomato API integration  
* Fine-tuned custom models (use hosted LLM APIs)  
* Geographic routing or map visualization (optional later)

---

High-Level Architecture

The system follows a **pipeline architecture**: ingest once (or on schedule), serve many recommendation requests through filter → prompt → LLM → render.

flowchart TB  
    subgraph External  
        HF\[(Hugging Face Dataset)\]  
        LLM\_API\[LLM Provider API\]  
    end

    subgraph Application  
        UI\[Presentation Layer\<br/\>Web UI / CLI\]  
        API\[Application API\<br/\>REST or in-process\]  
        ORCH\[Recommendation Orchestrator\]  
        FILTER\[Filter Service\]  
        PROMPT\[Prompt Builder\]  
        PARSER\[Response Parser\]  
        CACHE\[(Optional Cache)\]  
    end

    subgraph Data  
        STORE\[(Restaurant Store\<br/\>Parquet / SQLite / in-memory)\]  
    end

    HF \--\>|ingest & preprocess| STORE  
    UI \--\>|user preferences| API  
    API \--\> ORCH  
    ORCH \--\> FILTER  
    FILTER \--\>|read candidates| STORE  
    FILTER \--\> PROMPT  
    PROMPT \--\> LLM\_API  
    LLM\_API \--\> PARSER  
    PARSER \--\> ORCH  
    ORCH \--\> API  
    API \--\> UI  
    ORCH \-.-\> CACHE

Architecture Style

| Aspect | Choice | Rationale |
| ----- | ----- | ----- |
| **Style** | Layered pipeline \+ orchestrator | Matches context workflow; easy to test each stage |
| **Coupling** | Orchestrator coordinates services; no direct UI → LLM | Clear boundaries, swappable LLM provider |
| **State** | Stateless request handling; restaurant data in local store | Simple deployment for learning/milestone |
| **Sync vs async** | Synchronous for MVP; async job queue optional later | User waits for recommendations in one session |

---

Logical Layers

┌────────────────────────────────────────────────────────────────────────────┐  
│                        PRESENTATION LAYER                                  │  
│  Forms (location, budget, cuisine, rating, extras) · Results cards/list   │  
└────────────────────────────────────────────────────────────────────────────┘  
                                      │  
                                      ▼  
┌────────────────────────────────────────────────────────────────────────────┐  
│                        APPLICATION / API LAYER                             │  
│  Validate input · Map DTOs · Invoke orchestrator · Return JSON/view models │  
└────────────────────────────────────────────────────────────────────────────┘  
                                      │  
                                      ▼  
┌────────────────────────────────────────────────────────────────────────────┐  
│                        DOMAIN / ORCHESTRATION LAYER                        │  
│  RecommendationOrchestrator: filter → build prompt → LLM → parse → rank   │  
└────────────────────────────────────────────────────────────────────────────┘  
                                      │  
                    ┌─────────────────┼─────────────────┐  
                    ▼                 ▼                 ▼  
┌──────────────────────┐ ┌──────────────────┐ ┌────────────────────────────┐  
│   DATA ACCESS LAYER  │ │  INTEGRATION     │ │  RECOMMENDATION ENGINE     │  
│   Restaurant repo    │ │  Prompt builder  │ │  LLM client \+ parser       │  
│   Filter queries     │ │  Template mgmt   │ │  Ranking instructions      │  
└──────────────────────┘ └──────────────────┘ └────────────────────────────┘  
                    │  
                    ▼  
┌────────────────────────────────────────────────────────────────────────────┐  
│                        DATA INGESTION LAYER (offline / startup)            │  
│  Hugging Face loader · normalize · persist · index                         │  
└────────────────────────────────────────────────────────────────────────────┘  
---

Component Design

1\. Data Ingestion Pipeline

**Responsibility**: Load the Zomato dataset from Hugging Face, normalize schema, and persist for fast filtering.

| Sub-component | Role |
| ----- | ----- |
| DatasetLoader | Fetch dataset via datasets library or HF hub |
| SchemaNormalizer | Map raw columns → canonical Restaurant model |
| Preprocessor | Clean nulls, normalize location strings, parse cuisine lists, map cost to budget bands |
| PersistenceWriter | Write to Parquet, SQLite, or pickle for runtime reads |

**Execution modes**:

* **Startup load**: Load into memory on app boot (fine for milestone-sized data)  
* **CLI ingest**: python \-m app.ingest writes artifacts to data/processed/  
* **Scheduled refresh**: Cron/job to re-fetch dataset (future)

**Normalization rules (examples)**:

| Raw concept | Canonical field | Notes |
| ----- | ----- | ----- |
| Restaurant name | name: str | Trim, dedupe key component |
| City / locality | location: str | Case-insensitive match for user input |
| Cuisines | cuisines: list\[str\] | Split comma-separated; lowercase |
| Cost for two / price | estimated\_cost: float | Derive budget\_band: low | medium | high via configurable thresholds |
| Aggregate rating | rating: float | Filter rating \>= min\_rating |
| Address, votes, etc. | optional metadata | Pass to LLM only if useful |

---

2\. Restaurant Store & Repository

**Responsibility**: Abstract read access to preprocessed restaurants.

RestaurantRepository  
├── get\_all() \-\> list\[Restaurant\]  
├── filter(criteria: FilterCriteria) \-\> list\[Restaurant\]  
└── get\_by\_ids(ids: list\[str\]) \-\> list\[Restaurant\]

**FilterCriteria** (from user input):

| Field | Type | Filter logic |
| ----- | ----- | ----- |
| location | str | Substring or exact match on city/locality (configurable) |
| budget | enum | Map to budget\_band |
| cuisine | str | Any-match on cuisines list |
| min\_rating | float | rating \>= min\_rating |
| additional\_preferences | str | Not filtered structurally; forwarded to LLM |

**Post-filter ranking (pre-LLM)**:

* Sort by rating descending, then by votes if available  
* **Cap** candidates at MAX\_CANDIDATES (e.g., 30\) before prompt construction

---

3\. User Input Module

**Responsibility**: Collect and validate preferences at the presentation or API boundary.

**Input model** (UserPreferences):

\# Conceptual schema (language-agnostic)  
UserPreferences:  
  location: str              \# required  
  budget: Literal\["low", "medium", "high"\]  \# required  
  cuisine: str               \# required  
  min\_rating: float           \# required, e.g. 3.5  
  additional\_preferences: str | None  \# optional free text  
  top\_k: int \= 5             \# optional, number of recommendations to return

**Validation**:

* Reject empty location/cuisine  
* min\_rating in \[0, 5\]  
* Normalize strings (trim, title-case location for display)

---

4\. Filter Service

**Responsibility**: Apply deterministic filters; return candidate list.

FilterService.filter(preferences, repository) \-\> FilterResult  
  ├── candidates: list\[Restaurant\]  
  ├── total\_before\_cap: int  
  └── applied\_filters: dict  \# for logging/debug

**Edge cases**:

| Scenario | Behavior |
| ----- | ----- |
| Zero matches after hard filters | Return empty result; UI shows message; **skip LLM call** |
| Too many matches | Cap \+ pre-sort by rating before LLM |
| Ambiguous location | Fuzzy match or suggest closest cities (future) |

---

5\. Integration Layer (Prompt Builder)

**Responsibility**: Turn UserPreferences \+ candidates into a single LLM prompt with clear instructions.

**Prompt structure**:

1. **System message**: Role (restaurant advisor), constraints (only recommend from provided list, no inventing venues)  
2. **User context**: Serialized preferences including additional\_preferences  
3. **Candidate block**: JSON or markdown table of restaurants (id, name, location, cuisines, rating, cost, budget\_band)  
4. **Task instructions**: Rank top N, explain each, optional one-paragraph summary  
5. **Output format**: Request JSON for reliable parsing (see below)

**Example output contract** (recommended):

{  
  "summary": "Brief overview of the selection for this user.",  
  "recommendations": \[  
    {  
      "restaurant\_id": "abc123",  
      "rank": 1,  
      "explanation": "Why this fits location, budget, cuisine, and extra preferences."  
    }  
  \]  
}  
---

6\. Recommendation Engine (LLM Client)

**Responsibility**: Call LLM, handle retries, parse structured response, merge with dataset records.

| Sub-component | Role |
| ----- | ----- |
| LLMClient | Thin wrapper over OpenAI / Anthropic / Ollama / etc. |
| PromptTemplates | Versioned templates for A/B and iteration |
| ResponseParser | JSON parse, validate ranks/ids, fallback on malformed output |
| RecommendationMerger | Join LLM output with Restaurant entities by restaurant\_id |

**Ranking policy**:

* **Primary**: LLM order in recommendations\[\].rank  
* **Fallback**: If parse fails, return top-K by rating from filtered list with generic explanation

**Token management**:

* Send minimal fields per candidate  
* Cap candidate count  
* Truncate long additional\_preferences if needed

---

7\. Recommendation Orchestrator

**Responsibility**: Single entry point for the recommendation use case.

RecommendRestaurantsUseCase.execute(preferences) \-\> RecommendationResponse

Steps:  
  1\. Validate preferences  
  2\. candidates \= FilterService.filter(...)  
  3\. if candidates.empty: return empty response  
  4\. prompt \= PromptBuilder.build(preferences, candidates)  
  5\. raw \= LLMClient.complete(prompt)  
  6\. parsed \= ResponseParser.parse(raw)  
  7\. results \= Merger.merge(parsed, candidates)  
  8\. return RecommendationResponse(summary, results)

This is the **only** component the API layer should call for the main flow.

---

8\. Output / Presentation Layer

**Responsibility**: Render RecommendationResponse for humans.

**Per-item view model** (RecommendationCard):

| Field | Source |
| ----- | ----- |
| Restaurant name | Dataset |
| Cuisine | Dataset (cuisines joined) |
| Rating | Dataset |
| Estimated cost | Dataset |
| AI explanation | LLM |
| Rank | LLM |
| Location | Dataset (optional display) |

**UI patterns**:

* Form section → loading state → results grid or list  
* Show summary above cards if present  
* Empty state and error banners

---

Data Architecture

Canonical Domain Model  
Restaurant  
├── id: str  
├── name: str  
├── location: str  
├── cuisines: list\[str\]  
├── rating: float  
├── estimated\_cost: float  
├── budget\_band: "low" | "medium" | "high"  
└── metadata: dict (optional)

UserPreferences  
├── location, budget, cuisine, min\_rating  
├── additional\_preferences: optional str  
└── top\_k: int

Recommendation  
├── restaurant: Restaurant  
├── rank: int  
└── explanation: str

RecommendationResponse  
├── summary: optional str  
└── recommendations: list\[Recommendation\]

Dataset Source

| Property | Value |
| ----- | ----- |
| **Provider** | Hugging Face |
| **Dataset** | ManikaSaini/zomato-restaurant-recommendation |
| **URL** | [https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation) |

Ingestion must **inspect actual column names** on first load and map them in SchemaNormalizer—do not assume column names without verification.

Budget Band Mapping

Configurable thresholds on estimated\_cost (example defaults—tune after exploring data):

| Band | Example rule |
| ----- | ----- |
| low | cost ≤ 500 |
| medium | 500 \< cost ≤ 1500 |
| high | cost \> 1500 |

User selects budget; filter keeps restaurants where budget\_band matches.

---

Request Lifecycle

Sequence Diagram  
sequenceDiagram  
    actor User  
    participant UI  
    participant API  
    participant Orch as Orchestrator  
    participant Filter  
    participant Repo as RestaurantRepository  
    participant Prompt as PromptBuilder  
    participant LLM  
    participant Parser

    User-\>\>UI: Submit preferences  
    UI-\>\>API: POST /recommendations  
    API-\>\>Orch: execute(preferences)  
    Orch-\>\>Filter: filter(preferences)  
    Filter-\>\>Repo: query(criteria)  
    Repo--\>\>Filter: restaurants\[\]  
    Filter--\>\>Orch: candidates\[\]

    alt no candidates  
        Orch--\>\>API: empty response  
    else has candidates  
        Orch-\>\>Prompt: build(preferences, candidates)  
        Prompt--\>\>Orch: prompt  
        Orch-\>\>LLM: complete(prompt)  
        LLM--\>\>Orch: raw text  
        Orch-\>\>Parser: parse(raw)  
        Parser--\>\>Orch: structured ranks \+ explanations  
        Orch--\>\>API: RecommendationResponse  
    end

    API--\>\>UI: JSON  
    UI--\>\>User: Display cards

Latency Budget (MVP targets)

| Stage | Target |
| ----- | ----- |
| Filter \+ DB read | \< 100 ms (in-memory) |
| LLM call | 2–15 s (provider-dependent) |
| Parse \+ merge | \< 50 ms |
| **End-to-end** | Dominated by LLM; show loading indicator |

---

LLM Integration Architecture

Provider Abstraction  
interface LLMClient:  
  complete(messages: list\[Message\], options: CompletionOptions) \-\> str

Implementations: OpenAIClient, AnthropicClient, OllamaClient for local dev.

Prompting Principles

1. **Grounding**: Explicitly list allowed restaurant\_id values; instruct model not to add restaurants outside the list.  
2. **Preference-aware ranking**: Weight location and cuisine heavily; use additional\_preferences for tie-breaking and tone.  
3. **Structured output**: Prefer JSON mode / response\_format when supported.  
4. **Determinism vs creativity**: Low temperature (0.2–0.5) for stable rankings; slightly higher for explanation prose if desired.

Failure Handling

| Failure | Mitigation |
| ----- | ----- |
| API timeout | Retry once with backoff; then fallback ranking |
| Invalid JSON | Regex extract JSON block; else rating-based fallback |
| Unknown restaurant\_id in response | Drop entry; log warning |
| Rate limit | Queue or return cached result for identical preferences (optional) |

Cost Control

* Hard cap on candidates sent to LLM  
* Cache responses keyed by hash of (preferences, candidate\_ids) optional  
* Batch ingest offline; never call LLM during ingest

---

API Design

REST Endpoints (if web/API split)

| Method | Path | Description |
| ----- | ----- | ----- |
| POST | /api/v1/recommendations | Generate recommendations from body |
| GET | /api/v1/health | Liveness |
| GET | /api/v1/metadata/locations | Optional: distinct cities for autocomplete |
| GET | /api/v1/metadata/cuisines | Optional: distinct cuisines for dropdown |

Request / Response

**Request body**:

{  
  "location": "Bangalore",  
  "budget": "medium",  
  "cuisine": "Italian",  
  "min\_rating": 4.0,  
  "additional\_preferences": "family-friendly, quick service",  
  "top\_k": 5  
}

**Response body**:

{  
  "summary": "Five strong Italian options in Bangalore within a medium budget.",  
  "recommendations": \[  
    {  
      "rank": 1,  
      "restaurant": {  
        "id": "r1",  
        "name": "Example Bistro",  
        "location": "Bangalore",  
        "cuisines": \["Italian", "Continental"\],  
        "rating": 4.5,  
        "estimated\_cost": 1200,  
        "budget\_band": "medium"  
      },  
      "explanation": "Highly rated Italian restaurant matching your budget and family-friendly preference."  
    }  
  \],  
  "meta": {  
    "candidates\_considered": 28,  
    "filters\_applied": \["location", "budget", "cuisine", "min\_rating"\]  
  }  
}

**Error responses**: 400 validation, 502 LLM upstream failure, 503 if store not loaded.

---

Presentation Layer

Option A: Streamlit (fastest milestone)

* Single Python app: form \+ st.spinner \+ result cards  
* Calls orchestrator in-process (no separate API)

Option B: React \+ FastAPI

* FastAPI implements API layer; React form and results page  
* Better separation for portfolio/demo

UI Flow  
\[Preference Form\] → \[Submit\] → \[Loading\] → \[Summary (optional)\] → \[Recommendation Cards × top\_k\]

Form fields map 1:1 to UserPreferences. Use selects for budget and datalists for location/cuisine if metadata endpoints exist.

---

Cross-Cutting Concerns

Configuration

Environment-driven settings:

| Variable | Purpose |
| ----- | ----- |
| LLM\_PROVIDER | openai / anthropic / ollama |
| LLM\_API\_KEY | Provider secret |
| LLM\_MODEL | Model name |
| DATA\_PATH | Processed restaurant artifact path |
| MAX\_CANDIDATES | Cap before LLM |
| BUDGET\_LOW\_MAX, etc. | Band thresholds |

Use .env locally; never commit secrets.

Logging & Observability

* Log filter counts, prompt token estimate, LLM latency, parse success/failure  
* Correlation id per request for debugging  
* Optional: log prompt/response redacted in dev only

Security

* Validate and sanitize all user strings (max length on additional\_preferences)  
* No SQL from user input—parameterized queries or in-memory filter only  
* Rate-limit public API if deployed

Testing Strategy

| Layer | Test type |
| ----- | ----- |
| SchemaNormalizer | Unit tests with sample HF rows |
| FilterService | Unit tests for each filter dimension |
| PromptBuilder | Snapshot tests for prompt shape |
| ResponseParser | Unit tests with valid/invalid LLM JSON |
| Orchestrator | Integration test with mocked LLM |
| E2E | One golden path with recorded LLM fixture |

---

Proposed Repository Structure

zomato-milestone/  
├── docs/  
│   ├── context.md  
│   ├── problemStatement.txt  
│   └── architecture.md          \# this file  
├── data/  
│   ├── raw/                     \# optional HF download cache  
│   └── processed/               \# parquet / sqlite after ingest  
├── src/  
│   └── app/  
│       ├── \_\_init\_\_.py  
│       ├── main.py              \# entry (FastAPI / Streamlit)  
│       ├── config.py  
│       ├── models/              \# Restaurant, UserPreferences, etc.  
│       ├── ingestion/  
│       │   ├── loader.py  
│       │   ├── normalizer.py  
│       │   └── pipeline.py  
│       ├── data/  
│       │   └── repository.py  
│       ├── services/  
│       │   ├── filter\_service.py  
│       │   ├── prompt\_builder.py  
│       │   ├── llm\_client.py  
│       │   ├── response\_parser.py  
│       │   └── orchestrator.py  
│       └── api/  
│           ├── routes.py  
│           └── schemas.py  
├── tests/  
├── scripts/  
│   └── ingest.py  
├── .env.example  
├── requirements.txt  
└── README.md  
---

Technology Options

Recommended stack for a Python-centric milestone (choose one path):

| Concern | Option A (rapid) | Option B (production-shaped) |
| ----- | ----- | ----- |
| Runtime | Python 3.11+ | Python 3.11+ |
| UI | Streamlit | React \+ Vite |
| API | In-process | FastAPI |
| Data load | datasets, pandas | Same |
| Storage | In-memory / Parquet | SQLite |
| LLM | OpenAI API or Ollama local | Same |
| Config | pydantic-settings | Same |

