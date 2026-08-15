# AI-Powered Restaurant Recommendation System

> **Project:** `restaurant-demo`  
> **Use case:** Zomato-inspired restaurant recommendations powered by structured data and an LLM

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

---

## Dataset Reference

- **Source:** Hugging Face  
- **Dataset:** [zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)  
- **Expected fields:** Restaurant name, location, cuisine, cost, rating, and related metadata

---

## Notes

This document describes the problem scope for the `restaurant-demo` repository. Implementation details (framework choice, LLM provider, UI stack) are left to the developer, but the workflow above defines the required end-to-end behavior.
