// The top of every inner page: the homepage hero's viewfinder at small scale. A rail (where you
// are, and one optional fact on the right), the H1 in the display face, a lede. Server component,
// no motion: the H1 is the page's largest paint and must never wait for anything.

const corner = "absolute h-3.5 w-3.5 border-zinc-600";

export function PageHeader({
  path,
  title,
  lede,
  meta,
  children,
}: {
  /** Rail label: where this page sits, e.g. "Works", or links for a deeper page. */
  path: React.ReactNode;
  /** The H1, copied from the page as it was: a re-skin does not rewrite headings. */
  title: string;
  lede?: React.ReactNode;
  /** One short fact for the right end of the rail, e.g. "6 on record". */
  meta?: React.ReactNode;
  children?: React.ReactNode;
}) {
  return (
    <header className="px-6 pb-8 pt-28 md:px-10 md:pb-12 md:pt-32">
      <div className="relative mx-auto max-w-[1600px] px-4 py-5 md:px-8 md:py-8">
        <div aria-hidden="true" className="pointer-events-none absolute inset-0">
          <span className={`${corner} left-0 top-0 border-l border-t`} />
          <span className={`${corner} right-0 top-0 border-r border-t`} />
          <span className={`${corner} bottom-0 left-0 border-b border-l`} />
          <span className={`${corner} bottom-0 right-0 border-b border-r`} />
        </div>
        <div className="text-label-xs flex items-center justify-between gap-4 text-zinc-500">
          <p className="flex min-w-0 items-center gap-2 whitespace-nowrap">
            <span aria-hidden="true" className="size-1.5 shrink-0 bg-accent" />
            {/* phones: the path alone, or a deeper page's rail wraps */}
            <span className="max-sm:hidden">
              KITAMEN <span aria-hidden="true">/</span>
            </span>
            {/* links in the rail get a 36px tap height without moving the text */}
            <span className="-my-2.5 truncate py-2.5 text-zinc-300 [&_a]:-my-2.5 [&_a]:inline-block [&_a]:py-2.5">{path}</span>
          </p>
          {meta ? <p className="shrink-0">{meta}</p> : null}
        </div>
        <h1 className="display mt-8 text-[clamp(30px,4.4vw,60px)] leading-[1.02] text-white md:mt-12">{title}</h1>
        {lede ? <p className="text-body-lg mt-4 max-w-[640px] text-zinc-400 md:mt-5">{lede}</p> : null}
        {children}
      </div>
    </header>
  );
}
