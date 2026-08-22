export function IdleState() {
  return (
    <section className="relative overflow-hidden rounded-3xl min-h-[380px] border border-card-border shadow-floating">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src="https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1600&q=80"
        alt=""
        className="absolute inset-0 w-full h-full object-cover"
      />
      <div className="absolute inset-0 bg-gradient-to-r from-stone-950/80 via-stone-950/55 to-stone-950/20" />
      <div className="relative z-10 max-w-xl px-6 py-12 md:px-10 md:py-16 text-white">
        <p className="text-[12px] uppercase tracking-[0.18em] text-orange-200">Tonight&apos;s table</p>
        <h2 className="font-display text-4xl md:text-5xl leading-tight mt-3">
          Tell us what you&apos;re in the mood for
        </h2>
        <p className="mt-4 text-base md:text-lg text-white/80 leading-7">
          Choose a city, budget, and cuisine above. We&apos;ll rank restaurants from our listings — not a live map search.
        </p>
      </div>
    </section>
  );
}
