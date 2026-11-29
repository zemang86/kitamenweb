import type { Metadata } from "next";
import { site } from "@/lib/site";

// Next merges metadata SHALLOWLY: a page that sets `openGraph` or `twitter`
// replaces the root object wholesale (siteName, locale, card, image all vanish).
// Every page builds its metadata through this helper so those base fields and a
// self-canonical are always present.
// See node_modules/next/dist/docs/01-app/03-api-reference/04-functions/generate-metadata.md#merging

const DEFAULT_IMAGE = { url: "/opengraph-image", width: 1200, height: 630 };

type PageMetaInput = {
  /** Page title; the root template appends " — KITAMEN" to <title>. */
  title: string;
  description: string;
  /** Path starting with "/" — becomes the canonical and og:url. */
  path: string;
  /** Absolute or root-relative image URL; defaults to the site OG card. */
  image?: string;
  imageAlt?: string;
  type?: "website" | "article";
};

export function pageMeta({
  title,
  description,
  path,
  image,
  imageAlt,
  type = "website",
}: PageMetaInput): Metadata {
  const socialTitle = `${title} — ${site.name}`;
  const img = image
    ? { url: image, alt: imageAlt ?? title }
    : { ...DEFAULT_IMAGE, alt: socialTitle };

  return {
    title,
    description,
    alternates: { canonical: path },
    openGraph: {
      type,
      siteName: site.name,
      locale: "en_MY",
      title: socialTitle,
      description,
      url: path,
      images: [img],
    },
    twitter: {
      card: "summary_large_image",
      title: socialTitle,
      description,
      images: [img.url],
    },
  };
}
