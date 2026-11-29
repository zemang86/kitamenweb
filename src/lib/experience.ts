// "One site, two modes" (owner decision 2026-11-29, docs/revamp-2027/DIRECTION.md §4).
// LITE  = the server-rendered HTML, complete on its own (what crawlers read).
// FULL  = the experience layer (WebGL, particles, heavy motion), loaded only on capable devices.
// The choice is per device: ?lite=1 / ?lite=0 or the HUD toggle persist it in localStorage.

export type Mode = "lite" | "full";
const KEY = "km-mode";

type NetworkInformation = { saveData?: boolean; effectiveType?: string };

function hasWebGL2(): boolean {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

/** Why the device can't run the experience layer, or null if it can. */
export function incapableReason(): string | null {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return "reduced-motion";
  const conn = (navigator as Navigator & { connection?: NetworkInformation }).connection;
  if (conn?.saveData) return "save-data";
  if (conn?.effectiveType && /(^|-)2g$|^3g$/.test(conn.effectiveType)) return "slow-network";
  const mem = (navigator as Navigator & { deviceMemory?: number }).deviceMemory;
  if (mem !== undefined && mem < 4) return "low-memory";
  if (!hasWebGL2()) return "no-webgl2";
  return null;
}

/** Resolve the mode: URL override > saved choice > capability. Persists URL overrides. */
export function resolveMode(): Mode {
  const q = new URLSearchParams(window.location.search).get("lite");
  if (q === "1" || q === "0") {
    const m: Mode = q === "1" ? "lite" : "full";
    try { localStorage.setItem(KEY, m); } catch {}
    return m;
  }
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === "lite") return "lite";
    if (saved === "full") return incapableReason() === "reduced-motion" ? "lite" : "full";
  } catch {}
  return incapableReason() ? "lite" : "full";
}

export function saveMode(m: Mode) {
  try { localStorage.setItem(KEY, m); } catch {}
}

// --- tiny external store (read through useSyncExternalStore) ---
let cached: Mode | null = null;
const listeners = new Set<() => void>();

export function getModeSnapshot(): Mode {
  if (cached === null) cached = resolveMode();
  return cached;
}
export function setModeStore(m: Mode) {
  saveMode(m);
  cached = m;
  listeners.forEach((l) => l());
}
export function subscribeMode(cb: () => void) {
  listeners.add(cb);
  return () => {
    listeners.delete(cb);
  };
}
