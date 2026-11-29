// usage: node shot.mjs '<json>'  where json = {url, out, w, h, lite, sel?, y?, full?, wait?, css?, mobile?, clip?, steps?}
import { createRequire } from "module";
const require = createRequire(process.env.PLAYWRIGHT_DIR || "/Users/hazman/grim/grim-fc/node_modules/");
const { chromium } = require("playwright");
const jobs = JSON.parse(process.argv[2]);
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
for (const j of Array.isArray(jobs) ? jobs : [jobs]) {
  const ctx = await browser.newContext({ viewport: { width: j.w ?? 1440, height: j.h ?? 900 }, deviceScaleFactor: j.dpr ?? 1, isMobile: !!j.mobile, hasTouch: !!j.mobile, reducedMotion: j.reduced ? "reduce" : "no-preference" });
  await ctx.addInitScript(() => { try { sessionStorage.setItem("km-boot", "1"); } catch {} });
  const page = await ctx.newPage();
  const errs = [];
  page.on("console", (m) => m.type() === "error" && errs.push(m.text().slice(0, 200)));
  page.on("pageerror", (e) => errs.push("PAGEERROR " + String(e).slice(0, 200)));
  const u = new URL(j.url, "http://localhost:3000");
  if (j.lite !== undefined) u.searchParams.set("lite", j.lite ? "1" : "0");
  await page.goto(u.href, { waitUntil: "load" });
  await page.waitForTimeout(j.settle ?? 1500);
  if (j.css) await page.addStyleTag({ content: j.css });
  if (j.js) await page.evaluate(j.js);
  const shots = j.shots ?? [{ sel: j.sel, y: j.y, out: j.out, full: j.full, wait: j.wait, off: j.off }];
  for (const s of shots) {
    if (s.sel) await page.evaluate(([sel, off]) => { const el = document.querySelector(sel); if (el) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY + (off ?? -80)); }, [s.sel, s.off]);
    else if (s.y !== undefined) await page.evaluate((y) => window.scrollTo(0, y), s.y);
    if (s.js) await page.evaluate(s.js);
    await page.waitForTimeout(s.wait ?? 1200);
    await page.screenshot({ path: s.out, fullPage: !!s.full, clip: s.clip });
  }
  console.log((j.name ?? u.pathname + u.search), "errors:", errs.length ? errs : "none");
  await ctx.close();
}
await browser.close();
