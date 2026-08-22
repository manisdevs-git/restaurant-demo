type IconProps = {
  name: string;
  filled?: boolean;
  className?: string;
};

const PATHS: Record<string, { outline: string; filled?: string }> = {
  account_circle: {
    outline:
      "M12 12a4 4 0 1 0-4-4 4 4 0 0 0 4 4Zm0 2c-4.4 0-8 2.2-8 5v1h16v-1c0-2.8-3.6-5-8-5Z",
    filled:
      "M12 12a4 4 0 1 0-4-4 4 4 0 0 0 4 4Zm0 2c-4.4 0-8 2.2-8 5v1h16v-1c0-2.8-3.6-5-8-5Z",
  },
  auto_awesome: {
    outline:
      "M12 3.2 13.4 8 18 9.4 13.4 10.8 12 15.6 10.6 10.8 6 9.4 10.6 8 12 3.2Zm6.4 8.2 0.7 2.2 2.2.7-2.2.7-.7 2.2-.7-2.2-2.2-.7 2.2-.7.7-2.2ZM5.8 13.4l.6 1.8 1.8.6-1.8.6-.6 1.8-.6-1.8-1.8-.6 1.8-.6.6-1.8Z",
    filled:
      "M12 3.2 13.4 8 18 9.4 13.4 10.8 12 15.6 10.6 10.8 6 9.4 10.6 8 12 3.2Zm6.4 8.2 0.7 2.2 2.2.7-2.2.7-.7 2.2-.7-2.2-2.2-.7 2.2-.7.7-2.2ZM5.8 13.4l.6 1.8 1.8.6-1.8.6-.6 1.8-.6-1.8-1.8-.6 1.8-.6.6-1.8Z",
  },
  cloud_off: {
    outline:
      "M4 15.5A4.5 4.5 0 0 1 7.2 8.2 6 6 0 0 1 16.8 9 4 4 0 0 1 20 16.2M3 3l18 18",
  },
  dns: {
    outline:
      "M4 6h16v5H4V6Zm0 7h16v5H4v-5Zm3 2.5a1 1 0 1 0 0-2 1 1 0 0 0 0 2Zm0-7a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z",
  },
  error: {
    outline: "M12 3 3 20h18L12 3Zm0 6v5m0 3h.01",
    filled: "M12 3 3 20h18L12 3Zm-1 6h2v5h-2V9Zm1 8.2a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z",
  },
  format_quote: {
    outline:
      "M8.5 11.5c0-2.2 1.4-3.8 3.5-4.4v2.1c-1 .4-1.6 1.2-1.6 2.3H12v5H7v-5h1.5Zm7 0c0-2.2 1.4-3.8 3.5-4.4v2.1c-1 .4-1.6 1.2-1.6 2.3H19v5h-5v-5h1.5Z",
  },
  info: {
    outline: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18Zm0-12h.01M11 12h1v5h1",
  },
  location_on: {
    outline:
      "M12 21s-7-6.2-7-11a7 7 0 1 1 14 0c0 4.8-7 11-7 11Zm0-8.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z",
    filled:
      "M12 21s-7-6.2-7-11a7 7 0 1 1 14 0c0 4.8-7 11-7 11Zm0-8.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z",
  },
  payments: {
    outline:
      "M3 7.5A1.5 1.5 0 0 1 4.5 6h15A1.5 1.5 0 0 1 21 7.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 16.5v-9ZM3 10h18M7 15h4",
  },
  progress_activity: {
    outline: "M12 4a8 8 0 1 1-8 8",
  },
  refresh: {
    outline: "M20 12a8 8 0 1 1-2.3-5.6M20 5v5h-5",
  },
  restaurant: {
    outline:
      "M7 3v8a2 2 0 0 0 2 2v8M5 3c0 2 .7 3.5 2 4M9 3c0 2-.7 3.5-2 4M16 3v7c0 1.1.9 2 2 2v9M16 3c1.7 0 3 1.8 3 4v3",
  },
  restaurant_menu: {
    outline:
      "M7 3v8a2 2 0 0 0 2 2v8M5 3c0 2 .7 3.5 2 4M9 3c0 2-.7 3.5-2 4M16 3v7c0 1.1.9 2 2 2v9M16 3c1.7 0 3 1.8 3 4v3",
  },
  search_off: {
    outline: "m15.5 15.5 5 5M4 4l6 6m4.5 1.5a6 6 0 1 1-8.5-8.5",
  },
  star: {
    outline:
      "m12 3.6 2.4 4.9 5.4.8-3.9 3.8.9 5.4L12 15.9 7.2 18.5l.9-5.4L4.2 9.3l5.4-.8L12 3.6Z",
    filled:
      "m12 3.6 2.4 4.9 5.4.8-3.9 3.8.9 5.4L12 15.9 7.2 18.5l.9-5.4L4.2 9.3l5.4-.8L12 3.6Z",
  },
  star_half: {
    outline:
      "m12 3.6 2.4 4.9 5.4.8-3.9 3.8.9 5.4L12 15.9 7.2 18.5l.9-5.4L4.2 9.3l5.4-.8L12 3.6ZM12 6.4v8.4l3.6 2-0.7-4.1 3-2.9-4.1-.6L12 6.4Z",
  },
  temp_preferences_custom: {
    outline:
      "M4 7h10M4 12h16M4 17h8M18.5 6.5 20 8l-5 5-2 .4.4-2 5-5Z",
  },
  tune: {
    outline: "M4 7h16M4 12h10M4 17h16M14 10v4M8 5v4M18 15v4",
  },
  warning: {
    outline: "M12 4 3 19h18L12 4Zm0 6v4m0 3h.01",
  },
};

export function Icon({ name, filled = false, className = "" }: IconProps) {
  const icon = PATHS[name] ?? PATHS.restaurant;
  const path = filled && icon.filled ? icon.filled : icon.outline;

  return (
    <svg
      viewBox="0 0 24 24"
      width="1em"
      height="1em"
      className={`inline-block shrink-0 align-middle ${className}`}
      fill={filled ? "currentColor" : "none"}
      stroke={filled ? "none" : "currentColor"}
      strokeWidth={filled ? 0 : 1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={path} />
    </svg>
  );
}
