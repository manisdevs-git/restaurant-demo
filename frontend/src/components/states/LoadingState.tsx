import { Icon } from "../Icon";

export function LoadingState() {
  return (
    <div className="w-full flex flex-col gap-lg items-center pt-md">
      <div className="text-center flex flex-col items-center gap-2 mb-md">
        <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-surface-container-low mb-2 shadow-sm border border-card-border">
          <Icon name="auto_awesome" filled className="text-primary text-2xl animate-spin-slow" />
        </div>
        <h2 className="text-headline-lg text-on-surface">Curating Your Menu</h2>
        <p className="text-body-md text-on-surface-variant opacity-80">
          AI ranking can take several seconds
        </p>
      </div>
      <div className="flex flex-wrap justify-center gap-sm mb-lg">
        <div className="skeleton h-10 w-32 rounded-full opacity-60" />
        <div className="skeleton h-10 w-40 rounded-full opacity-60" />
        <div className="skeleton h-10 w-28 rounded-full opacity-60" />
      </div>
      <div className="w-full grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-md">
        <div className="bg-white rounded-2xl border border-card-border overflow-hidden shadow-sm flex flex-col md:col-span-2 lg:col-span-2 h-[400px]">
          <div className="skeleton w-full h-2/3" />
          <div className="p-md flex flex-col gap-3 flex-1 justify-center">
            <div className="skeleton h-8 w-3/4 rounded-md" />
            <div className="skeleton h-4 w-1/2 rounded-md" />
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-card-border overflow-hidden shadow-sm h-[280px]">
          <div className="skeleton w-full h-1/2" />
          <div className="p-sm flex flex-col gap-2 flex-1 justify-center">
            <div className="skeleton h-6 w-2/3 rounded-md" />
            <div className="skeleton h-4 w-1/3 rounded-md" />
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-card-border overflow-hidden shadow-sm h-[280px]">
          <div className="skeleton w-full h-1/2" />
          <div className="p-sm flex flex-col gap-2">
            <div className="skeleton h-6 w-3/4 rounded-md" />
            <div className="skeleton h-4 w-1/2 rounded-md" />
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-card-border overflow-hidden shadow-sm h-[280px] hidden md:block">
          <div className="skeleton w-full h-1/2" />
          <div className="p-sm flex flex-col gap-2">
            <div className="skeleton h-6 w-5/6 rounded-md" />
            <div className="skeleton h-4 w-1/4 rounded-md" />
          </div>
        </div>
      </div>
    </div>
  );
}
