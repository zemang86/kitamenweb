"use client";

import { useEffect, useState } from "react";

const fmt = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Kuala_Lumpur",
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
  hour12: false,
});

/** Live Kuala Lumpur timecode for the HUD. Server renders a placeholder (no hydration mismatch). */
export function HudClock() {
  const [now, setNow] = useState<string | null>(null);
  useEffect(() => {
    const id = setInterval(() => setNow(fmt.format(new Date())), 1000);
    return () => clearInterval(id);
  }, []);
  return (
    <time suppressHydrationWarning className="tabular-nums">
      KL {now ?? "--:--:--"}
    </time>
  );
}
