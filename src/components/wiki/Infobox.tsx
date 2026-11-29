import Image from "next/image";
import type { WikiMeta, WikiTypeConfig } from "@/lib/wiki";

/**
 * Wikipedia-style infobox: a compact, scannable fact block. This is the part
 * answer engines love — a dense, structured summary of the entity.
 * Drawn as a HUD panel (the ops-log terminal), like the match sheet on the case pages.
 */
export function Infobox({
  meta,
  type,
}: {
  meta: WikiMeta;
  type: WikiTypeConfig;
}) {
  return (
    <aside className="hud-panel border border-zinc-800 bg-zinc-950">
      <p className="text-label-xs flex items-center gap-2 border-b border-zinc-800 px-5 py-3 text-zinc-400">
        <span aria-hidden="true" className="size-1.5 bg-accent" />
        {type.label}
      </p>
      <div className="p-5">
        <h2 className="display text-[clamp(18px,1.6vw,22px)] leading-[1.1] text-white">{meta.title}</h2>

        {meta.hero ? (
          <div className="shape relative mt-4 aspect-[4/3] w-full overflow-hidden bg-zinc-900">
            <Image
              src={meta.hero}
              alt={meta.title}
              fill
              sizes="(max-width: 1024px) 100vw, 360px"
              className="object-cover"
            />
          </div>
        ) : null}
      </div>

      {meta.facts?.length ? (
        <dl className="divide-y divide-zinc-900 border-t border-zinc-800">
          {meta.facts.map((f) => (
            <div key={f.label} className="grid grid-cols-[minmax(0,2fr)_minmax(0,3fr)] gap-3 px-5 py-3">
              <dt className="text-label-xs pt-0.5 text-zinc-500">{f.label}</dt>
              <dd className="text-body-sm text-zinc-200">{f.value}</dd>
            </div>
          ))}
        </dl>
      ) : null}

      {meta.updated ? (
        <p className="text-label-xs border-t border-zinc-800 px-5 py-3 text-zinc-500">Updated {meta.updated}</p>
      ) : null}
    </aside>
  );
}
