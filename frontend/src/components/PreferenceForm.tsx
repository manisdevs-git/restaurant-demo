import { titleCase } from "@/lib/api";
import type { BudgetTier, UserPreferences } from "@/lib/types";
import { Icon } from "./Icon";

const BUDGETS: BudgetTier[] = ["low", "medium", "high"];

type PreferenceFormProps = {
  preferences: UserPreferences;
  locations: string[];
  cuisines: string[];
  locationError?: string;
  disabled?: boolean;
  loading?: boolean;
  onChange: (next: UserPreferences) => void;
  onSubmit: () => void;
};

export function PreferenceForm({
  preferences,
  locations,
  cuisines,
  locationError,
  disabled = false,
  loading = false,
  onChange,
  onSubmit,
}: PreferenceFormProps) {
  return (
    <form
      id="preferences-form"
      className="bg-white rounded-2xl border border-card-border shadow-floating p-4 md:p-5"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
    >
      <div className="flex items-start justify-between gap-4 mb-4">
        <div>
          <h2 className="font-display text-[22px] text-on-surface">What are you craving?</h2>
          <p className="text-label-md text-on-surface-variant mt-1">
            City, budget, and cuisine — then we&apos;ll pick places that fit.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-12 gap-3 items-end">
        <div id="field-location" className="xl:col-span-2">
          <label htmlFor="location" className="block text-label-sm uppercase tracking-wide text-on-surface-variant mb-1.5">
            City
          </label>
          <select
            id="location"
            required
            disabled={disabled}
            value={preferences.location}
            onChange={(event) => onChange({ ...preferences, location: event.target.value, cuisine: "Any" })}
            className="field"
          >
            {locations.length === 0 ? (
              <option value="">No cities loaded</option>
            ) : (
              locations.map((location) => (
                <option key={location} value={location}>
                  {titleCase(location)}
                </option>
              ))
            )}
          </select>
          {locationError ? <p className="text-label-md text-error mt-1">{locationError}</p> : null}
        </div>

        <div id="field-cuisine" className="xl:col-span-2">
          <label htmlFor="cuisine" className="block text-label-sm uppercase tracking-wide text-on-surface-variant mb-1.5">
            Cuisine
          </label>
          <select
            id="cuisine"
            disabled={disabled}
            value={preferences.cuisine}
            onChange={(event) => onChange({ ...preferences, cuisine: event.target.value })}
            className="field"
          >
            <option value="Any">Any cuisine</option>
            {cuisines.map((cuisine) => (
              <option key={cuisine} value={cuisine}>
                {titleCase(cuisine)}
              </option>
            ))}
          </select>
        </div>

        <div id="field-budget" className="xl:col-span-2">
          <p className="block text-label-sm uppercase tracking-wide text-on-surface-variant mb-1.5">Budget</p>
          <div className="flex bg-input border border-card-border rounded-xl p-1">
            {BUDGETS.map((budget) => {
              const selected = preferences.budget === budget;
              return (
                <button
                  key={budget}
                  type="button"
                  disabled={disabled}
                  onClick={() => onChange({ ...preferences, budget })}
                  className={`flex-1 py-2 rounded-lg text-label-md capitalize ${
                    selected
                      ? "bg-white text-on-surface shadow-sm font-semibold"
                      : "text-on-surface-variant hover:text-on-surface"
                  }`}
                >
                  {budget}
                </button>
              );
            })}
          </div>
        </div>

        <div id="field-rating" className="xl:col-span-2">
          <div className="flex justify-between items-center mb-1.5">
            <label htmlFor="min_rating" className="text-label-sm uppercase tracking-wide text-on-surface-variant">
              Rating
            </label>
            <span className="text-label-md text-primary font-semibold">{preferences.min_rating.toFixed(1)}+</span>
          </div>
          <input
            id="min_rating"
            type="range"
            min={0}
            max={5}
            step={0.5}
            disabled={disabled}
            value={preferences.min_rating}
            onChange={(event) =>
              onChange({ ...preferences, min_rating: Number.parseFloat(event.target.value) })
            }
            className="w-full h-10"
          />
        </div>

        <div id="field-preferences" className="xl:col-span-2">
          <label htmlFor="additional_preferences" className="block text-label-sm uppercase tracking-wide text-on-surface-variant mb-1.5">
            Notes
          </label>
          <input
            id="additional_preferences"
            type="text"
            maxLength={2000}
            disabled={disabled}
            value={preferences.additional_preferences}
            onChange={(event) =>
              onChange({ ...preferences, additional_preferences: event.target.value })
            }
            placeholder="Outdoor seating, quiet…"
            className="field"
          />
        </div>

        <div className="xl:col-span-2">
          <button
            type="submit"
            disabled={disabled}
            className="w-full h-[42px] bg-primary-container text-white rounded-xl text-label-md font-semibold shadow-floating hover:bg-primary disabled:opacity-80 flex justify-center items-center gap-2"
          >
            <Icon
              name={loading ? "progress_activity" : "auto_awesome"}
              className={loading ? "animate-spin-slow text-[16px]" : "text-[16px]"}
            />
            {loading ? "Searching…" : "Find restaurants"}
          </button>
        </div>
      </div>
    </form>
  );
}
