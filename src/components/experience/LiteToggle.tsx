"use client";

import { useExperience } from "@/components/experience/ExperienceProvider";

/** HUD switch between the full experience and lite mode (persisted per device). */
export function LiteToggle({ className = "" }: { className?: string }) {
  const { mode, ready, setMode } = useExperience();
  const full = mode === "full";
  return (
    <button
      type="button"
      onClick={() => setMode(full ? "lite" : "full")}
      aria-pressed={!full}
      title={full ? "Switch to lite mode (no 3D or heavy motion)" : "Switch to full experience"}
      className={`chip gap-2 text-zinc-300 transition-colors hover:border-accent hover:text-white ${ready ? "" : "invisible"} ${className}`}
    >
      <span aria-hidden="true" className={`h-1.5 w-1.5 rounded-full ${full ? "bg-accent" : "bg-zinc-500"}`} />
      {full ? "FX On" : "Lite"}
    </button>
  );
}
