// Builds the hero backdrop photo set (owner round 2 #1): small, pre-graded greyscale crops of
// real event photos from the works gallery. The hero shows them faint, pixelated and dithered
// (src/components/hero/hero-backdrop.ts), so 640×360 is plenty.
//
//   node scripts/make-hero-bg.mjs
//
// To change the set: edit SOURCES here and HERO_PHOTOS in src/components/hero/hero-photos.ts.
import sharp from "sharp";
import { mkdir } from "node:fs/promises";

const SOURCES = [
  ["kek-arena", "public/images/works/kek/kek-4.jpg"], // Kejohanan E-Sukan Kampus: mall arena, crowd
  ["mcg-hall", "public/images/works/mcg/mcg-1.jpg"], // Malaysia Cyber Games: rows of stations
  ["kek-players", "public/images/works/kek/kek-5.jpg"], // players celebrating at the stage
  ["tgr-rigs", "public/images/works/tgr/tgr-1.jpg"], // Toyota Gazoo Racing: sim rigs
];

await mkdir("public/images/hero-bg", { recursive: true });
for (const [name, src] of SOURCES) {
  const out = `public/images/hero-bg/${name}.webp`;
  const info = await sharp(src)
    .resize(640, 360, { fit: "cover", position: "centre" })
    .greyscale()
    .normalise()
    .webp({ quality: 60 })
    .toFile(out);
  console.log(out, `${(info.size / 1024).toFixed(1)} KB`);
}
