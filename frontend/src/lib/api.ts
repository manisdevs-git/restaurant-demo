import { ApiError, type RecommendationResponse, type UserPreferences } from "./types";

export const DEFAULT_API_BASE_URL = "http://localhost:8000";
const API_TIMEOUT_MS = 60_000;

export function getApiBaseUrl(): string {
  const raw =
    process.env.NEXT_PUBLIC_API_BASE_URL ||
    process.env.API_BASE_URL ||
    DEFAULT_API_BASE_URL;
  return raw.replace(/\/$/, "");
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${getApiBaseUrl()}${path}`;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), API_TIMEOUT_MS);

  try {
    const response = await fetch(url, {
      ...init,
      signal: controller.signal,
      headers: {
        Accept: "application/json",
        ...(init?.body ? { "Content-Type": "application/json" } : {}),
        ...init?.headers,
      },
    });

    if (!response.ok) {
      let detail = `${response.status} ${response.statusText}`;
      try {
        const payload = (await response.json()) as { detail?: unknown };
        if (typeof payload.detail === "string") {
          detail = payload.detail;
        } else if (payload.detail) {
          detail = JSON.stringify(payload.detail);
        }
      } catch {
        // keep status text
      }
      throw new ApiError(`API error ${response.status}: ${detail}`, response.status);
    }

    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiError(`Request timed out contacting ${getApiBaseUrl()}`);
    }
    throw new ApiError(
      `Could not reach the API at ${getApiBaseUrl()}. Start the backend with: uvicorn src.main:app --reload`,
    );
  } finally {
    clearTimeout(timeout);
  }
}

export async function checkHealth(): Promise<boolean> {
  try {
    const payload = await request<{ status?: string }>("/health");
    return payload.status === "ok";
  } catch {
    return false;
  }
}

export async function fetchLocations(): Promise<string[]> {
  const payload = await request<{ locations?: string[] }>("/metadata/locations");
  return payload.locations ?? [];
}

export async function fetchCuisines(location?: string): Promise<string[]> {
  const query = location ? `?location=${encodeURIComponent(location)}` : "";
  const payload = await request<{ cuisines?: string[] }>(`/metadata/cuisines${query}`);
  return payload.cuisines ?? [];
}

export async function fetchRecommendations(
  preferences: UserPreferences,
): Promise<RecommendationResponse> {
  const body: Record<string, string | number> = {
    location: preferences.location,
    budget: preferences.budget,
  };

  if (preferences.cuisine && preferences.cuisine !== "Any") {
    body.cuisine = preferences.cuisine;
  }
  if (preferences.min_rating > 0) {
    body.min_rating = preferences.min_rating;
  }
  if (preferences.additional_preferences.trim()) {
    body.additional_preferences = preferences.additional_preferences.trim();
  }

  return request<RecommendationResponse>("/recommendations", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export function prioritizeLocations(locations: string[]): string[] {
  const blocked = new Set(["delivery only", "india", "karnataka"]);
  const preferred = ["bangalore"];
  const unique = [...new Set(locations)].sort();
  const ordered = preferred.filter((location) => unique.includes(location));

  for (const location of unique) {
    if (!ordered.includes(location) && !blocked.has(location) && location.length > 2) {
      ordered.push(location);
    }
  }

  return ordered;
}

export function titleCase(value: string): string {
  return value
    .split(/(\s+|[-/])/g)
    .map((part) => {
      if (!part || /^(\s+|[-/])$/.test(part)) {
        return part;
      }
      return part.charAt(0).toUpperCase() + part.slice(1);
    })
    .join("");
}
