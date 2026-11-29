// node montage.mjs out.png cols cellW file1 file2 ...


import sharp from "sharp";
const [out, cols, cellW, ...files] = process.argv.slice(2);
const W = +cellW, C = +cols;
const imgs = await Promise.all(files.map(async (f) => { const b = await sharp(f).resize({ width: W }).png().toBuffer(); const m = await sharp(b).metadata(); return { b, h: m.height }; }));
const rows = []; for (let i = 0; i < imgs.length; i += C) rows.push(imgs.slice(i, i + C));
const G = 8; let y = 0; const comp = [];
for (const r of rows) { const rh = Math.max(...r.map((i) => i.h)); r.forEach((im, k) => comp.push({ input: im.b, left: k * (W + G), top: y })); y += rh + G; }
await sharp({ create: { width: C * (W + G) - G, height: y - G, channels: 3, background: "#444" } }).composite(comp).png().toFile(out);
