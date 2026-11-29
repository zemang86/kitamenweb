"use client";

import { createContext, useContext, useEffect, useSyncExternalStore } from "react";
import { getModeSnapshot, setModeStore, subscribeMode, type Mode } from "@/lib/experience";

type Ctx = { mode: Mode; ready: boolean; setMode: (m: Mode) => void };
const ExperienceContext = createContext<Ctx>({ mode: "lite", ready: false, setMode: () => {} });

const noopSubscribe = () => () => {};

/** Server renders LITE (complete HTML). On the client the device's mode is resolved;
 *  FULL lets experience islands load. <html data-mode> mirrors it for CSS. */
export function ExperienceProvider({ children }: { children: React.ReactNode }) {
  const mode = useSyncExternalStore<Mode>(subscribeMode, getModeSnapshot, () => "lite");
  const ready = useSyncExternalStore(noopSubscribe, () => true, () => false);

  useEffect(() => {
    if (ready) document.documentElement.dataset.mode = mode;
  }, [mode, ready]);

  return (
    <ExperienceContext.Provider value={{ mode, ready, setMode: setModeStore }}>{children}</ExperienceContext.Provider>
  );
}

export const useExperience = () => useContext(ExperienceContext);
