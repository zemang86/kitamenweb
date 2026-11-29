// Client roster for the homepage ticker (owner round 2 #4, 2026-11-29).
//
// THE RULE: a name appears here only if it is on the "Delivered clients with a document behind
// them" line of docs/revamp-2026/service-facts.md (Global facts). Not on that line = not here.
// - BSN, Western Digital and JUPEM are on the line but were internal staff events: the owner has
//   to confirm they are happy to be named before they are added.
// - TGV Cinemas: owner confirmed the Aug 2025 Demon Slayer activation was delivered (2026-11-29);
//   the fact sheet line now carries it.
//
// Logos live in public/clients/. A client with no file shows its name as text, so the bar is
// never half-broken. Never flat-invert a colour mark to fake a dark-ground version: add the brand's
// own reversed cut, or leave `logoDark` out and the dark ticker falls back to the name.
//
// Where each file came from (2026-11-29):
//   ptptn, mediaprima, unifi, toyota   ~/TachysX/public/clients (same files)
//   mdec(-white).svg                   mdec.my site header
//   uoc.png / uoc-white.png            Wikimedia Commons (same design as cyberjaya.edu.my) / cyberjaya.edu.my
//   rhinoshield(-white).svg            rhinoshield.io (Shopify CDN)
//   adfim.png                          adfim.com.my header (soft at large sizes; fine at ticker size)
//   datumjelatek.png                   archived copy of the mall's own site (Wayback, Dec 2024)
//   redbull.svg                        English Wikipedia's vector of the lockup, NOT from Red Bull:
//                                      swap for an official file if Red Bull supplies one
//   tgv(-white).png                    tgv.com.my
// Ministry of Higher Education stays as text on purpose: its official lockup is built on the Jata
// Negara, and the national coat of arms can't be used in a commercial context without permission.

/** A mark on disk. width/height are the file's intrinsic pixels (sips -g pixelWidth -g pixelHeight). */
export type LogoAsset = { src: string; width: number; height: number };

export type Client = {
  name: string;
  /** Mark for the light (fog) ground. */
  logo?: LogoAsset;
  /** Mark for the dark ground. Point it at the same file when the mark reads on both. */
  logoDark?: LogoAsset;
};

const ptptn: LogoAsset = { src: "/clients/ptptn.png", width: 200, height: 200 };
const toyota: LogoAsset = { src: "/clients/toyota.png", width: 1216, height: 200 };

const adfim: LogoAsset = { src: "/clients/adfim.png", width: 512, height: 232 };
const redbull: LogoAsset = { src: "/clients/redbull.svg", width: 380, height: 221 };

export const clients: Client[] = [
  { name: "PTPTN", logo: ptptn, logoDark: ptptn },
  {
    name: "MDEC",
    logo: { src: "/clients/mdec.svg", width: 109, height: 20 },
    logoDark: { src: "/clients/mdec-white.svg", width: 109, height: 20 },
  },
  {
    name: "Media Prima",
    logo: { src: "/clients/mediaprima.png", width: 403, height: 200 },
    logoDark: { src: "/clients/mediaprima-white.png", width: 403, height: 200 },
  },
  { name: "Ministry of Higher Education" },
  {
    name: "unifi",
    logo: { src: "/clients/unifi.png", width: 673, height: 200 },
    logoDark: { src: "/clients/unifi-white.png", width: 673, height: 200 },
  },
  {
    name: "University of Cyberjaya",
    logo: { src: "/clients/uoc.png", width: 1024, height: 305 },
    logoDark: { src: "/clients/uoc-white.png", width: 228, height: 54 },
  },
  { name: "Toyota Gazoo Racing", logo: toyota, logoDark: toyota },
  {
    name: "Rhinoshield",
    logo: { src: "/clients/rhinoshield.svg", width: 217, height: 18 },
    logoDark: { src: "/clients/rhinoshield-white.svg", width: 1523, height: 121 },
  },
  { name: "ADFIM", logo: adfim, logoDark: adfim },
  // navy text on the mark is too weak on the dark ground: name only there
  { name: "Datum Jelatek", logo: { src: "/clients/datumjelatek.png", width: 851, height: 850 } },
  { name: "Red Bull", logo: redbull, logoDark: redbull },
  {
    name: "TGV Cinemas",
    logo: { src: "/clients/tgv.png", width: 384, height: 180 },
    logoDark: { src: "/clients/tgv-white.png", width: 350, height: 164 },
  },
];
