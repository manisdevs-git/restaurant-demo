"""Hugging Face dataset loader with local parquet cache."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from datasets import load_dataset

from src.config import settings
from src.data.preprocessor import (
    dataframe_to_restaurants,
    preprocess_dataframe,
    restaurants_to_dataframe,
)
from src.models.restaurant import Restaurant

logger = logging.getLogger(__name__)


def _download_raw_dataframe() -> pd.DataFrame:
    last_error: Exception | None = None

    for attempt in range(1, 3):
        try:
            logger.info(
                "Downloading dataset from Hugging Face: %s (attempt %d)",
                settings.dataset_name,
                attempt,
            )
            dataset = load_dataset(settings.dataset_name, split="train")
            return dataset.to_pandas()
        except Exception as exc:
            last_error = exc
            logger.warning("Dataset download attempt %d failed: %s", attempt, exc)

    raise RuntimeError(f"Failed to download dataset after retries: {last_error}") from last_error


def _load_from_cache(cache_path: Path) -> list[Restaurant] | None:
    if not cache_path.exists():
        return None

    try:
        dataframe = pd.read_parquet(cache_path)
        restaurants = dataframe_to_restaurants(dataframe)
        logger.info("Loaded %d restaurants from cache at %s", len(restaurants), cache_path)
        return restaurants
    except Exception as exc:
        logger.warning("Failed to read cache at %s: %s", cache_path, exc)
        return None


def _save_to_cache(restaurants: list[Restaurant], cache_path: Path) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    dataframe = restaurants_to_dataframe(restaurants)
    dataframe.to_parquet(cache_path, index=False)
    logger.info("Saved %d restaurants to cache at %s", len(restaurants), cache_path)


def load_restaurants(*, force_refresh: bool = False) -> list[Restaurant]:
    """Load restaurants from cache, or download and preprocess if needed."""
    cache_path = settings.cache_path

    if not force_refresh:
        cached = _load_from_cache(cache_path)
        if cached is not None:
            return cached

    try:
        raw_dataframe = _download_raw_dataframe()
    except RuntimeError as exc:
        cached = _load_from_cache(cache_path)
        if cached is not None:
            logger.warning("Using existing cache after download failure: %s", exc)
            return cached
        raise

    restaurants = preprocess_dataframe(raw_dataframe)
    _save_to_cache(restaurants, cache_path)
    return restaurants
