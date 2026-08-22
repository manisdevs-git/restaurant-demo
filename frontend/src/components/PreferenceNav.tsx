import { titleCase } from "@/lib/api";
import type { UserPreferences } from "@/lib/types";
import { Icon } from "./Icon";

type PreferenceNavProps = {
  preferences: UserPreferences;
  loading?: boolean;
  onSubmit: () => void;
};

const ITEMS = [
  { id: "preferences-form", icon: "tune", label: "Your preferences", valueKey: null },
  { id: "field-location", icon: "location_on", label: "Location", valueKey: "location" as const },
  { id: "field-budget", icon: "payments", label: "Budget", valueKey: "budget" as const },
  { id: "field-cuisine", icon: "restaurant", label: "Cuisine", valueKey: "cuisine" as const },
  { id: "field-rating", icon: "star", label: "Rating", valueKey: "min_rating" as const },
];

function displayValue(
  preferences: UserPreferences,
  key: "location" | "budget" | "cuisine" | "min_rating" | null,
): string {
  if (key === null) {
    return "";
  }
  if (key === "min_rating") {
    return `${preferences.min_rating.toFixed(1)}+`;
  }
  if (key === "location") {
    return titleCase(preferences.location);
  }
  if (key === "budget") {
    return titleCase(preferences.budget);
  }
  return preferences.cuisine;
}

export function PreferenceNav({ preferences, loading = false, onSubmit }: PreferenceNavProps) {
  return (
    <aside className="bg-surface-container-low border-r border-outline-variant hidden md:flex flex-col py-md gap-xs h-full w-72 shrink-0 overflow-y-auto">
      <div className="px-md pb-xs">
        <h2 className="text-title-lg font-bold text-primary">Preferences</h2>
        <p className="text-label-md text-on-surface-variant mt-1">Customize your AI search</p>
      </div>
      <nav className="flex-1 px-sm space-y-1 mt-4">
        {ITEMS.map((item, index) => {
          const value = displayValue(preferences, item.valueKey);
          const active = index === 0;
          return (
            <a
              key={item.id}
              href={`#${item.id}`}
              className={`rounded-full mx-2 text-label-md flex items-center px-4 py-3 ${
                active
                  ? "bg-secondary-container text-on-secondary-container font-bold"
                  : "text-on-surface-variant hover:bg-surface-variant"
              }`}
            >
              <Icon name={item.icon} filled={active} className="mr-3 text-[20px]" />
              <span className="flex-1">{item.label}</span>
              {value ? <span className="ml-2 text-xs opacity-70 max-w-24 truncate">{value}</span> : null}
            </a>
          );
        })}
      </nav>
      <div className="px-md mt-auto pt-lg pb-md">
        <button
          type="button"
          disabled={loading}
          onClick={onSubmit}
          className="w-full bg-primary-container text-on-primary rounded-full py-3 px-sm flex items-center justify-center gap-2 text-label-md font-bold shadow-floating disabled:opacity-80"
        >
          <Icon
            name={loading ? "progress_activity" : "auto_awesome"}
            className={loading ? "animate-spin-slow text-[18px]" : "text-[18px]"}
          />
          {loading ? "Finding the best restaurants for you..." : "Find Restaurants"}
        </button>
      </div>
    </aside>
  );
}
