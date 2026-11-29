import type { Metadata } from "next";
import { ColourLab } from "./ColourLab";

export const metadata: Metadata = {
  title: "Third colour: design sheets",
  robots: { index: false, follow: false },
};

export default function Page() {
  return <ColourLab />;
}
