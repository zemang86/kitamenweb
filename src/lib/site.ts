export const site = {
  name: "KITAMEN",
  url: "https://home.kitamen.my",
  email: "hello@kitamen.my",
  phone: "+60122847011",
  foundingDate: "2015",
  address: {
    street: "7A, Jalan Kristal K7/K, Seksyen 7",
    locality: "Shah Alam",
    postalCode: "40000",
    region: "Selangor",
    country: "MY",
  },
  tagline: "Boutique Esports Agency",
  description:
    "KITAMEN is a boutique esports agency in Malaysia designing structured esports experiences through PlayPod (console & sim setups), PlaySuite (fully managed tournaments), and PlayLab (bespoke co-creations). Trusted by brands, agencies, and institutions seeking precision in play.",
  talkToUs: "https://wa.me/60122847011?text=Hi%20Kitamen!",
  nav: [
    { label: "Services", href: "/services" },
    { label: "Works", href: "/projects" },
    { label: "About", href: "/about" },
    { label: "Wiki", href: "/wiki" },
    { label: "Knowledgebase", href: "https://kitamen.my/blog/", external: true },
    { label: "Contact", href: "/contact" },
  ] as { label: string; href: string; external?: boolean }[],
  social: [
    { label: "Instagram", href: "https://instagram.com/kitamenofficial" },
    { label: "Facebook", href: "https://facebook.com/kitamen" },
    { label: "TikTok", href: "https://www.tiktok.com/@kitamen.my" },
    { label: "YouTube", href: "https://www.youtube.com/@Kitamen" },
  ],
};

export type TeamMember = { name: string; role: string };

export const team: TeamMember[] = [
  { name: "Hazman", role: "Co-Founder, CEO" },
  { name: "Moshi", role: "Co-Founder, CSO" },
  { name: "Riaz", role: "Chief Experience Officer" },
  { name: "Jani", role: "Chief Brand Officer" },
  { name: "Ziq", role: "Broadcast Lead" },
  { name: "Akmal", role: "Logistics Lead" },
  { name: "Midah", role: "Tournament Lead" },
  { name: "Fiona", role: "Media & Content Lead" },
];

export type Service = {
  title: string;
  features: string[];
};

export const services: Service[] = [
  {
    title: "The Kitamen PlayPod™",
    features: [
      "Modular & Mobile",
      "Plug-and-Play Ready",
      "Adaptive Layouts",
      "Brandable Surfaces",
      "Built for Engagement",
      "Low-Footprint, High-Impact",
    ],
  },
  {
    title: "The KITAMEN PlaySuite™",
    features: [
      "Competitive-Ready Infrastructure",
      "Pro-Level Hardware Setup",
      "Integrated Broadcasting Support",
      "Controlled Player Environment",
      "Data & Insights Engine",
      "Scalable Formats",
    ],
  },
  {
    title: "The KITAMEN PlayLab™",
    features: [
      "Collaborative Design Process",
      "Custom Experience Architecture",
      "Narrative-Driven Interactions",
      "Flexible Technology Stack",
      "Outcome-Oriented Execution",
      "Culturally Tuned Formats",
    ],
  },
];

