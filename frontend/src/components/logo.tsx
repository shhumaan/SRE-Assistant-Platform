/**
 * AutoSRE logo: a pulse trace that settles into a check mark,
 * for "signal detected, fix confirmed".
 */
type LogoProps = {
  /** Height of the mark in pixels. The wordmark scales with it. */
  size?: number;
  /** Set to false to render the mark without the "AutoSRE" wordmark. */
  withWordmark?: boolean;
  className?: string;
};

export function LogoMark({ size = 36, className }: { size?: number; className?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      <rect width="64" height="64" rx="14" fill="#0B7A75" />
      <path
        d="M8 34h10l5-14 8 26 6-18 4 9 15-17"
        stroke="#F0FDFA"
        strokeWidth="5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="56" cy="20" r="3.5" fill="#A5B4FC" />
    </svg>
  );
}

export function Logo({ size = 36, withWordmark = true, className }: LogoProps) {
  return (
    <span className={`inline-flex items-center gap-2 ${className ?? ''}`}>
      <LogoMark size={size} />
      {withWordmark && (
        <span className="text-xl font-bold tracking-tight text-gray-900">
          Auto<span className="text-teal-700">SRE</span>
        </span>
      )}
    </span>
  );
}
