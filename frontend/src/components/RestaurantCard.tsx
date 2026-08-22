import type { Recommendation } from "@/lib/types";
import { Icon } from "./Icon";

const PLACEHOLDER_IMAGES = [
  "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1559339352-11d035aa65de?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1550966871-3ed3cdb5ed0c?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1424847651672-bf20a4b0982b?auto=format&fit=crop&w=1200&q=80",
];

type CardVariant = "featured" | "secondary" | "compact" | "mobile";

type RestaurantCardProps = {
  recommendation: Recommendation;
  variant?: CardVariant;
  fallback?: boolean;
};

function cuisineTags(cuisine: string): string[] {
  return cuisine
    .split(",")
    .map((part) => part.trim())
    .filter(Boolean)
    .slice(0, 3);
}

function ratingLabel(rating: number | null): string {
  return rating == null ? "—" : rating.toFixed(1);
}

export function RestaurantCard({
  recommendation,
  variant = "featured",
  fallback = false,
}: RestaurantCardProps) {
  const image = PLACEHOLDER_IMAGES[(recommendation.rank - 1) % PLACEHOLDER_IMAGES.length];
  const tags = cuisineTags(recommendation.cuisine);
  const whyIcon = fallback ? "info" : "auto_awesome";
  const whyClass = fallback
    ? "bg-surface-container-low border-outline-variant/40 text-on-surface"
    : "bg-secondary/5 border-secondary/10 text-secondary";

  if (variant === "compact") {
    return (
      <article className="glass-card rounded-[16px] p-md hover-lift flex flex-col">
        <div className="flex justify-between items-start mb-sm">
          <div className="bg-surface-variant text-on-surface text-label-sm px-2 py-1 rounded">
            #{recommendation.rank}
          </div>
          <span className="text-label-sm font-bold flex items-center gap-1">
            <Icon name="star" filled className="text-primary text-[14px]" />
            {ratingLabel(recommendation.rating)}
          </span>
        </div>
        <h3 className="text-title-lg font-bold text-on-surface mb-xs">{recommendation.restaurant_name}</h3>
        <p className="text-body-md text-on-surface-variant text-sm mb-sm flex-1">
          {recommendation.explanation}
        </p>
        <div className="flex flex-wrap gap-2">
          {tags.map((tag) => (
            <span key={tag} className="bg-surface-variant text-on-surface-variant text-label-sm px-2 py-1 rounded-full">
              {tag}
            </span>
          ))}
          {recommendation.estimated_cost ? (
            <span className="bg-surface-variant text-on-surface-variant text-label-sm px-2 py-1 rounded-full">
              {recommendation.estimated_cost}
            </span>
          ) : null}
        </div>
      </article>
    );
  }

  if (variant === "mobile") {
    return (
      <article className="bg-surface rounded-[16px] border border-card-border shadow-floating overflow-hidden relative">
        <div className="absolute top-3 left-3 z-10 bg-primary text-on-primary w-10 h-10 flex items-center justify-center rounded-full shadow-md font-bold">
          #{recommendation.rank}
        </div>
        <div className="w-full aspect-[2/1] relative">
          {/* Decorative stock photo — dataset has no restaurant images */}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={image} alt="" className="w-full h-full object-cover" />
        </div>
        <div className="p-md">
          <div className="flex justify-between items-start mb-2">
            <h3 className="text-title-lg font-bold text-on-surface">{recommendation.restaurant_name}</h3>
            <div className="flex items-center text-on-surface text-label-md font-bold">
              <Icon name="star" filled className="text-primary text-[18px] mr-1" />
              {ratingLabel(recommendation.rating)}
            </div>
          </div>
          <p className="text-body-md text-on-surface-variant mb-3">
            {[recommendation.cuisine, recommendation.estimated_cost].filter(Boolean).join(" • ")}
          </p>
          <div className={`${whyClass} rounded-lg p-3 border`}>
            <p className="text-label-md text-on-surface">
              <strong>Why this pick: </strong>
              {recommendation.explanation}
            </p>
          </div>
        </div>
      </article>
    );
  }

  const featured = variant === "featured";

  return (
    <article
      className={`glass-card rounded-[16px] overflow-hidden hover-lift flex ${
        featured ? "flex-col md:flex-row" : "flex-col"
      }`}
    >
      <div className={featured ? "w-full md:w-2/5 h-48 md:h-auto relative min-h-[180px]" : "w-full h-40 relative"}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={image} alt="" className="w-full h-full object-cover" />
        <div
          className={`absolute top-sm left-sm font-semibold text-label-sm px-2 py-1 rounded ${
            featured
              ? "bg-primary-container text-on-primary"
              : "bg-surface/90 text-on-surface border border-card-border"
          }`}
        >
          Rank #{recommendation.rank}
        </div>
      </div>
      <div className={`p-md flex flex-col justify-between ${featured ? "w-full md:w-3/5" : "flex-1"}`}>
        <div>
          <div className="flex justify-between items-start mb-2 gap-2">
            <h3 className={`${featured ? "text-headline-md" : "text-title-lg"} font-bold text-on-surface`}>
              {recommendation.restaurant_name}
            </h3>
            <div className="flex items-center gap-1 bg-surface-container rounded-full px-2 py-1 shrink-0">
              <Icon name="star" filled className="text-primary text-sm" />
              <span className="text-label-sm font-bold">{ratingLabel(recommendation.rating)}</span>
            </div>
          </div>
          <div className="flex flex-wrap gap-2 mb-sm">
            {tags.map((tag) => (
              <span key={tag} className="bg-surface-variant text-on-surface-variant text-label-sm px-2 py-1 rounded-full">
                {tag}
              </span>
            ))}
            {recommendation.estimated_cost ? (
              <span className="bg-surface-variant text-on-surface-variant text-label-sm px-2 py-1 rounded-full">
                {recommendation.estimated_cost}
              </span>
            ) : null}
          </div>
        </div>
        <div className={`${whyClass} border rounded-lg p-sm mt-sm`}>
          <h4 className={`text-label-sm flex items-center gap-1 mb-1 ${fallback ? "text-tertiary" : "text-secondary"}`}>
            <Icon name={whyIcon} className="text-[14px]" /> Why this pick
          </h4>
          <p className="text-body-md text-on-surface-variant text-sm">{recommendation.explanation}</p>
        </div>
      </div>
    </article>
  );
}
