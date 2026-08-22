export function Header() {
  return (
    <header className="sticky top-0 z-50 border-b border-card-border/80 bg-white/90 backdrop-blur-md">
      <div className="max-w-6xl mx-auto px-4 md:px-6 h-16 flex items-center">
        <div className="flex items-center gap-3 min-w-0">
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-primary-container text-white font-display text-lg leading-none">
            F
          </span>
          <div className="min-w-0">
            <p className="font-display text-[22px] leading-none text-on-surface tracking-tight">
              Find a table
            </p>
            <p className="text-[12px] text-on-surface-variant mt-1">
              Picks from real restaurant listings
            </p>
          </div>
        </div>
      </div>
    </header>
  );
}
