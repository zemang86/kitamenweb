import Link from "next/link";
import type { WikiMeta, WikiTypeKey } from "@/lib/wiki";
import { entityPath } from "@/lib/wiki";

/** Card used on the wiki landing + per-type index pages: a quiet dark panel, the match cards' cousin. */
export function EntityCard({
  type,
  slug,
  meta,
}: {
  type: WikiTypeKey;
  slug: string;
  meta: WikiMeta;
}) {
  return (
    <Link
      href={entityPath(type, slug)}
      data-ground="dark"
      className="hud-panel group flex h-full flex-col border border-zinc-800 bg-zinc-950 p-5 transition-[border-color,box-shadow] duration-300 hover:border-zinc-600 hover:shadow-[inset_4px_0_0_var(--color-accent)] focus-visible:border-accent focus-visible:outline-none md:p-6"
    >
      <h3 className="display text-[clamp(16px,1.4vw,20px)] leading-[1.1] text-white transition-colors group-hover:text-accent">
        {meta.title}
      </h3>
      <p className="text-body-sm mt-3 line-clamp-3 flex-1 text-zinc-400">{meta.summary}</p>
      {meta.tags?.length ? (
        <div className="mt-4 flex flex-wrap gap-1.5">
          {meta.tags.slice(0, 3).map((tag) => (
            <span key={tag} className="chip">
              {tag}
            </span>
          ))}
        </div>
      ) : null}
    </Link>
  );
}
