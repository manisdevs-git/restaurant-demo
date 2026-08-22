import { titleCase } from "@/lib/api";
import { alignSummaryCount, cleanDisplayText } from "@/lib/text";
import type { RecommendationResponse, UserPreferences } from "@/lib/types";
import { RestaurantCard } from "../RestaurantCard";

type SuccessStateProps = {
  result: RecommendationResponse;
  preferences: UserPreferences;
  fallback?: boolean;
};

function preferenceLine(preferences: UserPreferences, count: number): string {
  const place = titleCase(preferences.location);
  const budget = titleCase(preferences.budget);
  const cuisine = preferences.cuisine !== "Any" ? ` · ${titleCase(preferences.cuisine)}` : "";
  const noun = count === 1 ? "place" : "places";
  return `${count} ${noun} in ${place} · ${budget} budget${cuisine}`;
}

export function SuccessState({ result, preferences, fallback = false }: SuccessStateProps) {
  const { recommendations, metadata } = result;
  const summary = alignSummaryCount(cleanDisplayText(result.summary), recommendations.length);

  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="font-display text-3xl text-on-surface">Your picks</h2>
          <p className="text-label-md text-on-surface-variant mt-1">
            {preferenceLine(preferences, recommendations.length)}
          </p>
        </div>
        {metadata.llm_used ? (
          <span className="rounded-full bg-secondary/10 text-secondary text-label-sm px-3 py-1">
            Personalized for you
          </span>
        ) : null}
      </div>

      {fallback ? (
        <p className="rounded-xl border border-card-border bg-white px-4 py-3 text-sm text-on-surface-variant">
          We couldn&apos;t personalize these right now, so here are the top-rated matches for your filters.
        </p>
      ) : null}

      {summary && !fallback ? (
        <p className="rounded-2xl bg-white border border-card-border px-5 py-4 text-body-md text-on-surface leading-7 shadow-floating">
          {summary}
        </p>
      ) : null}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {recommendations.map((item) => (
          <RestaurantCard
            key={`${item.rank}-${item.restaurant_name}`}
            recommendation={item}
            fallback={fallback}
          />
        ))}
      </div>
    </section>
  );
}
