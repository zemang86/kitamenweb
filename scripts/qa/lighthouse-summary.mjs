import fs from "fs";
for (const f of process.argv.slice(2)) {
  const r = JSON.parse(fs.readFileSync(f, "utf8"));
  const c = r.categories, a = r.audits;
  const v = (id) => a[id]?.displayValue ?? "-";
  console.log(`\n== ${f}  perf ${Math.round(c.performance.score * 100)}  a11y ${Math.round(c.accessibility.score * 100)}  bp ${Math.round(c["best-practices"].score * 100)}  seo ${Math.round(c.seo.score * 100)}`);
  console.log(`   FCP ${v("first-contentful-paint")} · LCP ${v("largest-contentful-paint")} · TBT ${v("total-blocking-time")} · CLS ${v("cumulative-layout-shift")} · SI ${v("speed-index")} · weight ${v("total-byte-weight")}`);
  const lcpEl = a["largest-contentful-paint-element"]?.details?.items?.[0]?.items?.[0]?.node?.snippet;
  if (lcpEl) console.log("   LCP element:", lcpEl.slice(0, 110));
  for (const cat of Object.values(c)) for (const ref of cat.auditRefs) {
    const x = a[ref.id];
    if (x.score !== null && x.score < 0.9 && x.scoreDisplayMode !== "informative" && x.scoreDisplayMode !== "notApplicable" && x.scoreDisplayMode !== "manual") {
      const n = x.details?.items?.length;
      console.log(`   [${cat.id.slice(0, 4)}] ${ref.id} (${x.score})${x.displayValue ? " " + x.displayValue : ""}${n ? " · " + n + " items" : ""}`);
    }
  }
}
