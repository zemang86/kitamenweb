/** Section kicker: "(01) What we do". The number takes the accent; colours follow the section's ground. */
export function Eyebrow({ n, children, className = "" }: { n: string; children?: React.ReactNode; className?: string }) {
  return (
    <p className={`text-label text-ink-mute ${className}`}>
      (<span className="text-accent-ink">{n}</span>){children ? <> {children}</> : null}
    </p>
  );
}
