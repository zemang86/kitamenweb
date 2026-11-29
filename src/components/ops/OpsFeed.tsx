"use client";

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";
import { pinned, replay, WINDOW, type OpsLine, type Status, type Tone } from "@/components/ops/ops-data";

// The ops log panel. Server HTML (LITE, crawlers) = every line in its real final state.
// FULL mode, once in view: pinned rows stay put; the replay window streams lines in. Each new line
// arrives "in progress" (yellow) or "review" (red), settles to its real status (green) with a
// flash, and the oldest scrolls off. Hover, focus or tap a row for its spec callout. The feed
// pauses while the pointer or focus is inside the panel, off screen, or on the pause button.

const DOT: Record<Tone, string> = { done: "bg-emerald-400", progress: "bg-amber-400", alert: "bg-red-500" };
const TXT: Record<Tone, string> = { done: "text-emerald-400", progress: "text-amber-300", alert: "text-red-400" };

const ARRIVE_EVERY = 2800;
const FIRST_AFTER = 1200;
const SETTLE_AFTER = 1700;
const LEAVE_MS = 260;

type Item = { key: number; line: OpsLine; settled: boolean; leaving?: boolean };
type Spec = { line: OpsLine; top: number };

const desktopSeed = replay.slice(0, WINDOW.desktop);
const mobileSeed = replay.filter((l) => l.mobile);
// Seeds first, then the rest: the cycle is contiguous with what's on screen, so no line is shown twice.
const mobileCycle = [...mobileSeed, ...replay.filter((l) => !l.mobile && l.from?.tone === "alert")];

const settledItems = (lines: OpsLine[]): Item[] => lines.map((line, i) => ({ key: -1 - i, line, settled: true }));
const staticItems = settledItems(replay);

export function OpsFeed() {
  const { mode } = useExperience();
  const wrapRef = useRef<HTMLDivElement>(null);
  const listRef = useRef<HTMLOListElement>(null);

  const [live, setLive] = useState(false);
  const [items, setItems] = useState<Item[]>(staticItems);
  const [inView, setInView] = useState(false);
  const [hold, setHold] = useState(false); // pointer/focus inside the panel
  const [paused, setPaused] = useState(false);
  const [spec, setSpec] = useState<Spec | null>(null);

  const itemsRef = useRef(items);
  const cycleRef = useRef<OpsLine[]>(replay);
  const windowRef = useRef(WINDOW.desktop);
  const cursorRef = useRef(0);
  const keyRef = useRef(0);
  const shiftRef = useRef(0);
  const touchAt = useRef(-1e9); // timeStamp of the last touch/pen pointerdown: tells taps from keyboard focus

  useEffect(() => {
    itemsRef.current = items;
  }, [items]);

  // Go live the first time the panel is in view (FULL mode, motion allowed).
  useEffect(() => {
    const el = wrapRef.current;
    if (mode !== "full" || !el) return;
    const io = new IntersectionObserver(
      ([en]) => {
        setInView(en.isIntersecting);
        if (!en.isIntersecting || live) return;
        if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        const mobile = window.matchMedia("(max-width: 767px)").matches;
        const seed = mobile ? mobileSeed : desktopSeed;
        cycleRef.current = mobile ? mobileCycle : replay;
        windowRef.current = mobile ? WINDOW.mobile : WINDOW.desktop;
        cursorRef.current = seed.length;
        setItems(settledItems(seed));
        setLive(true);
      },
      { threshold: 0.25 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [mode, live]);

  // Switching to LITE shows the static list again (the live state is kept for a switch back).
  const showLive = live && mode === "full";
  const shown = showLive ? items : staticItems;

  // Settling outlives pauses, so a line never sticks "in progress"; cleared on unmount only.
  const settleTimers = useRef(new Set<ReturnType<typeof setTimeout>>());
  useEffect(() => {
    const set = settleTimers.current;
    return () => set.forEach(clearTimeout);
  }, []);

  // The feed loop: runs only while live, on screen, and nobody is reading a line.
  const running = showLive && inView && !hold && !paused && !spec;
  useEffect(() => {
    if (!running) return;
    const timers = new Set<ReturnType<typeof setTimeout>>();
    const later = (fn: () => void, ms: number, set = timers) => {
      const t = setTimeout(() => {
        set.delete(t);
        fn();
      }, ms);
      set.add(t);
    };

    const commit = () => {
      const size = windowRef.current;
      const full = itemsRef.current.length >= size;
      const first = listRef.current?.firstElementChild as HTMLElement | null;
      shiftRef.current = full && first ? first.offsetHeight : 0;
      const cycle = cycleRef.current;
      const line = cycle[cursorRef.current % cycle.length];
      cursorRef.current += 1;
      const key = ++keyRef.current;
      setItems((prev) => [...prev.slice(prev.length >= size ? 1 : 0), { key, line, settled: false }]);
      later(
        () => setItems((prev) => prev.map((it) => (it.key === key ? { ...it, settled: true } : it))),
        SETTLE_AFTER,
        settleTimers.current,
      );
      later(step, ARRIVE_EVERY);
    };
    const step = () => {
      if (itemsRef.current.length >= windowRef.current) {
        setItems((prev) => prev.map((it, i) => (i === 0 ? { ...it, leaving: true } : it)));
        later(commit, LEAVE_MS);
      } else commit();
    };

    later(step, FIRST_AFTER);
    return () => {
      timers.forEach(clearTimeout);
      // a pause mid-exit: bring the fading line back rather than leave a gap
      setItems((prev) => (prev.some((it) => it.leaving) ? prev.map((it) => ({ ...it, leaving: false })) : prev));
    };
  }, [running]);

  // FLIP: when the oldest line leaves, slide the rest up into its place.
  useLayoutEffect(() => {
    const h = shiftRef.current;
    const list = listRef.current;
    if (!h || !list) return;
    shiftRef.current = 0;
    list.style.transition = "none";
    list.style.transform = `translateY(${h}px)`;
    void list.offsetHeight;
    list.style.transition = "transform 560ms cubic-bezier(.16,1,.3,1)";
    list.style.transform = "";
  }, [items]);

  const openSpec = (line: OpsLine, el: HTMLElement) => {
    const wrap = wrapRef.current?.getBoundingClientRect();
    if (!wrap) return;
    setSpec({ line, top: el.getBoundingClientRect().bottom - wrap.top + 6 });
  };
  // Mouse: hover. Keyboard: focus. Touch: tap toggles (a tap also focuses, so focus ignores taps).
  const tapped = (e: React.SyntheticEvent) => e.timeStamp - touchAt.current < 600;
  const rowHandlers = (line: OpsLine) => ({
    onPointerDown: (e: React.PointerEvent) => e.pointerType !== "mouse" && (touchAt.current = e.timeStamp),
    onPointerEnter: (e: React.PointerEvent<HTMLElement>) => e.pointerType === "mouse" && openSpec(line, e.currentTarget),
    onPointerLeave: (e: React.PointerEvent) => e.pointerType === "mouse" && setSpec(null),
    onFocus: (e: React.FocusEvent<HTMLElement>) => !tapped(e) && openSpec(line, e.currentTarget),
    onBlur: () => setSpec(null),
    onClick: (e: React.MouseEvent<HTMLElement>) => {
      if (!tapped(e)) return;
      if (spec?.line.id === line.id) setSpec(null);
      else openSpec(line, e.currentTarget);
    },
  });

  // Touch: tapping anywhere outside a row closes the callout (iOS doesn't focus/blur buttons).
  useEffect(() => {
    if (!spec) return;
    const close = (e: PointerEvent) => !(e.target as Element | null)?.closest?.(".ops-row") && setSpec(null);
    document.addEventListener("pointerdown", close);
    return () => document.removeEventListener("pointerdown", close);
  }, [spec]);

  const row = (it: Item, isPinned: boolean) => {
    const { line } = it;
    const st: Status = it.settled || !line.from ? line.status : line.from;
    const arrived = showLive && !isPinned && it.key > 0;
    const cls = [
      "ops-row relative",
      !line.mobile && (isPinned || !showLive) ? "max-md:hidden" : "",
      arrived ? "ops-in" : "",
      arrived && it.settled ? "ops-flash" : "",
      it.leaving ? "ops-leave" : "",
    ].join(" ");
    return (
      <li key={isPinned ? line.id : it.key} className={cls}>
        <button
          type="button"
          {...rowHandlers(line)}
          className="grid w-full cursor-help grid-cols-[4rem_minmax(0,1fr)_auto] items-baseline gap-x-4 px-5 py-2.5 text-left transition-colors hover:bg-white/[0.03] focus-visible:bg-white/[0.05] focus-visible:outline-none md:grid-cols-[4.5rem_minmax(0,1.2fr)_minmax(0,1fr)_7.5rem]"
        >
          <span className="text-zinc-500">{line.when}</span>
          <span className="min-w-0">
            <span className="block text-zinc-300 md:truncate">{line.event}</span>
            <span className="block text-zinc-500">{line.action}</span>
          </span>
          <span
            className={`col-span-2 col-start-2 transition-colors duration-500 md:col-span-1 md:col-start-auto ${st.tone === "done" ? "text-white" : "text-zinc-400"}`}
          >
            {line.value}
          </span>
          <span
            className={`col-start-3 row-start-1 flex items-center gap-1.5 justify-self-end text-[11px] uppercase tracking-wider md:col-start-auto md:row-start-auto ${TXT[st.tone]}`}
          >
            <span
              aria-hidden="true"
              className={`ops-dot h-1.5 w-1.5 shrink-0 rounded-full ${DOT[st.tone]} ${
                st.tone !== "done" || line.status.label === "running" ? "is-active" : ""
              }`}
            />
            {/* mobile: the dot carries the status (legend below); the word stays for screen readers */}
            <span className="max-md:sr-only">{st.label}</span>
          </span>
        </button>
        <span className="sr-only">
          {line.spec.map(([k, v]) => `${k}: ${v}. `).join("")}Source: {line.source}.{line.note ? ` ${line.note}` : ""}
        </span>
      </li>
    );
  };

  return (
    <div
      ref={wrapRef}
      className="relative"
      onPointerLeave={() => setHold(false)}
      onPointerEnter={(e) => e.pointerType === "mouse" && setHold(true)}
      onFocus={() => setHold(true)}
      onBlur={(e) => !e.currentTarget.contains(e.relatedTarget as Node) && setHold(false)}
    >
      <div className="hud-panel border border-zinc-800 bg-black/60">
        <div className="text-h6sm flex items-center justify-between gap-4 border-b border-zinc-800 px-5 py-3 text-zinc-400">
          <span className="flex items-center gap-2">
            <span aria-hidden="true" className="live-dot h-2 w-2 rounded-full bg-accent" />
            kitamen/ops
          </span>
          {showLive ? (
            <button
              type="button"
              onClick={() => setPaused((p) => !p)}
              aria-pressed={paused}
              className="text-h6sm flex items-center gap-2 text-[12px] text-zinc-400 transition-colors hover:text-white"
            >
              <span aria-hidden="true">{paused ? "▶" : "❚❚"}</span>
              {paused ? "Play replay" : "Pause replay"}
            </button>
          ) : (
            <span className="hidden text-[12px] sm:inline">source: event reports</span>
          )}
        </div>

        <p className="text-h6sm border-b border-zinc-900 px-5 pb-1.5 pt-3 text-[11px] text-zinc-600">Pinned</p>
        <ol className="divide-y divide-zinc-900 font-mono text-[13px] leading-relaxed">
          {pinned.map((line) => row({ key: 0, line, settled: true }, true))}
        </ol>

        <p className="text-h6sm flex justify-between gap-4 border-y border-zinc-900 px-5 pb-1.5 pt-3 text-[11px] text-zinc-600">
          <span>Replay · past events, from our reports</span>
          <span className="hidden sm:inline">not live client data</span>
        </p>
        <div className="overflow-hidden">
          <ol
            ref={listRef}
            data-live={showLive}
            aria-live="off"
            className="ops-replay divide-y divide-zinc-900 font-mono text-[13px] leading-relaxed"
          >
            {shown.map((it) => row(it, false))}
          </ol>
        </div>

        <div className="text-h6sm flex flex-wrap items-center justify-between gap-x-6 gap-y-2 border-t border-zinc-800 px-5 py-3 text-zinc-500">
          <span className="flex items-center gap-2">
            <span aria-hidden="true" className="ops-caret inline-block h-3.5 w-2 bg-accent" />
            awaiting your brief
          </span>
          <span aria-hidden="true" className="flex gap-4 text-[11px] text-zinc-500">
            <span className="flex items-center gap-1.5"><span className={`h-1.5 w-1.5 rounded-full ${DOT.done}`} />done</span>
            <span className="flex items-center gap-1.5"><span className={`h-1.5 w-1.5 rounded-full ${DOT.progress}`} />in progress</span>
            <span className="flex items-center gap-1.5"><span className={`h-1.5 w-1.5 rounded-full ${DOT.alert}`} />alert</span>
          </span>
        </div>
      </div>

      {/* Spec callout: one floating card, outside the clipped panel so it can overhang. */}
      {spec && (
        <div
          aria-hidden="true"
          style={{ top: spec.top }}
          className="ops-callout pointer-events-none absolute left-3 right-3 z-30 border border-zinc-700 bg-[#0d0d0f]/95 p-4 shadow-2xl backdrop-blur-sm md:left-[6.25rem] md:right-auto md:w-[400px]"
        >
          <p className="text-h6sm flex items-baseline justify-between gap-4 text-[11px] text-zinc-500">
            <span className="text-accent">Spec</span>
            <span>{spec.line.when}</span>
          </p>
          <p className="mt-1.5 font-mono text-[14px] text-white">{spec.line.event}</p>
          <dl className="mt-3 grid grid-cols-[6.5rem_minmax(0,1fr)] gap-x-3 gap-y-1.5 font-mono text-[12px] leading-snug">
            {spec.line.spec.map(([k, v]) => (
              <div key={k} className="contents">
                <dt className="uppercase tracking-wider text-zinc-500">{k}</dt>
                <dd className="text-zinc-200">{v}</dd>
              </div>
            ))}
          </dl>
          {spec.line.note && <p className="mt-3 text-[12px] leading-snug text-amber-200/80">{spec.line.note}</p>}
          <p className="mt-3 border-t border-zinc-800 pt-2.5 text-[11px] leading-snug text-zinc-500">
            Source: {spec.line.source}
          </p>
        </div>
      )}
    </div>
  );
}
