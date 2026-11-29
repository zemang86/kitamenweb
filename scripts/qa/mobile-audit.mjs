import { createRequire } from "module";
const require = createRequire(process.env.PLAYWRIGHT_DIR || "/Users/hazman/grim/grim-fc/node_modules/");
const { chromium } = require("playwright");
const PORT = process.argv[2] || "3100";
const TAG = process.argv[3] || "before";
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const measure = () => {
  const vh = innerHeight;
  const secs = [["hero", "main > section:first-of-type"], ["ticker", ".ticker"], ["ops log", ".ops-log"], ["controller", ".deconstruct"], ["anatomy", ".anatomy"], ["score bugs", '[aria-label="KITAMEN in numbers"]'], ["selected work", "#selected-work"], ["knowledge hub", "#knowledge-hub"], ["enquiry", '[data-stinger^="05"]'], ["footer", "footer"]];
  const heights = secs.map(([n, sel]) => { let el = document.querySelector(sel); if (el && !["SECTION", "FOOTER"].includes(el.tagName)) el = el.closest("section") || el; return el ? `${n} ${(el.getBoundingClientRect().height / vh).toFixed(2)}` : `${n} ?`; });
  const small = new Map();
  const walker = document.createTreeWalker(document.querySelector("main").parentElement, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const t = n.textContent.trim(); if (t.length < 2) continue;
    const el = n.parentElement; const cs = getComputedStyle(el); if (cs.visibility === "hidden" || cs.display === "none" || !el.getClientRects().length || el.closest("[aria-hidden=true], svg, .sr-only")) continue;
    const fs = parseFloat(cs.fontSize); if (fs < 12) { const k = `${fs}px .${(el.className || "").toString().split(" ").filter((c) => /text-|chip|btn/.test(c)).slice(0, 2).join(".")}`; small.set(k, (small.get(k) || 0) + 1); }
  }
  const taps = [];
  for (const el of document.querySelectorAll("a[href], button")) {
    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    if (!r.width || cs.visibility === "hidden" || el.closest("[inert]")) continue;
    if (r.height < 40 || r.width < 40) taps.push(`${Math.round(r.width)}×${Math.round(r.height)} ${(el.textContent || el.getAttribute("aria-label") || "").trim().replace(/\s+/g, " ").slice(0, 26)}`);
  }
  return { page: (document.documentElement.scrollHeight / vh).toFixed(1) + " screens", overflowX: document.documentElement.scrollWidth - innerWidth, heights, small: [...small].map(([k, v]) => `${v}× ${k}`), taps: [...new Set(taps)] };
};
for (const [w, h] of [[390, 844], [360, 740]]) {
  for (const lite of [1, 0]) {
    if (w === 360 && lite === 0) continue;
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
    await ctx.addInitScript(() => { try { sessionStorage.setItem("km-boot", "1"); } catch {} });
    const page = await ctx.newPage();
    const errs = []; page.on("pageerror", (e) => errs.push(String(e).slice(0, 140))); page.on("console", (m) => m.type() === "error" && errs.push(m.text().slice(0, 140)));
    await page.goto(`http://localhost:${PORT}/?lite=${lite}`, { waitUntil: "load" });
    await page.addStyleTag({ content: "html{scroll-behavior:auto!important} nextjs-portal{display:none}" });
    await page.waitForTimeout(1500);
    const m = await page.evaluate(measure);
    console.log(`\n## ${w}×${h} ${lite ? "lite" : "FX"}: ${m.page}, overflowX ${m.overflowX}px, errors ${errs.length ? errs : "none"}`);
    console.log("heights (× viewport):", m.heights.join(" | "));
    if (lite) { console.log("text under 12px:", m.small.join(" ; ") || "none"); console.log("tap targets under 40px:", m.taps.join(" ; ") || "none"); }
    if (w === 390 && lite) {
      const total = await page.evaluate(() => document.documentElement.scrollHeight);
      let i = 0; for (let y = 0; y < total; y += h - 80) { await page.evaluate((yy) => scrollTo(0, yy), y); await page.waitForTimeout(250); await page.screenshot({ path: `${process.env.OUT || "."}/mob-${TAG}-${String(i++).padStart(2, "0")}.png` }); }
      console.log("tiles:", i);
    }
    await ctx.close();
  }
}
await browser.close();
