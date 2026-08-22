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
    <section
      id="preferences-form"
      className="w-full bg-surface-container-lowest rounded-[16px] border border-surface-variant p-md shadow-floating h-fit"
    >
      <h2 className="text-headline-md text-on-surface mb-lg">Your preferences</h2>
      <form
        className="space-y-sm"
        onSubmit={(event) => {
          event.preventDefault();
          onSubmit();
        }}
      >
        <div id="field-location">
          <label htmlFor="location" className="block text-label-md text-on-surface mb-1">
            Location <span className="text-error">*</span>
          </label>
          <select
            id="location"
            required
            disabled={disabled}
            value={preferences.location}
            onChange={(event) => onChange({ ...preferences, location: event.target.value, cuisine: "Any" })}
            className="w-full bg-input border-transparent focus:border-primary-container focus:bg-white focus:ring-0 rounded-xl text-on-surface text-body-md py-2 px-3"
          >
            {locations.length === 0 ? (
              <option value="">No locations loaded</option>
            ) : (
              locations.map((location) => (
                <option key={location} value={location}>
                  {titleCase(location)}
                </option>
              ))
            )}
          </select>
          <p className="text-label-sm text-on-surface-variant mt-1 opacity-70">
            Cities from our restaurant dataset — not a live maps search
          </p>
          {locationError ? <p className="text-label-md text-error mt-1">{locationError}</p> : null}
        </div>

        <div id="field-budget">
          <p className="block text-label-md text-on-surface mb-1">
            Budget <span className="text-error">*</span>
          </p>
          <div className="flex bg-input rounded-xl p-1">
            {BUDGETS.map((budget) => {
              const selected = preferences.budget === budget;
              return (
                <button
                  key={budget}
                  type="button"
                  disabled={disabled}
                  onClick={() => onChange({ ...preferences, budget })}
                  className={`flex-1 py-1 px-2 rounded-lg text-label-md capitalize ${
                    selected
                      ? "bg-white text-on-surface shadow-sm font-semibold"
                      : "text-on-surface-variant hover:bg-surface-variant"
                  }`}
                >
                  {budget}
                </button>
              );
            })}
          </div>
        </div>

        <div id="field-cuisine">
          <label htmlFor="cuisine" className="block text-label-md text-on-surface mb-1">
            Cuisine
          </label>
          <select
            id="cuisine"
            disabled={disabled}
            value={preferences.cuisine}
            onChange={(event) => onChange({ ...preferences, cuisine: event.target.value })}
            className="w-full bg-input border-transparent focus:border-primary-container focus:bg-white focus:ring-0 rounded-xl text-on-surface text-body-md py-2 px-3"
          >
            <option value="Any">Any</option>
            {cuisines.map((cuisine) => (
              <option key={cuisine} value={cuisine}>
                {titleCase(cuisine)}
              </option>
            ))}
          </select>
        </div>

        <div id="field-rating">
          <div className="flex justify-between items-center mb-1">
            <label htmlFor="min_rating" className="text-label-md text-on-surface">
              Minimum Rating
            </label>
            <span className="text-label-md text-primary font-semibold">
              {preferences.min_rating.toFixed(1)}+
            </span>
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
            className="w-full h-2 bg-input rounded-lg appearance-none cursor-pointer"
          />
        </div>

        <div id="field-preferences">
          <label htmlFor="additional_preferences" className="block text-label-md text-on-surface mb-1">
            Additional Preferences
          </label>
          <textarea
            id="additional_preferences"
            rows={3}
            maxLength={2000}
            disabled={disabled}
            value={preferences.additional_preferences}
            onChange={(event) =>
              onChange({ ...preferences, additional_preferences: event.target.value })
            }
            placeholder="e.g. family-friendly, quiet place, outdoor seating"
            className="w-full bg-input border-transparent focus:border-primary-container focus:bg-white focus:ring-0 rounded-xl text-on-surface text-body-md py-2 px-3 resize-none"
          />
        </div>

        <div className="pt-4">
          <button
            type="submit"
            disabled={disabled}
            className="w-full bg-primary-container text-on-primary rounded-full py-3 px-6 text-label-md font-bold shadow-floating hover:opacity-90 disabled:opacity-80 flex justify-center items-center gap-2"
          >
            <Icon name={loading ? "progress_activity" : "auto_awesome"} className={loading ? "animate-spin-slow text-[18px]" : "text-[18px]"} />
            {loading ? "Finding the best restaurants for you..." : "Get Recommendations"}
          </button>
        </div>
      </form>
    </section>
  );
}
