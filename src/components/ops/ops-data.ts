// Ops log data (DIRECTION.md §3 row 2; owner feedback 2026-11-29: "make it feel alive").
//
// EVERY line is a verified fact from docs/revamp-2026/service-facts.md, with its real date.
// The live feed is a labelled REPLAY: lines arrive "in progress" and settle to their real final
// state. Nothing here is live client data and no event is invented. The one red line is a
// protocol step from KITAMEN's Game Official Standards and says so; it is not a claimed incident.
// Owner rule: aggregates only (no client-confidential numbers), "KITAMEN" only.

export type Tone = "done" | "progress" | "alert";
export type Status = { label: string; tone: Tone };

export type OpsLine = {
  id: string;
  when: string;
  event: string;
  action: string;
  value: string;
  /** Final (real) state. Server HTML and LITE show this. */
  status: Status;
  /** Replay only: the state a line arrives in before it settles to `status`. */
  from?: Status;
  /** Spec callout (hover / focus / tap). */
  spec: [string, string][];
  source: string;
  note?: string;
  /** One of the best lines kept on mobile. */
  mobile?: boolean;
};

const progress = (label = "in progress"): Status => ({ label, tone: "progress" });
const done = (label = "done"): Status => ({ label, tone: "done" });

const FF21 = "Level Up KL Free Fire event report (2021)";
const UOC = "UOC Cup 2023 event report";
const PTPTN26 = "PTPTN 2026 e-certificate delivery report + event notes";

/** Fixed facts: always on top, never replayed. */
export const pinned: OpsLine[] = [
  {
    id: "events",
    when: "2015 →",
    event: "KITAMEN",
    action: "events logged",
    value: "220+",
    status: done("running"),
    spec: [
      ["Includes", "Tournaments, campus stops, zone qualifiers, activations"],
      ["Logged", "219 named events in the 2017–2024 event log"],
      ["Since then", "PTPTN 2024–26, Rhinoshield 2024, Toyota GR 2026"],
    ],
    source: "KITAMEN master event log + event reports",
    mobile: true,
  },
  {
    id: "ptptn-run",
    when: "2023–26",
    event: "PTPTN Esports Challenge",
    action: "consecutive editions",
    value: "4",
    status: done(),
    spec: [
      ["Titles", "PUBG Mobile (2023), MLBB (2024–26)"],
      ["2023", "71 teams · 284 players · Blue Atrium, Sunway Pyramid"],
      ["2026", "64 teams · 360 players"],
    ],
    source: "Event reports 2023 and 2026; internal notes 2024–25",
    mobile: true,
  },
  {
    id: "gos",
    when: "2022",
    event: "Game Official Standards",
    action: "official roles",
    value: "13 roles · 5 groups",
    status: done("standard"),
    spec: [
      ["Groups", "Management · Game Control · Game Tournament · Non-Tournament · Broadcasting Support"],
      ["Referee", "Game Marshal, minimum 3 events' experience"],
      ["Lead", "Head of Game Officials, minimum 3 years' experience"],
    ],
    source: "KITAMEN Game Official Standards, 2022 R0",
  },
];

/** Replayed in this order, on a loop. The first six are what FULL mode shows before the feed starts. */
export const replay: OpsLine[] = [
  {
    id: "ff21-reg",
    when: "2021-11",
    event: "Level Up KL Free Fire",
    action: "registration closed",
    value: "144 teams · 576 players",
    from: progress("checking in"),
    status: done(),
    spec: [
      ["Title", "Free Fire"],
      ["Format", "Online · 3 sessions of 48 teams"],
      ["For", "MDEC / MyDCF"],
      ["Prize pool", "RM5,000"],
    ],
    source: FF21,
    mobile: true,
  },
  {
    id: "ff21-quals",
    when: "2021-11",
    event: "Level Up KL Free Fire",
    action: "qualifiers",
    value: "144 → 24 teams",
    from: progress(),
    status: done(),
    spec: [
      ["Round 1", "Groups of 12, top 2 per group advance"],
      ["Round 2", "24 teams, top 6 per group advance"],
      ["Grand final", "6 matches, highest points wins"],
    ],
    source: FF21,
  },
  {
    id: "ptptn23-licence",
    when: "2023",
    event: "PTPTN Esports Challenge",
    action: "publisher licence",
    value: "KRAFTON · TikTok",
    from: progress("pending"),
    status: done("approved"),
    spec: [
      ["Title", "PUBG Mobile"],
      ["Scale", "71 teams · 284 players"],
      ["Venue", "Blue Atrium, Sunway Pyramid"],
      ["Prize pool", "RM13,000"],
    ],
    source: "PTPTN Esports Challenge 2023 event report",
  },
  {
    id: "uoc-checkin",
    when: "2023-10",
    event: "UOC Cup · University of Cyberjaya",
    action: "teams checked in",
    value: "68 teams · 340 players",
    from: progress("checking in"),
    status: done(),
    spec: [
      ["Title", "Mobile Legends: Bang Bang"],
      ["Venue", "Grand Hall, University of Cyberjaya"],
      ["Prize pool", "RM10,000"],
    ],
    source: UOC,
    mobile: true,
  },
  {
    id: "ff21-broadcast",
    when: "2021-11",
    event: "Level Up KL Free Fire",
    action: "broadcast",
    value: "FB · IG · TikTok · YT · Twitch",
    from: progress("encoding"),
    status: done("streamed"),
    spec: [
      ["Platforms", "5, with results reported per platform"],
      ["Video views", "11,683"],
      ["Reach", "164,715"],
      ["Longest", "4h41m on Facebook"],
    ],
    source: FF21,
  },
  {
    id: "uniliga",
    when: "2021-12",
    event: "Varsity Esports Uni-League",
    action: "titles run",
    value: "5 titles · 559 players",
    from: progress(),
    status: done(),
    spec: [
      ["Organiser", "Ministry of Higher Education, with MASISWA and MASKOM"],
      ["KITAMEN", "Strategic partner"],
      ["Prize pool", "RM26,700"],
      ["Video views", "230,525 · reach 528,388"],
    ],
    source: "Uni-League 2021 event report; press: Berita Harian, Harian Metro, Kosmo",
    mobile: true,
  },
  {
    id: "ptptn26-seed",
    when: "2026-09",
    event: "PTPTN Esports Challenge",
    action: "teams seeded",
    value: "64 teams · 360 players",
    from: progress("seeding"),
    status: done(),
    spec: [
      ["Title", "Mobile Legends: Bang Bang"],
      ["Edition", "4th consecutive with KITAMEN"],
      ["Prize pool", "RM16,250 + 30,000 Diamonds (Moonton)"],
    ],
    source: PTPTN26,
    mobile: true,
  },
  {
    id: "gos-incident",
    when: "protocol",
    event: "Game Official Standards",
    action: "incident desk",
    value: "Observer → Clerk → Head",
    from: { label: "review", tone: "alert" },
    status: done("ruled"),
    spec: [
      ["Report", "Game Observers flag breaches and technical issues"],
      ["Log", "The Clerk of Game records the incident report"],
      ["Ruling", "The Head of Game Officials decides"],
    ],
    source: "KITAMEN Game Official Standards, 2022 R0",
    note: "A protocol step, shown so you can see how issues are handled. Not a specific incident.",
  },
  {
    id: "ptptn26-certs",
    when: "2026-09",
    event: "PTPTN Esports Challenge",
    action: "e-certificates issued",
    value: "352 / 360",
    from: progress("sending"),
    status: done(),
    spec: [
      ["Delivered", "97.8% of participants"],
      ["Format", "Digital e-certificates"],
    ],
    source: PTPTN26,
  },
  {
    id: "uoc-report",
    when: "2023-10",
    event: "UOC Cup · University of Cyberjaya",
    action: "post-event report",
    value: "99,272 video views",
    from: progress("compiling"),
    status: done("filed"),
    spec: [
      ["Reach", "776,873"],
      ["VODs", "3 on YouTube"],
      ["Contents", "Reach, video views, engagement, VOD links"],
    ],
    source: UOC,
  },
];

/** How many replay lines FULL mode keeps on screen. */
export const WINDOW = { desktop: 6, mobile: 4 };
