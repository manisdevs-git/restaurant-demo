"""FastAPI application entry point."""

import logging
import threading
from collections import Counter
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import router
from src.config import settings
from src.services.restaurant_store import (
    StoreUnavailableError,
    get_restaurants,
    get_store_error,
    is_store_ready,
    try_load_restaurants,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _preload_store() -> None:
    if try_load_restaurants():
        logger.info("Preloaded %d restaurants", len(get_restaurants()))
        return
    logger.error(
        "Restaurant store unavailable at startup: %s. "
        "/health stays up; data routes return 503.",
        get_store_error(),
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load off the startup path so Railway can bind $PORT and pass /health
    # while Hugging Face ingest or parquet read is still running.
    threading.Thread(target=_preload_store, daemon=True, name="restaurant-preload").start()

    if settings.llm_api_key:
        logger.info("LLM configured (provider=%s, model=%s)", settings.llm_provider, settings.llm_model)
    else:
        logger.warning(
            "LLM_API_KEY not set in .env — recommendations will use fallback mode. "
            "Copy .env.example to .env and add your key, then restart the API."
        )
    yield


app = FastAPI(
    title="Restaurant Recommendation API",
    description="AI-powered restaurant recommendations using Zomato data and an LLM.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.exception_handler(StoreUnavailableError)
async def store_unavailable_handler(
    request: Request, exc: StoreUnavailableError
) -> JSONResponse:
    logger.warning("Store unavailable on %s: %s", request.url.path, exc)
    return JSONResponse(
        status_code=503,
        content={"detail": str(exc) or "Restaurant data is not available"},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/config")
def config_summary() -> dict[str, str | int | bool | list[str]]:
    """Expose non-sensitive config for verification during development."""
    return {
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "dataset_name": settings.dataset_name,
        "max_candidates": settings.max_candidates,
        "top_k": settings.top_k,
        "llm_configured": settings.llm_api_key is not None,
        "cache_path": str(settings.cache_path),
        "cors_origins": list(settings.cors_origins),
        "store_ready": is_store_ready(),
    }


@app.get("/restaurants/stats")
def restaurant_stats() -> dict[str, object]:
    """Summary of loaded restaurant data."""
    restaurants = get_restaurants()
    locations = Counter(restaurant.location for restaurant in restaurants)
    cuisines: set[str] = set()
    for restaurant in restaurants:
        cuisines.update(part.strip() for part in restaurant.cuisine.split(",") if part.strip())

    top_locations = [
        {"location": location, "count": count}
        for location, count in locations.most_common(10)
    ]

    return {
        "total_restaurants": len(restaurants),
        "unique_locations": len(locations),
        "unique_cuisines": len(cuisines),
        "top_locations": top_locations,
        "sample_restaurant": restaurants[0].model_dump(),
    }
