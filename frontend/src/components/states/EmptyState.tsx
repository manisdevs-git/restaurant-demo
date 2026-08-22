import { titleCase } from "@/lib/api";
import type { UserPreferences } from "@/lib/types";
import { Icon } from "../Icon";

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
  const extra = suggestions.filter(
    (item) => !item.toLowerCase().startsWith("available cuisines in"),
  );

  return (
    <div className="max-w-2xl w-full mx-auto flex flex-col items-center text-center space-y-lg py-lg">
      <div className="relative w-48 h-48 mb-xs flex items-center justify-center rounded-full bg-surface-container-high">
        <Icon name="search_off" className="text-outline opacity-50 text-[80px]" />
        <div className="absolute -top-4 -right-4 bg-secondary-container/20 p-2 rounded-full border border-secondary/10">
          <Icon name="temp_preferences_custom" className="text-secondary text-[24px]" />
        </div>
      </div>
      <div className="space-y-sm">
        <h2 className="text-headline-lg text-on-surface">No restaurants matched your criteria.</h2>
        <p className="text-body-lg text-on-surface-variant max-w-lg mx-auto">
          Our AI couldn&apos;t find an exact match for your highly specific tastes in this area.
          Let&apos;s broaden the search a bit.
        </p>
      </div>
      <div className="w-full grid grid-cols-1 md:grid-cols-2 gap-sm mt-lg text-left">
        <button
          type="button"
          onClick={onLowerRating}
          className="flex flex-col items-start p-md bg-surface border border-outline-variant rounded-xl shadow-sm hover:shadow-floating hover:border-primary-container text-left"
        >
          <div className="flex items-center gap-xs text-primary mb-xs">
            <Icon name="star_half" />
            <span className="text-label-md font-bold">Suggestion</span>
          </div>
          <h3 className="text-title-lg text-on-surface">Try lowering minimum rating</h3>
          <p className="text-body-md text-on-surface-variant mt-xs">
            You currently require a {preferences.min_rating.toFixed(1)}+ rating.
          </p>
        </button>
        <button
          type="button"
          onClick={() => document.getElementById("field-cuisine")?.scrollIntoView({ behavior: "smooth" })}
          className="flex flex-col items-start p-md bg-surface border border-outline-variant rounded-xl shadow-sm hover:shadow-floating hover:border-primary-container text-left"
        >
          <div className="flex items-center gap-xs text-secondary mb-xs">
            <Icon name="restaurant_menu" />
            <span className="text-label-md font-bold">Suggestion</span>
          </div>
          <h3 className="text-title-lg text-on-surface">Try a different cuisine</h3>
          <p className="text-body-md text-on-surface-variant mt-xs">
            {extra.find((item) => item.toLowerCase().includes("cuisine")) ||
              "Expand your palate beyond exactly matching your current selections."}
          </p>
        </button>
        {cuisineList ? (
          <div className="md:col-span-2 p-md bg-surface-container-low rounded-xl border border-outline-variant flex flex-col md:flex-row items-center justify-between gap-md">
            <div className="flex-1">
              <h3 className="text-title-lg text-on-surface mb-xs">
                Available cuisines in {titleCase(cuisineList.location || preferences.location)}:
              </h3>
              <div className="flex flex-wrap gap-xs">
                {cuisineList.cuisines.map((cuisine) => (
                  <button
                    key={cuisine}
                    type="button"
                    onClick={() => onApplyCuisine(cuisine)}
                    className="px-sm py-xs bg-surface border border-outline-variant rounded-full text-label-md text-on-surface-variant hover:border-primary"
                  >
                    {titleCase(cuisine)}
                  </button>
                ))}
              </div>
            </div>
            <button
              type="button"
              onClick={() => onApplyCuisine(cuisineList.cuisines[0])}
              className="shrink-0 px-md py-sm bg-surface text-primary border border-primary text-label-md rounded-full hover:bg-primary-container hover:text-on-primary"
            >
              Apply These
            </button>
          </div>
        ) : null}
      </div>
      <button
        type="button"
        onClick={onReset}
        className="text-primary text-label-md hover:underline flex items-center gap-xs"
      >
        <Icon name="refresh" className="text-sm" />
        Reset all filters
      </button>
    </div>
  );
}
