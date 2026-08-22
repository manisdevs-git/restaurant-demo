import { Icon } from "./Icon";

export function Header() {
  return (
    <header className="bg-surface shadow-sm flex justify-between items-center w-full px-margin-mobile md:px-lg h-16 max-w-[1200px] mx-auto z-50 relative shrink-0">
      <h1 className="text-title-lg font-semibold font-bold text-primary">
        AI Restaurant Recommendations
      </h1>
      <button
        type="button"
        className="text-on-surface-variant p-2 rounded-full"
        aria-label="Account"
        tabIndex={-1}
      >
        <Icon name="account_circle" />
      </button>
    </header>
  );
}
