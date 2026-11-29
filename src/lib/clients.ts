// Client roster for the homepage ticker (owner round 2 #4, 2026-11-29).
//
// THE RULE: a name appears here only if it is on the "Delivered clients with a document behind
// them" line of docs/revamp-2026/service-facts.md (Global facts). Not on that line = not here.
// - BSN, Western Digital and JUPEM are on the line but were internal staff events: the owner has
//   to confirm they are happy to be named before they are added.
// - TGV Cinemas was in the old text ticker but is NOT on that line (gallery photos exist, the
//   agreement in Drive is a draft). Left out until the owner confirms and the fact sheet says so.
//
// Logos live in public/clients/ (copied from ~/TachysX/public/clients, same files). A client with
// no file shows its name as text, so the bar is never half-broken. Never flat-invert a colour
// mark to fake a dark-ground version: add the brand's own reversed cut, or leave `logoDark` out
// and the dark ticker falls back to the name.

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

// Order alternates marks and names so the bar doesn't read as "logos, then a list".
export const clients: Client[] = [
  { name: "PTPTN", logo: ptptn, logoDark: ptptn },
  { name: "MDEC" },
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
  { name: "University of Cyberjaya" },
  { name: "Toyota Gazoo Racing", logo: toyota, logoDark: toyota },
  { name: "Rhinoshield" },
  { name: "ADFIM" },
  { name: "Datum Jelatek" },
  { name: "Red Bull" },
];
