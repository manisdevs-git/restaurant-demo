export type BudgetTier = "low" | "medium" | "high";

export type UiState = "idle" | "loading" | "success" | "fallback" | "empty" | "error";

export interface UserPreferences {
  location: string;
  budget: BudgetTier;
  cuisine: string;
  min_rating: number;
  additional_preferences: string;
}

export interface Recommendation {
  rank: number;
  restaurant_name: string;
  cuisine: string;
  rating: number | null;
  estimated_cost: string | null;
  explanation: string;
}

export interface RecommendationMetadata {
  candidate_count: number;
  filters_applied: string[];
  llm_used: boolean;
  fallback_reason: string | null;
  suggestions: string[];
}

export interface RecommendationResponse {
  summary: string;
  recommendations: Recommendation[];
  metadata: RecommendationMetadata;
}

export class ApiError extends Error {
  status?: number;

  constructor(message: string, status?: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}
