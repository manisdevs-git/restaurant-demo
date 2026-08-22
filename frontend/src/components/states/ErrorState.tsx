import { DEFAULT_API_BASE_URL, getApiBaseUrl } from "@/lib/api";

type ErrorStateProps = {
  variant: "offline" | "request";
  message?: string;
  onRetry: () => void;
};

export function ErrorState({ variant, message, onRetry }: ErrorStateProps) {
  return (
    <section className="bg-white rounded-3xl border border-card-border shadow-floating p-6 md:p-8 max-w-2xl">
      <h2 className="font-display text-3xl text-on-surface">
        {variant === "offline" ? "Can't reach the kitchen" : "We hit a snag"}
      </h2>
      <p className="mt-3 text-body-md text-on-surface-variant leading-7">
        {message ||
          (variant === "offline"
            ? "We couldn't connect to the restaurant service. Check that the API is running, then try again."
            : "Something went wrong while building your list. Please try again.")}
      </p>
      {variant === "offline" ? (
        <code className="mt-4 block text-label-md text-on-surface-variant bg-input rounded-lg px-3 py-2">
          {getApiBaseUrl() || DEFAULT_API_BASE_URL}
        </code>
      ) : null}
      <button
        type="button"
        onClick={onRetry}
        className="mt-6 bg-primary-container text-white text-label-md font-semibold px-5 py-2.5 rounded-xl hover:bg-primary"
      >
        Try again
      </button>
    </section>
  );
}
