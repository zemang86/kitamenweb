// Case studies as "match cards" (DIRECTION.md §3 row 5; owner feedback 2026-11-29 #4):
// event · year · format · result, plus a hero photo from the project's own gallery.
//
// Facts: docs/revamp-2026/service-facts.md (proof tables + "Claims to avoid") and the project
// copy in works.ts. Rules carried over: no MCG/UTOPIA attendance claims, no KEK "largest",
// "142k" or "5M"; TGR has no headcount, so its result is what was delivered, not a number.
// TGR year: 2025 (photos, file dates and the project folder; service-facts.md says 2026, which
// is the stale works.ts value it was compiled from, see research-gallery.md §2).

export type MatchCard = {
  slug: string; // → /projects/[slug]
  event: string;
  client: string;
  years: string;
  service: string;
  format: string;
  result: string;
  photo: string;
  alt: string;
};

export const matchCards: Record<string, MatchCard> = {
  ptptn: {
    slug: "ptptn",
    event: "PTPTN Esports Challenge",
    client: "PTPTN",
    years: "2023–26",
    service: "PlaySuite",
    format: "Mobile Legends tournament (PUBG Mobile in 2023), tied to PTPTN's SSPN savings campaign",
    result: "4 editions in a row · 64 teams and 360 players in 2026",
    photo: "/images/works/ptptn/ptptn-4.jpg",
    alt: "Winners and officials on stage at the PTPTN Esports Challenge prize-giving, under the event LED wall",
  },
  kek: {
    slug: "kek",
    event: "Kejohanan E-Sukan Kampus",
    client: "Media Prima × Celcom XPAX",
    years: "2019",
    service: "PlayLab",
    format: "Nationwide campus circuit, zone rounds to a mall grand final",
    result: "921 teams across 266 campuses in Season 2",
    photo: "/images/works/kek/kek-4.jpg",
    alt: "Grand final of Kejohanan E-Sukan Kampus in a mall atrium, crowd lining the balconies",
  },
  tgr: {
    slug: "tgr",
    event: "Toyota Gazoo Racing eRacing",
    client: "Toyota Gazoo Racing",
    years: "2025",
    service: "PlayPod",
    format: "Sim-racing fan booth at Super GT Sepang, on Assetto Corsa",
    result: "Force-feedback rigs with the GR Yaris and GR Supra, three days trackside",
    photo: "/images/works/tgr/tgr-1.jpg",
    alt: "Visitors racing on a row of simulator rigs at the Toyota Gazoo Racing booth, Super GT Sepang 2025",
  },
  mcg: {
    slug: "mcg",
    event: "Malaysia Cyber Games",
    client: "KKMM, with Mineski",
    years: "2018",
    service: "PlaySuite",
    format: "FIFA tournament segment at PWTC, Kuala Lumpur",
    result: "Segment designed and run end to end: schedule, referees, tech",
    photo: "/images/works/mcg/mcg-1.jpg",
    alt: "Rows of PC stations with players competing at Malaysia Cyber Games 2018, PWTC",
  },
  gegaria: {
    slug: "gegaria",
    event: "Gegaria Fest",
    client: "Media Prima",
    years: "2018",
    service: "PlayPod + PlaySuite",
    format: "MyGameOn eSports Zone on a multi-city festival tour",
    result: "FIFA Online 3, Tekken 7 and Mario Kart tournaments, plus VR free-play",
    photo: "/images/works/gegaria/gegaria-4.jpg",
    alt: "The MyGameOn eSports Zone container at Gegaria Fest 2018 with the KITAMEN crew",
  },
  utopia: {
    slug: "utopia",
    event: "UTOPIA by unifi",
    client: "unifi (Telekom Malaysia)",
    years: "2019",
    service: "PlayLab",
    format: "First edition of unifi's grassroots esports initiative, at Level Up KL",
    result: "KITAMEN as event organiser and contractor",
    photo: "/images/works/utopia/utopia-5.jpg",
    alt: "Players competing on mobile at UTOPIA by unifi, Level Up KL 2019",
  },
};

/** /projects order: the homepage four first, then the rest. */
export const allMatches = ["ptptn", "kek", "tgr", "mcg", "gegaria", "utopia"].map((s) => matchCards[s]);
/** "Match 01" etc.: the position on /projects, so the number is the same on the card and the case page. */
export const matchNumber = (slug: string) => String(allMatches.findIndex((m) => m.slug === slug) + 1).padStart(2, "0");

/** Homepage order: the featured match first, then three. */
export const homeMatches = ["ptptn", "kek", "tgr", "mcg"].map((s) => matchCards[s]);
