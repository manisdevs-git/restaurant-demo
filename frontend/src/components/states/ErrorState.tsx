import { DEFAULT_API_BASE_URL, getApiBaseUrl } from "@/lib/api";
import { Icon } from "../Icon";

type ErrorStateProps = {
  variant: "offline" | "request";
  message?: string;
  onRetry: () => void;
};

export function ErrorState({ variant, message, onRetry }: ErrorStateProps) {
  if (variant === "offline") {
    return (
      <div className="bg-error-container rounded-xl p-xl flex flex-col items-center justify-center text-center border border-error/20 shadow-sm min-h-[400px]">
        <div className="bg-surface/60 p-md rounded-full mb-md border border-white/40">
          <Icon name="cloud_off" filled className="text-[64px] text-error" />
        </div>
        <h2 className="text-headline-md text-on-error-container mb-xs">Backend API is not reachable.</h2>
        <p className="text-body-md text-on-error-container/80 max-w-md mx-auto mb-md">
          {message ||
            "We're having trouble connecting to our servers. Please check your connection or try again later."}
        </p>
        <div className="flex items-center gap-sm bg-surface-container-low px-sm py-xs rounded-md border border-outline-variant/30 mb-lg">
          <Icon name="dns" className="text-outline text-[18px]" />
          <code className="font-mono text-body-md text-on-surface-variant">{getApiBaseUrl() || DEFAULT_API_BASE_URL}</code>
        </div>
        <button
          type="button"
          onClick={onRetry}
          className="bg-primary-container text-on-primary text-label-md px-lg py-sm rounded-full hover:bg-primary shadow-sm flex items-center gap-xs"
        >
          <Icon name="refresh" className="text-[18px]" />
          Retry Connection
        </button>
      </div>
    );
  }

  return (
    <div className="bg-surface border border-outline-variant rounded-xl p-lg flex flex-col gap-md">
      <div>
        <h2 className="text-title-lg text-on-surface">Curated For You</h2>
        <p className="text-body-md text-on-surface-variant">AI-driven picks based on your preferences.</p>
      </div>
      <div className="bg-error-container/40 border border-error/30 rounded-lg p-md flex items-start gap-md">
        <Icon name="error" filled className="text-error mt-1" />
        <div className="flex-1">
          <h3 className="text-label-md text-on-error-container font-bold mb-1">
            Could not fetch recommendations
          </h3>
          <p className="text-body-md text-on-error-container/80">
            {message || "Internal Server Error. We encountered an issue generating your personalized list."}
          </p>
        </div>
        <button
          type="button"
          onClick={onRetry}
          className="text-error text-label-md px-sm py-xs hover:bg-error-container/60 rounded border border-error/20 whitespace-nowrap"
        >
          Try Again
        </button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-md mt-sm opacity-40 grayscale pointer-events-none">
        <div className="bg-surface-container rounded-lg h-48 border border-outline-variant/30" />
        <div className="bg-surface-container rounded-lg h-48 border border-outline-variant/30" />
        <div className="bg-surface-container rounded-lg h-48 border border-outline-variant/30 hidden md:block" />
      </div>
    </div>
  );
}
