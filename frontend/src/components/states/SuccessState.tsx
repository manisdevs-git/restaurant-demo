import { titleCase } from "@/lib/api";
import type { RecommendationResponse, UserPreferences } from "@/lib/types";
import { Icon } from "../Icon";
import { RestaurantCard } from "../RestaurantCard";

type SuccessStateProps = {
  result: RecommendationResponse;
  preferences: UserPreferences;
  fallback?: boolean;
};

export function SuccessState({ result, preferences, fallback = false }: SuccessStateProps) {
  const { summary, recommendations, metadata } = result;
  const [first, second, ...rest] = recommendations;

  return (
    <div className="space-y-lg">
      {fallback ? (
        <div className="bg-error-container text-on-error-container p-sm rounded-lg flex items-start gap-3 border border-error/20">
          <Icon name="warning" className="text-error shrink-0" />
          <div>
            <h3 className="text-title-lg font-semibold mb-1">Fallback mode</h3>
            <p className="text-body-md text-on-error-container/80">
              {metadata.fallback_reason ||
                "Showing top-rated matches (AI explanations unavailable)."}
            </p>
          </div>
        </div>
      ) : null}

      <div className="hidden md:flex flex-wrap gap-sm">
        <MetricChip label={`Candidates considered: ${metadata.candidate_count}`} />
        <MetricChip label={`Results shown: ${recommendations.length}`} />
        <MetricChip
          label={`AI used: ${metadata.llm_used ? "Yes" : "No"}`}
          icon={metadata.llm_used ? "auto_awesome" : "cloud_off"}
          accent={metadata.llm_used}
        />
      </div>

      <section className="md:hidden bg-surface-container-low px-margin-mobile py-sm -mx-margin-mobile border-b border-surface-variant">
        <div className="flex justify-between items-start gap-sm">
          <div>
            <h2 className="text-headline-md text-on-surface mb-1">
              Found {recommendations.length} Perfect Matches
            </h2>
            <p className="text-body-md text-on-surface-variant">
              Based on your preferences for {titleCase(preferences.location)}
              {preferences.cuisine !== "Any" ? `, ${titleCase(preferences.cuisine)}` : ""},{" "}
              {preferences.budget} budget.
            </p>
          </div>
          <a
            href="#preferences-form"
            className="flex items-center gap-1 text-primary bg-primary-container/10 px-3 py-1.5 rounded-full text-label-md shrink-0"
          >
            <Icon name="tune" className="text-[18px]" />
            Edit
          </a>
        </div>
      </section>

      <div className="md:hidden flex gap-2 overflow-x-auto hide-scrollbar pb-1">
        <MetricChip label={`Candidates: ${metadata.candidate_count}`} />
        <MetricChip label={`${preferences.min_rating.toFixed(1)}+ rated`} icon="star" />
        <MetricChip
          label={metadata.llm_used ? "AI used: Yes" : "AI used: No"}
          icon={metadata.llm_used ? "auto_awesome" : "cloud_off"}
          accent={metadata.llm_used}
        />
      </div>

      {fallback ? (
        <div className="hidden md:block">
          <h2 className="text-headline-lg text-on-surface mb-2">
            Recommended in {titleCase(preferences.location)}
          </h2>
          <p className="text-body-lg text-on-surface-variant">
            Top-rated {preferences.cuisine === "Any" ? "matches" : `${preferences.cuisine} cuisine`}
          </p>
        </div>
      ) : null}

      {summary ? (
        <div className="hidden md:block bg-surface-container-lowest border border-card-border rounded-xl p-md ai-shadow">
          <p className="text-body-lg text-on-surface flex items-start gap-sm">
            <Icon name="format_quote" className="text-primary mt-1" />
            {summary}
          </p>
        </div>
      ) : null}

      <div className="md:hidden flex flex-col gap-lg">
        {recommendations.map((item) => (
          <RestaurantCard key={`${item.rank}-${item.restaurant_name}`} recommendation={item} variant="mobile" fallback={fallback} />
        ))}
      </div>

      <div className="hidden md:grid grid-cols-1 md:grid-cols-12 gap-lg">
        {first ? (
          <div className="md:col-span-12 lg:col-span-8">
            <RestaurantCard recommendation={first} variant="featured" fallback={fallback} />
          </div>
        ) : null}
        {second ? (
          <div className="md:col-span-12 lg:col-span-4">
            <RestaurantCard recommendation={second} variant="secondary" fallback={fallback} />
          </div>
        ) : null}
        {rest.map((item) => (
          <div key={`${item.rank}-${item.restaurant_name}`} className="md:col-span-4">
            <RestaurantCard recommendation={item} variant="compact" fallback={fallback} />
          </div>
        ))}
      </div>
    </div>
  );
}

function MetricChip({
  label,
  icon,
  accent = false,
}: {
  label: string;
  icon?: string;
  accent?: boolean;
}) {
  return (
    <div
      className={`rounded-full px-sm py-xs flex items-center gap-2 border shrink-0 ${
        accent
          ? "bg-secondary/10 border-secondary/20 text-secondary"
          : "bg-surface-container border-card-border text-on-surface-variant"
      }`}
    >
      {icon ? <Icon name={icon} className="text-[16px]" /> : null}
      <span className="text-label-sm">{label}</span>
    </div>
  );
}
