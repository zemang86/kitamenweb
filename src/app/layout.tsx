import type { Metadata } from "next";
import { JetBrains_Mono, Poppins, Archivo } from "next/font/google";
import { GoogleAnalytics } from "@next/third-parties/google";
import { site } from "@/lib/site";
import "./globals.css";

const gaId = process.env.NEXT_PUBLIC_GA_ID;

const jetbrainsMono = JetBrains_Mono({
  variable: "--font-jetbrains",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
});

const poppins = Poppins({
  variable: "--font-poppins",
  subsets: ["latin"],
  weight: ["300", "400", "500", "600"],
});

// Display face: Archivo variable with the width axis (expanded, 125%) — matches the wide wordmark.
const archivo = Archivo({
  variable: "--font-display",
  subsets: ["latin"],
  weight: "variable",
  axes: ["wdth"],
});

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title: {
    default: "KITAMEN — Boutique Esports Agency",
    template: "%s — KITAMEN",
  },
  description: site.description,
  openGraph: {
    type: "website",
    siteName: site.name,
    title: "KITAMEN — Boutique Esports Agency",
    description: site.description,
    url: site.url,
    locale: "en_MY",
  },
  twitter: {
    card: "summary_large_image",
    title: "KITAMEN — Boutique Esports Agency",
    description: site.description,
  },
  icons: {
    icon: "/logo/android-chrome-192x192.png",
    shortcut: "/logo/android-chrome-192x192.png",
    apple: "/logo/android-chrome-192x192.png",
  },
};

// Decides BEFORE first paint whether to play the boot sequence (first page of the session,
// full-capable devices only). Mirrors the LITE rules in src/lib/experience.ts. 2.5 s failsafe.
const bootScript = `try{var d=document.documentElement,q=location.search,c=navigator.connection;
if(!sessionStorage.getItem('km-boot')&&!/[?&]lite=1/.test(q)&&localStorage.getItem('km-mode')!=='lite'
&&!matchMedia('(prefers-reduced-motion: reduce)').matches&&!(c&&(c.saveData||/2g|^3g/.test(c.effectiveType||'')))
&&!(navigator.deviceMemory&&navigator.deviceMemory<4)){d.setAttribute('data-boot','');sessionStorage.setItem('km-boot','1');
setTimeout(function(){d.removeAttribute('data-boot')},2500)}}catch(e){}`;

const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": `${site.url}/#organization`,
      name: site.name,
      url: site.url,
      logo: `${site.url}/logo/android-chrome-192x192.png`,
      description: site.description,
      email: site.email,
      telephone: site.phone,
      foundingDate: site.foundingDate,
      areaServed: "MY",
      address: {
        "@type": "PostalAddress",
        streetAddress: site.address.street,
        addressLocality: site.address.locality,
        postalCode: site.address.postalCode,
        addressRegion: site.address.region,
        addressCountry: site.address.country,
      },
      contactPoint: {
        "@type": "ContactPoint",
        contactType: "sales",
        telephone: site.phone,
        email: site.email,
        availableLanguage: ["en", "ms"],
      },
      sameAs: ["https://kitamen.my/", ...site.social.map((s) => s.href)],
    },
    {
      "@type": "WebSite",
      "@id": `${site.url}/#website`,
      url: site.url,
      name: site.name,
      description: site.description,
      publisher: { "@id": `${site.url}/#organization` },
      inLanguage: "en-MY",
    },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${jetbrainsMono.variable} ${poppins.variable} ${archivo.variable} antialiased`}
      suppressHydrationWarning
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: bootScript }} />
      </head>
      <body className="bg-[#0a0a0b] text-white">
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
        {children}
      </body>
      {gaId ? <GoogleAnalytics gaId={gaId} /> : null}
    </html>
  );
}
