import { titleCase } from "@/lib/api";
import { cleanDisplayText } from "@/lib/text";
import type { Recommendation } from "@/lib/types";
import { Icon } from "./Icon";

const PLACEHOLDER_IMAGES = [
  "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1559339352-11d035aa65de?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1424847651672-bf20a4b0982b?auto=format&fit=crop&w=1200&q=80",
  "https://images.unsplash.com/photo-1550966871-3ed3cdb5ed0c?auto=format&fit=crop&w=1200&q=80",
];

type RestaurantCardProps = {
  recommendation: Recommendation;
  fallback?: boolean;
};

function cuisineLine(cuisine: string): string {
  return cleanDisplayText(cuisine)
    .split(",")
    .map((part) => titleCase(part.trim()))
    .filter(Boolean)
    .slice(0, 3)
    .join(" · ");
}

function ratingClass(rating: number | null): string {
  if (rating == null) {
    return "bg-stone-400";
  }
  if (rating >= 4) {
    return "bg-rating";
  }
  if (rating >= 3) {
    return "bg-rating-mid";
  }
  return "bg-primary";
}

export function RestaurantCard({ recommendation, fallback = false }: RestaurantCardProps) {
  const image = PLACEHOLDER_IMAGES[(recommendation.rank - 1) % PLACEHOLDER_IMAGES.length];
  const name = cleanDisplayText(recommendation.restaurant_name);
  const explanation = cleanDisplayText(recommendation.explanation);
  const meta = [cuisineLine(recommendation.cuisine), recommendation.estimated_cost]
    .filter(Boolean)
    .join(" · ");
  const rating = recommendation.rating;

  return (
    <article className="group bg-white rounded-2xl border border-card-border overflow-hidden shadow-floating hover-lift flex flex-col h-full">
      <div className="relative aspect-[16/9] overflow-hidden bg-surface-container">
        {/* Decorative stock photo — dataset has no restaurant images */}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={image}
          alt=""
          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-[1.04]"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/35 via-transparent to-transparent" />
        <span className="absolute top-3 left-3 bg-white/95 text-on-surface text-[11px] font-semibold tracking-wide px-2.5 py-1 rounded-full">
          {recommendation.rank === 1 ? "Top pick" : `Pick #${recommendation.rank}`}
        </span>
        {rating != null ? (
          <span
            className={`absolute top-3 right-3 ${ratingClass(rating)} text-white text-[13px] font-bold px-2 py-1 rounded-md flex items-center gap-1`}
          >
            {rating.toFixed(1)}
            <Icon name="star" filled className="text-[11px]" />
          </span>
        ) : null}
      </div>

      <div className="p-4 md:p-5 flex flex-col flex-1">
        <h3 className="font-display text-[22px] leading-snug text-on-surface">{name}</h3>
        {meta ? <p className="mt-1.5 text-sm text-on-surface-variant">{meta}</p> : null}

        {explanation ? (
          <p className="mt-4 text-sm leading-6 text-on-surface-variant bg-secondary/5 border border-secondary/10 rounded-xl px-3 py-3">
            <span className={fallback ? "text-tertiary font-semibold" : "text-secondary font-semibold"}>
              {fallback ? "A solid match. " : "Why it fits. "}
            </span>
            {explanation}
          </p>
        ) : null}
      </div>
    </article>
  );
}
