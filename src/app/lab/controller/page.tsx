import type { Metadata } from "next";
import { ControllerLab, type LabState } from "./ControllerLab";

export const metadata: Metadata = {
  title: "Controller v2: lab",
  robots: { index: false, follow: false },
};

const FINISHES = ["black", "white", "silver", "pink"] as const;

/** Every control can be preset from the URL (?finish=white&p=1&wipe=0.5&mode=xray&yaw=0.6&pitch=0.3&zoom=2),
 *  so a state can be linked to and screenshotted. */
export default async function Page({ searchParams }: { searchParams: Promise<{ [key: string]: string | string[] | undefined }> }) {
  const q = await searchParams;
  const num = (key: string, fallback: number) => {
    const v = Number(q[key]);
    return typeof q[key] === "string" && Number.isFinite(v) ? v : fallback;
  };
  const finish = FINISHES.find((f) => f === q.finish) ?? "black";
  const initial: LabState = {
    finish,
    progress: num("p", 0),
    wipe: num("wipe", 0),
    mode: q.mode === "xray" ? "xray" : "wire",
    yaw: num("yaw", 0),
    pitch: num("pitch", 0),
    zoom: num("zoom", 1),
  };
  return <ControllerLab initial={initial} />;
}
