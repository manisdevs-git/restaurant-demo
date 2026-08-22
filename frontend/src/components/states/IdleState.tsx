import { Icon } from "../Icon";

export function IdleState() {
  return (
    <div className="flex-1 flex flex-col h-full rounded-[16px] bg-surface-bright border border-surface-variant border-dashed overflow-hidden min-h-[420px]">
      <div className="p-md border-b border-surface-variant">
        <h2 className="text-headline-lg text-on-surface">Recommendations</h2>
      </div>
      <div className="flex-1 flex flex-col items-center justify-center p-xl text-center">
        <div className="w-24 h-24 mb-6 rounded-full bg-surface-container flex items-center justify-center text-primary-container/20">
          <Icon name="restaurant" filled className="text-6xl" />
        </div>
        <h3 className="text-title-lg text-on-surface mb-2">Ready to discover?</h3>
        <p className="text-body-md text-on-surface-variant max-w-sm">
          Set your preferences and click Get Recommendations.
        </p>
      </div>
    </div>
  );
}
