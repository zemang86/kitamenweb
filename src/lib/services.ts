// B2B service pages (/services, /services/[slug]).
//
// Every claim here is sourced in docs/revamp-2026/service-facts.md (2026-11-29).
// House rules for this file:
//  - Only the PS5 PlayPod carries a price. Every other service is "quoted per brief".
//  - No client-specific numbers (reach, views, headcounts) until the client approves;
//    named events + KITAMEN-level facts only.
//  - Never: "RM2M", "national" in "220+ events", "Playmaster", deck placeholder stats,
//    testimonials (none exist yet).

const KB = "https://kitamen.my";

export type ServiceFAQ = { q: string; a: string };
export type ServiceStep = { title: string; body: string };
export type ServiceProof = { value: string; label: string; context: string };
export type ServiceImage = { src: string; alt: string; width: number; height: number; caption?: string };

export type ServiceDef = {
  slug: string;
  /** Display name (cards, breadcrumb, schema name). */
  name: string;
  /** Existing product name, shown as "Delivered as …". */
  brand?: string;
  serviceType: string;
  h1: string;
  /** Answer-first opening paragraph; also the Service schema description. */
  intro: string;
  cardSummary: string;
  metaTitle: string;
  metaDescription: string;
  audiences: string[];
  included: string[];
  process: ServiceStep[];
  proof: ServiceProof[];
  /** Slugs from src/lib/works.ts + a one-line note on the relevance. */
  caseStudies: { slug: string; note: string }[];
  faqs: ServiceFAQ[];
  reading: { title: string; href: string }[];
  whatsappText: string;
};

const EVENTS_PROOF: ServiceProof = {
  value: "220+",
  label: "Esports events run",
  context: "Since 2015, logged event by event",
};

export const services: ServiceDef[] = [
  {
    slug: "esports-tournament-organiser",
    name: "Esports Tournament Organising & Production",
    brand: "PlaySuite",
    serviceType: "Esports tournament organisation",
    h1: "Esports tournament organiser in Malaysia",
    intro:
      "KITAMEN plans, runs and broadcasts esports tournaments end to end: format and rules, registration, referees, venue or online lobbies, livestream and prizes. We work for government agencies, universities, corporates and brands across Malaysia from our base in Shah Alam, Selangor.",
    cardSummary:
      "Online cups, campus leagues and live finals, run end to end — format, registration, referees, broadcast and prizes.",
    metaTitle: "Esports Tournament Organiser in Malaysia",
    metaDescription:
      "KITAMEN organises esports tournaments in Malaysia end to end: rules, registration, referees, venues or online lobbies, livestream and prizes. Since 2015.",
    audiences: [
      "Government agencies",
      "Universities & campuses",
      "Schools",
      "Corporates & financial institutions",
      "Brands",
    ],
    included: [
      "Tournament design, format and rulebook",
      "Registration, seeding, check-in and disputes",
      "Referees, admins and casters",
      "Venue, stage, network and power — or online lobbies",
      "Device parity and anti-cheat for competitive integrity",
      "Broadcast and livestream with bilingual Malay/English casting",
      "Graphics, overlays, replays and highlights",
      "Publisher licensing and approvals where the title needs them",
      "Prize fulfilment and digital e-certificates",
      "Post-event report with reach, views and video links",
    ],
    process: [
      {
        title: "Brief and format",
        body: "We set the goal, game, audience and scale, then choose online, on-site or hybrid. A live LAN final typically needs four to eight weeks; an online cup can come together faster.",
      },
      {
        title: "Rules, registration and licensing",
        body: "We publish the rulebook, open registration, and verify and check in every team. Where a title needs it, we handle the publisher licence or approvals.",
      },
      {
        title: "Staffed to our Game Official Standards",
        body: "Every event is staffed to KITAMEN's Game Official Standards: 13 defined roles in 5 groups, from Head of Game Officials and Game Marshal (the referee) to Broadcast Producer, each with minimum experience requirements.",
      },
      {
        title: "Qualifiers to finals, live",
        body: "Online qualifiers feed a live or online grand final, refereed by Game Marshals and Game Observers and broadcast with casters, graphics and replays.",
      },
      {
        title: "Prizes, certificates and the report",
        body: "Winners are paid, participants receive e-certificates, and you get a post-event report covering participation, reach, video views and links to every stream.",
      },
    ],
    proof: [
      EVENTS_PROOF,
      {
        value: "4",
        label: "Consecutive PTPTN Esports Challenge editions",
        context: "2023–2026",
      },
      {
        value: "13",
        label: "Official roles in our Game Official Standards",
        context: "Referees, observers, clerks, broadcast crew",
      },
    ],
    caseStudies: [
      {
        slug: "ptptn",
        note: "A government agency tournament we have run every year since 2023, tied to a national savings campaign.",
      },
      {
        slug: "kek",
        note: "A campus esports circuit co-organised with Media Prima's MyGameOn.",
      },
    ],
    faqs: [
      {
        q: "What does an esports tournament organiser do?",
        a: "An organiser runs the whole competition: format and rules, registration and check-in, referees, the venue or online lobby, the broadcast and casting, prizes, and a post-event report. KITAMEN staffs this to its own Game Official Standards, which define 13 official roles from Head of Game Officials to Game Marshal and Broadcast Producer.",
      },
      {
        q: "Can KITAMEN run a tournament online, on-site or both?",
        a: "Yes. We run fully online tournaments, live on-site finals, and hybrids. The PTPTN Esports Challenge 2026, for example, ran online qualifiers followed by live finals in Shah Alam.",
      },
      {
        q: "How much does it cost to run an esports tournament?",
        a: "It is quoted per brief, because cost scales with format. The main drivers are venue and stage, hardware and network, broadcast and casters, officiating and the prize pool; online cups cost the least. KITAMEN can scope a tournament to a fixed budget and quote it upfront.",
      },
      {
        q: "How far ahead should we start planning?",
        a: "For a live on-site final, allow four to eight weeks for venue, hardware, broadcast and registration. An online community cup can come together faster.",
      },
      {
        q: "Who referees the matches, and how are disputes handled?",
        a: "A Game Marshal referees each match, supported by Game Observers who report breaches and technical issues. A Clerk of Game logs incident reports, and the Head of Game Officials has overall responsibility for decisions.",
      },
      {
        q: "Has KITAMEN run tournaments for government agencies?",
        a: "Yes. KITAMEN has run the PTPTN Esports Challenge for four consecutive editions since 2023, and was a strategic partner on the Ministry of Higher Education's Varsity Esports Uni-League in 2021.",
      },
    ],
    reading: [
      { title: "How to organise an esports tournament in Malaysia (2026)", href: `${KB}/2026/06/18/how-to-organize-esports-tournament-malaysia-2026/` },
      { title: "How much does it cost to run an esports tournament in Malaysia?", href: `${KB}/2026/06/18/cost-to-run-esports-tournament-malaysia-2026/` },
      { title: "Mobile Legends tournament organiser in Malaysia", href: `${KB}/2026/06/18/mobile-legends-tournament-organizer-malaysia-2026/` },
      { title: "University & campus esports tournaments in Malaysia", href: `${KB}/2026/06/18/university-campus-esports-tournaments-malaysia-2026/` },
      { title: "Case study: KITAMEN x PTPTN", href: `${KB}/2026/06/18/case-study-ptptn-mobile-legends-esports-challenge/` },
    ],
    whatsappText:
      "Hi KITAMEN! We'd like a quote for an esports tournament. Game: ___ Date: ___ Online/on-site: ___ Expected teams: ___",
  },
  {
    slug: "esports-brand-activations",
    name: "Esports Brand Activations",
    brand: "PlayLab",
    serviceType: "Esports brand activation and marketing",
    h1: "Esports brand activations in Malaysia",
    intro:
      "KITAMEN designs and runs branded gaming experiences: mall and campus activations, festival esports zones, product-launch tournaments and co-created esports programmes. We work for brands, media partners and government campaigns across Malaysia, from concept and approvals to the live event and the results report.",
    cardSummary:
      "Mall and campus activations, launch tournaments and festival esports zones, built around your brand goal and reported against it.",
    metaTitle: "Esports Brand Activations in Malaysia",
    metaDescription:
      "Esports brand activations in Malaysia: mall tournaments, launch events, festival zones and campus circuits, from concept to results report. KITAMEN, since 2015.",
    audiences: [
      "Consumer & tech brands",
      "Telcos",
      "Media groups",
      "Malls & property",
      "Automotive",
      "Government campaigns",
    ],
    included: [
      "Concept, format and production design",
      "Key art and a full creative pack (posters, covers, livestream layouts)",
      "Open tournaments, free-play stations, sim racing and VR zones",
      "A casted main stage with hosts and shoutcasters",
      "Sponsor integration throughout",
      "Game-publisher approvals and licensing",
      "Queue, crowd and leaderboard management",
      "Livestream and social content across major platforms",
      "Results report against the goals set at the brief",
    ],
    process: [
      {
        title: "Brief",
        body: "Share your brand goal, audience, locations and budget, and we propose a format.",
      },
      {
        title: "Concept and creative",
        body: "We pick the format — mall tournament, launch tournament, festival zone, campus circuit or sim/VR zone — and build the key art and creative pack.",
      },
      {
        title: "Approvals and partners",
        body: "We secure game-publisher approvals, venue or mall terms, and sponsor deliverables.",
      },
      {
        title: "Build and run",
        body: "We deliver the stations, stage and casters, and run the queue and crowd on the day.",
      },
      {
        title: "Amplify",
        body: "We livestream and publish content across Facebook, Instagram, TikTok, YouTube and Twitch.",
      },
      {
        title: "Report",
        body: "You get results against the goal: participants, footfall where it is counted, and reach, engagement and video views per platform.",
      },
    ],
    proof: [
      EVENTS_PROOF,
      {
        value: "5",
        label: "Activation formats delivered",
        context: "Mall, product launch, festival, campus circuit, sim booth",
      },
      {
        value: "5",
        label: "Platforms reported per event",
        context: "Facebook, Instagram, TikTok, YouTube, Twitch",
      },
    ],
    caseStudies: [
      {
        slug: "utopia",
        note: "Event organiser and contractor for unifi's UTOPIA gaming event.",
      },
      {
        slug: "gegaria",
        note: "A multi-city festival esports zone with tournaments and free-to-try VR for Media Prima.",
      },
      {
        slug: "tgr",
        note: "A sim racing booth for Toyota Gazoo Racing at Super GT Sepang.",
      },
    ],
    faqs: [
      {
        q: "What is an esports brand activation?",
        a: "It is a branded event built around gaming — an open tournament, free-play stations, sim racing or VR, or a casted stage — designed to draw a young crowd, hold their attention and produce shareable content. KITAMEN designs and runs these from concept to the results report.",
      },
      {
        q: "What activation formats has KITAMEN delivered?",
        a: "Mall tournaments (Datum Cup at Datum Jelatek), a product-launch tournament with an esports talk (Rhinoshield, 2024), a multi-city festival esports zone (Gegaria Fest, 2018), a nationwide campus circuit (Kejohanan E-Sukan Kampus, 2019) and a sim racing booth (Toyota Gazoo Racing, Super GT Sepang 2025).",
      },
      {
        q: "How do you measure whether an activation worked?",
        a: "We agree the goal at the brief and report against it: participants, footfall where it is counted, and reach, engagement and video views for each platform — Facebook, Instagram, TikTok, YouTube and Twitch.",
      },
      {
        q: "Can you handle the game publisher side?",
        a: "Yes. Our events have included publisher licensing and approvals: KRAFTON and TikTok licensing for the 2023 PTPTN tournament, Tencent registration and creative approvals for the 2024 Rhinoshield tournament, and in-game prizes from Moonton for PTPTN 2026.",
      },
      {
        q: "How much does an esports activation cost?",
        a: "It is quoted per project. The biggest levers are footprint and equipment, duration and number of cities, prize pool, talent and broadcast level. Our advice is to spend on the experience that pulls a crowd rather than on prize size.",
      },
    ],
    reading: [
      { title: "Esports roadshow and brand activation partner in Malaysia", href: `${KB}/2026/06/20/esports-roadshow-brand-activation-partner-malaysia/` },
      { title: "Esports mall activations in Malaysia (2026)", href: `${KB}/2026/06/20/esports-mall-activations-malaysia-2026/` },
      { title: "How much does an esports brand activation cost in Malaysia?", href: `${KB}/2026/06/20/esports-brand-activation-cost-malaysia-2026/` },
      { title: "How to pitch an esports sponsorship proposal to a Malaysian brand", href: `${KB}/2026/11/21/esports-sponsorship-proposal-malaysia-2026/` },
    ],
    whatsappText:
      "Hi KITAMEN! We're planning an esports brand activation. Brand: ___ Location(s): ___ Date: ___ Goal: ___",
  },
  {
    slug: "esports-broadcast-production",
    name: "Esports Broadcast & Livestream Production",
    serviceType: "Esports broadcast and livestream production",
    h1: "Esports broadcast & livestream production in Malaysia",
    intro:
      "KITAMEN produces live broadcasts and livestreams of esports tournaments, sports matches and brand shows: camera and in-game observer feeds, vision mixing, bilingual Malay/English casting, graphics, replays, multi-platform streaming and highlights. Bundle it with a KITAMEN event, or add it to an event you already run.",
    cardSummary:
      "Observer feeds, vision mixing, bilingual casting, graphics and multi-platform streaming — for our events or yours.",
    metaTitle: "Esports Broadcast & Livestream Production",
    metaDescription:
      "Esports and sports livestream production in Malaysia: observers, vision mixing, Malay/English casting, graphics, replays and multi-platform streams. KITAMEN.",
    audiences: [
      "Tournament organisers",
      "Media partners",
      "Government agencies",
      "Universities",
      "Corporates",
      "Sports clubs & leagues",
    ],
    included: [
      "vMix/OBS switching and a technical director",
      "Replay and highlight operator",
      "Graphic and overlay design and operation",
      "Camera operation (tripod, gimbal, PTZ)",
      "Audio: mixer, wireless mics, IFB",
      "Crew comms: headsets, tally, cues",
      "Caster and host integration with run-downs",
      "Remote guests over NDI, RTMP or SRT",
      "Recording, VODs and social clips",
      "Sponsor lower-thirds and bumpers",
      "Post-event KPI and delivery report",
    ],
    process: [
      {
        title: "Pre-production",
        body: "Site check, run-of-show scripting, crew and talent confirmation, and the graphics package.",
      },
      {
        title: "Setup",
        body: "Camera positions, white balance, audio checks, network and power, then a full transmission check of every source.",
      },
      {
        title: "Live",
        body: "Director calls, sponsor reads and replay cues, with a Broadcast Observer on the in-game feed and stream monitoring feeding back to the producer.",
      },
      {
        title: "Wrap",
        body: "Backups, highlights, and a KPI and delivery report with stream time, peak viewers, reach and VOD links per platform.",
      },
    ],
    proof: [
      EVENTS_PROOF,
      {
        value: "5",
        label: "Platforms streamed at once",
        context: "Level Up KL Free Fire, 2021",
      },
      {
        value: "BM + EN",
        label: "Bilingual casting",
        context: "Malay and English commentary to widen reach",
      },
    ],
    caseStudies: [
      {
        slug: "kek",
        note: "A season of campus livestreams co-produced with Media Prima Digital.",
      },
      {
        slug: "ptptn",
        note: "Tournament broadcasts for a government agency, every edition since 2023.",
      },
    ],
    faqs: [
      {
        q: "What does esports live production include?",
        a: "Camera and in-game observer feeds, a live vision mix, commentary, on-screen graphics and scorebugs, replays and highlights, and a stable stream to your chosen platforms. KITAMEN also records the show and delivers VODs, social clips and a post-event delivery report.",
      },
      {
        q: "Can KITAMEN stream a tournament we are already running?",
        a: "Yes. We can plug broadcast and production into an event you organise, handling observers, casting, graphics and streaming.",
      },
      {
        q: "Do you provide casters in Malay and English?",
        a: "Yes. We supply hosts and shoutcasters and integrate them into the broadcast, with bilingual Malay and English casting to widen reach.",
      },
      {
        q: "Which platforms can you stream to?",
        a: "Any platform your audience uses, each with its own stable encode. Our 2021 Level Up KL Free Fire broadcast for MDEC went out on Facebook, Instagram, TikTok, YouTube and Twitch, with results reported per platform.",
      },
      {
        q: "Do you broadcast traditional sports as well as esports?",
        a: "Yes. Our broadcast service covers sports matches as well as esports, and our crew training is built around football camera plans.",
      },
      {
        q: "How much does broadcast production cost?",
        a: "It is quoted per brief, based on camera count, audio complexity, graphics scope, talent, venue access and show length.",
      },
    ],
    reading: [
      { title: "Esports broadcast & live production in Malaysia (2026)", href: `${KB}/2026/06/18/esports-broadcast-live-production-malaysia-2026/` },
      { title: "How to run a brand launch livestream in Malaysia", href: `${KB}/2026/11/20/brand-launch-livestream-malaysia-2026/` },
      { title: "The broadcast producer in Malaysian esports", href: `${KB}/2025/08/31/broadcast-producer-in-malaysian-esports-2025-the-orchestrators-behind-the-screen/` },
      { title: "Malaysian esports casters and emcees: the talent directory", href: `${KB}/2026/06/27/malaysian-esports-casters-emcees-2026/` },
    ],
    whatsappText:
      "Hi KITAMEN! We need livestream/broadcast production. Event: ___ Date: ___ Venue: ___ Platforms: ___",
  },
  {
    slug: "event-gaming-setups",
    name: "Event Gaming Setups: Consoles, Racing Sims & VR",
    brand: "PlayPod",
    serviceType: "Gaming equipment setup for events",
    h1: "Gaming setups for events: consoles, racing sims & VR",
    intro:
      "KITAMEN supplies ready-to-play gaming stations for events — PS5 and other consoles, force-feedback racing simulators, VR headsets and gaming PCs — delivered, set up, staffed and collected by our own team, for corporate days, brand activations, campuses and exhibitions across Malaysia.",
    cardSummary:
      "PS5 stations, racing sims, VR and gaming PCs for events — delivered, set up, staffed and collected by our team.",
    metaTitle: "Event Gaming Setups: Consoles, Sims & VR",
    metaDescription:
      "PS5, racing simulator, VR and gaming PC setups for corporate events and activations in Malaysia, delivered and staffed by KITAMEN. PS5 PlayPod from RM800/day.",
    audiences: [
      "Corporate family days & team-building",
      "Brand activations",
      "Automotive & consumer brands",
      "Campuses & tournaments",
      "Exhibitions & festivals",
    ],
    included: [
      "PS5 PlayPod: console, 2 controllers and selected games — from RM800/day",
      "PS5 with a 4K TV (40–43 inch) — from RM1,500/day",
      "Racing simulators: cockpit, force-feedback wheel, pedals, optional shifter, large or triple screens",
      "Linked multi-rig racing with a shared leaderboard",
      "VR: HTC Vive, Oculus Quest and PlayStation VR with curated content",
      "Tournament-grade gaming PCs, peripherals and networking",
      "Branded rigs, screens and leaderboards, with optional lead capture",
      "Delivery, setup, calibration, on-site staff and collection",
    ],
    process: [
      {
        title: "Brief on WhatsApp",
        body: "Send the date, venue, event type and number of guests or stations.",
      },
      {
        title: "Recommend and quote",
        body: "We propose a package and quote it, with payment and deposit terms stated in the quote.",
      },
      {
        title: "Deliver, build and test",
        body: "Our team delivers and sets up on site. Racing sims arrive tested, calibrated and ready to drive.",
      },
      {
        title: "Run it on the day",
        body: "Staff onboard guests and run the queue, the leaderboard and any race-offs.",
      },
      {
        title: "Collect",
        body: "We pack down and collect everything after your event.",
      },
    ],
    proof: [
      {
        value: "RM800",
        label: "PS5 PlayPod per day, from",
        context: "From RM1,500/day with a 4K TV",
      },
      {
        value: "Fanatec + Logitech",
        label: "Racing sim fleet",
        context: "Force-feedback wheels, delivered calibrated",
      },
      EVENTS_PROOF,
    ],
    caseStudies: [
      {
        slug: "tgr",
        note: "Force-feedback sim rigs running GR Yaris and GR Supra over three days at Super GT Sepang.",
      },
      {
        slug: "gegaria",
        note: "Free-to-try VR, console and PC stations in a festival esports zone.",
      },
    ],
    faqs: [
      {
        q: "How much does a PS5 PlayPod cost for an event?",
        a: "From RM800 per day for a PlayStation 5, two controllers and selected games, or from RM1,500 per day with a 4K TV (40–43 inch). Custom PlayPods with VR, racing simulators or multi-screen setups are quoted per event, and final quotes depend on duration, location and add-ons.",
      },
      {
        q: "What is included in a racing simulator setup?",
        a: "A racing cockpit and seat, a force-feedback wheel, pedals and an optional shifter, with a large display or triple screens running a title such as Gran Turismo 7. Delivery, setup and calibration are included, and our rigs use Fanatec and Logitech wheels. Pricing is quoted per event.",
      },
      {
        q: "Which VR headsets do you supply?",
        a: "Our rental list includes the HTC Vive, Oculus Quest and PlayStation VR, set up with curated content, a supervised play area and staff to onboard guests. Availability is confirmed for your date.",
      },
      {
        q: "Do you set up and staff the stations?",
        a: "Yes. We deliver, set up and test everything on site, can staff queues, leaderboards and race-offs during the event, and collect the equipment afterwards.",
      },
      {
        q: "Can the setup carry our branding?",
        a: "Yes. Rigs, screens and leaderboards can carry your branding, and a sim leaderboard can double as lead capture for a prize draw.",
      },
      {
        q: "Where do you deliver, and how far ahead should we book?",
        a: "We deliver across Malaysia through our network. For a PS5 booking, allow 24 to 48 hours, and more for weekends and festive periods.",
      },
    ],
    reading: [
      { title: "PS5 rental Malaysia: from RM800 a day", href: `${KB}/2025/07/30/playpod-ps5-rental-malaysia-2025/` },
      { title: "Racing simulator rental in Malaysia (2026)", href: `${KB}/2026/06/18/racing-simulator-rental-malaysia-2026/` },
      { title: "Racing simulator rental for corporate events & brand activations", href: `${KB}/2026/06/18/racing-simulator-rental-corporate-events-malaysia-2026/` },
      { title: "VR rental Malaysia for events (2026)", href: `${KB}/2026/06/20/vr-rental-malaysia-events-2026/` },
      { title: "Case study: KITAMEN x Toyota Gazoo Racing", href: `${KB}/2026/06/18/case-study-toyota-gazoo-racing-sim-racing-super-gt-sepang-2026/` },
    ],
    whatsappText:
      "Hi KITAMEN! We'd like gaming setups for an event. Date: ___ Venue: ___ Stations (PS5/sim/VR): ___ Guests: ___",
  },
];

export const servicesHub = {
  h1: "Esports services in Malaysia",
  intro:
    "KITAMEN is an esports agency based in Shah Alam, Selangor, that has run 220+ esports events since 2015. We organise tournaments, design brand activations, produce broadcasts and supply gaming setups for events — for government agencies, universities, corporates and brands across Malaysia.",
  metaTitle: "Esports Services in Malaysia",
  metaDescription:
    "KITAMEN's esports services in Malaysia: tournament organising, brand activations, broadcast and livestream production, and gaming setups for events. Since 2015.",
  rentalsHref: `${KB}/2026/10/10/game-console-rental-malaysia-2026/`,
};

/** How each service reads in the site's own frame: the part of the homepage controller it maps to,
 *  and a short name for rails and breadcrumbs. UI labels, not claims. */
export const serviceFrame: Record<string, { part: string; short: string }> = {
  "esports-tournament-organiser": { part: "Sticks & buttons", short: "Tournaments" },
  "esports-brand-activations": { part: "Grips", short: "Activations" },
  "esports-broadcast-production": { part: "Triggers", short: "Broadcast" },
  "event-gaming-setups": { part: "The core", short: "Gaming setups" },
};

export function getService(slug: string): ServiceDef | undefined {
  return services.find((s) => s.slug === slug);
}
