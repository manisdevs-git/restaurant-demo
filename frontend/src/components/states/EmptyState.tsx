import { titleCase } from "@/lib/api";
import type { UserPreferences } from "@/lib/types";

type EmptyStateProps = {
  preferences: UserPreferences;
  suggestions: string[];
  onApplyCuisine: (cuisine: string) => void;
  onLowerRating: () => void;
  onReset: () => void;
};

function parseCuisineList(suggestions: string[]): { location: string; cuisines: string[] } | null {
  const match = suggestions.find((item) => item.toLowerCase().startsWith("available cuisines in"));
  if (!match) {
    return null;
  }
  const [head, tail] = match.split(":");
  const location = head.replace(/available cuisines in/i, "").trim();
  const cuisines = (tail ?? "")
    .split(",")
    .map((part) => part.trim())
    .filter(Boolean)
    .slice(0, 6);
  return cuisines.length ? { location, cuisines } : null;
}

export function EmptyState({
  preferences,
  suggestions,
  onApplyCuisine,
  onLowerRating,
  onReset,
}: EmptyStateProps) {
  const cuisineList = parseCuisineList(suggestions);

  return (
    <section className="bg-white rounded-3xl border border-card-border shadow-floating p-6 md:p-8 max-w-3xl">
      <h2 className="font-display text-3xl text-on-surface">No matches this time</h2>
      <p className="mt-3 text-body-md text-on-surface-variant leading-7">
        Nothing in {titleCase(preferences.location)} fit a {preferences.budget} budget
        {preferences.cuisine !== "Any" ? ` and ${titleCase(preferences.cuisine)}` : ""} at{" "}
        {preferences.min_rating.toFixed(1)}+ stars. Widen the search and try again.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-6">
        <button
          type="button"
          onClick={onLowerRating}
          className="text-left rounded-2xl border border-card-border bg-input p-4 hover:border-primary-container"
        >
          <p className="text-label-md font-semibold text-on-surface">Lower the rating</p>
          <p className="text-label-md text-on-surface-variant mt-1">
            You currently ask for {preferences.min_rating.toFixed(1)}+ stars.
          </p>
        </button>
        <button
          type="button"
          onClick={() => document.getElementById("field-cuisine")?.scrollIntoView({ behavior: "smooth" })}
          className="text-left rounded-2xl border border-card-border bg-input p-4 hover:border-primary-container"
        >
          <p className="text-label-md font-semibold text-on-surface">Try another cuisine</p>
          <p className="text-label-md text-on-surface-variant mt-1">A nearby style often turns up more options.</p>
        </button>
      </div>

      {cuisineList ? (
        <div className="mt-6">
          <p className="text-label-md font-semibold text-on-surface mb-3">
            Popular in {titleCase(cuisineList.location || preferences.location)}
          </p>
          <div className="flex flex-wrap gap-2">
            {cuisineList.cuisines.map((cuisine) => (
              <button
                key={cuisine}
                type="button"
                onClick={() => onApplyCuisine(cuisine)}
                className="px-3 py-1.5 bg-white border border-card-border rounded-full text-label-md text-on-surface hover:border-primary"
              >
                {titleCase(cuisine)}
              </button>
            ))}
          </div>
        </div>
      ) : null}

      <button type="button" onClick={onReset} className="mt-6 text-primary text-label-md font-semibold hover:underline">
        Start over
      </button>
    </section>
  );
}
