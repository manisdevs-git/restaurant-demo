"use client";

import { useCallback, useEffect, useState } from "react";

import { Header } from "@/components/Header";
import { PreferenceForm } from "@/components/PreferenceForm";
import { EmptyState } from "@/components/states/EmptyState";
import { ErrorState } from "@/components/states/ErrorState";
import { IdleState } from "@/components/states/IdleState";
import { LoadingState } from "@/components/states/LoadingState";
import { SuccessState } from "@/components/states/SuccessState";
import {
  checkHealth,
  fetchCuisines,
  fetchLocations,
  fetchRecommendations,
  prioritizeLocations,
} from "@/lib/api";
import { ApiError, type RecommendationResponse, type UiState, type UserPreferences } from "@/lib/types";

const DEFAULT_PREFERENCES: UserPreferences = {
  location: "",
  budget: "medium",
  cuisine: "Any",
  min_rating: 4,
  additional_preferences: "",
};

export default function Home() {
  const [preferences, setPreferences] = useState<UserPreferences>(DEFAULT_PREFERENCES);
  const [locations, setLocations] = useState<string[]>([]);
  const [cuisines, setCuisines] = useState<string[]>([]);
  const [uiState, setUiState] = useState<UiState>("idle");
  const [result, setResult] = useState<RecommendationResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState<string>("");
  const [locationError, setLocationError] = useState<string>("");
  const [bootstrapping, setBootstrapping] = useState(true);

  const loadCatalog = useCallback(async () => {
    const healthy = await checkHealth();
    if (!healthy) {
      setUiState("error");
      setErrorMessage("We couldn't reach the restaurant service. Check your connection and try again.");
      setBootstrapping(false);
      return false;
    }

    try {
      const rawLocations = prioritizeLocations(await fetchLocations());
      setLocations(rawLocations);
      const nextLocation =
        rawLocations.includes("bangalore") ? "bangalore" : (rawLocations[0] ?? "");
      setPreferences((current) => ({
        ...current,
        location: current.location && rawLocations.includes(current.location)
          ? current.location
          : nextLocation,
      }));
      if (nextLocation) {
        setCuisines(await fetchCuisines(nextLocation));
      }
      setUiState((current) => (current === "error" ? "idle" : current));
      return true;
    } catch (error) {
      setUiState("error");
      setErrorMessage(error instanceof ApiError ? error.message : "Could not load cities and cuisines.");
      return false;
    } finally {
      setBootstrapping(false);
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      await loadCatalog();
      if (cancelled) {
        return;
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [loadCatalog]);

  useEffect(() => {
    if (!preferences.location) {
      return;
    }
    let cancelled = false;
    fetchCuisines(preferences.location)
      .then((items) => {
        if (!cancelled) {
          setCuisines(items);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setCuisines([]);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [preferences.location]);

  const submitRecommendations = useCallback(
    async (nextPreferences = preferences) => {
      if (!nextPreferences.location.trim()) {
        setLocationError("Choose a city");
        document.getElementById("field-location")?.scrollIntoView({ behavior: "smooth" });
        return;
      }

      setLocationError("");
      setResult(null);
      setErrorMessage("");
      setUiState("loading");

      try {
        const payload = await fetchRecommendations(nextPreferences);
        setResult(payload);
        if (payload.recommendations.length === 0) {
          setUiState("empty");
          return;
        }
        setUiState(payload.metadata.llm_used ? "success" : "fallback");
      } catch (error) {
        setUiState("error");
        setErrorMessage(
          error instanceof ApiError
            ? error.message
            : "Something went wrong while building your list. Please try again.",
        );
      }
    },
    [preferences],
  );

  const resetFilters = useCallback(() => {
    const location = locations.includes("bangalore") ? "bangalore" : (locations[0] ?? "");
    setPreferences({ ...DEFAULT_PREFERENCES, location });
    setResult(null);
    setUiState("idle");
    setLocationError("");
  }, [locations]);

  const offline = uiState === "error" && !result && locations.length === 0;

  let canvas = <IdleState />;
  if (uiState === "loading") {
    canvas = <LoadingState />;
  } else if (uiState === "error") {
    canvas = (
      <ErrorState
        variant={locations.length === 0 ? "offline" : "request"}
        message={errorMessage}
        onRetry={() => {
          if (locations.length === 0) {
            void loadCatalog();
          } else {
            void submitRecommendations();
          }
        }}
      />
    );
  } else if (uiState === "empty" && result) {
    canvas = (
      <EmptyState
        preferences={preferences}
        suggestions={result.metadata.suggestions}
        onApplyCuisine={(cuisine) => {
          const next = { ...preferences, cuisine };
          setPreferences(next);
          void submitRecommendations(next);
        }}
        onLowerRating={() => {
          const next = {
            ...preferences,
            min_rating: Math.max(0, Number((preferences.min_rating - 0.5).toFixed(1))),
          };
          setPreferences(next);
          void submitRecommendations(next);
        }}
        onReset={resetFilters}
      />
    );
  } else if ((uiState === "success" || uiState === "fallback") && result) {
    canvas = (
      <SuccessState
        result={result}
        preferences={preferences}
        fallback={uiState === "fallback"}
      />
    );
  }

  return (
    <div className="min-h-full flex flex-col">
      <Header />
      <main className="flex-1">
        <div className="max-w-6xl mx-auto px-4 md:px-6 py-6 md:py-8 space-y-6">
          {offline ? null : (
            <PreferenceForm
              preferences={preferences}
              locations={locations}
              cuisines={cuisines}
              locationError={locationError}
              disabled={uiState === "loading" || bootstrapping}
              loading={uiState === "loading"}
              onChange={setPreferences}
              onSubmit={() => void submitRecommendations()}
            />
          )}
          {canvas}
        </div>
      </main>
    </div>
  );
}
