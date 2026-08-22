export function LoadingState() {
  return (
    <section className="space-y-5">
      <div>
        <h2 className="font-display text-3xl text-on-surface">Finding your table</h2>
        <p className="text-label-md text-on-surface-variant mt-1">This can take a few seconds.</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {Array.from({ length: 4 }, (_, index) => (
          <div key={index} className="bg-white rounded-2xl border border-card-border overflow-hidden shadow-floating">
            <div className="skeleton aspect-[16/9]" />
            <div className="p-5 space-y-3">
              <div className="skeleton h-6 w-2/3 rounded-md" />
              <div className="skeleton h-4 w-1/2 rounded-md" />
              <div className="skeleton h-16 w-full rounded-xl" />
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
