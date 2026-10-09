#!/usr/bin/env python3
"""Shared helpers for the Oct 2026 results/recap batches (Asian Games, MSC Paris, EWC 2026).

Same shape as docs/wp-audit/oating/build_oating.py, with three deliberate differences:
  * Punctuation is written as literal curly characters, never HTML entities. wptexturize curls the
    VISIBLE FAQ headings but never the JSON-LD, so entities/straight quotes break FAQ parity (spec 3).
    Literal curly in both places means the two can never drift.
  * Author display name is "KITAMEN" -- POST-STRUCTURE.md still says "Kitamen Holdings Sdn. Bhd."
    (memory: brand-name-kitamen-only). The 27 Jun Asian Games cluster shipped with the legal name.
  * Internal links are resolved from the live-post cache by id, never typed.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "charts"))
import links  # noqa: E402

LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
TODAY = "2026-10-09"
MONTH_EN, MONTH_BM = "October 2026", "Oktober 2026"
BASE = "https://kitamen.my/2026/10/09/"
OG = "https://kitamen.my/wp-content/uploads/2026/10/{}-og.png"

_CACHE = None


def live():
    global _CACHE
    if _CACHE is None:
        _CACHE = {p["id"]: p for p in links.load()}
    return _CACHE


def url(pid):
    """Permalink of a live post, from the cache. Raises if the id is not live."""
    return live()[pid]["link"]


def a(pid, text=None):
    p = live()[pid]
    t = text or html.unescape(p["title"]["rendered"])
    return f'<a href="{p["link"]}">{t}</a>'


def ext(href, text):
    return f'<a href="{href}" target="_blank" rel="noopener">{text}</a>'


def jsonld(art):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": ["BlogPosting", "FAQPage"],
        "headline": art["title"],
        "description": art["desc"],
        "image": art["og"],
        "inLanguage": art["lang"],
        "author": {"@type": "Organization", "name": "KITAMEN", "url": "https://kitamen.my"},
        "publisher": {"@type": "Organization", "name": "KITAMEN",
                      "logo": {"@type": "ImageObject", "url": LOGO}},
        "mainEntityOfPage": art["perma"],
        "datePublished": art.get("published", TODAY),
        "dateModified": art.get("modified", TODAY),
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in art["faq"]],
    }, ensure_ascii=False, indent=2)


def _block(p):
    """A paragraph string becomes <p>; a string that already starts with a block tag is emitted raw."""
    s = p.lstrip()
    if s.startswith(("<table", "<ul", "<div", "<ol")):
        return f"    {p}"
    return f"    <p>{p}</p>"


def render(art):
    bm = art["lang"] == "ms"
    by = "Oleh KITAMEN" if bm else "By KITAMEN"
    month = art.get("month") or (MONTH_BM if bm else MONTH_EN)
    h = [
        '<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
        '  <meta itemprop="author" content="KITAMEN">',
        '  <meta itemprop="publisher" content="KITAMEN">',
        f'  <meta itemprop="datePublished" content="{art.get("published", TODAY)}">',
        f'  <meta itemprop="headline" content="{html.escape(art["title"], quote=True)}">',
        f'  <meta itemprop="description" content="{html.escape(art["desc"], quote=True)}">',
        f'  <h1>{art["title"]}</h1>',
        f'  <p class="subtitle">{by} &#8226; {month}</p>',
    ]
    if art.get("note"):
        h.append(f'  <section>{art["note"]}</section>')
    h += ["  <section>", f'    <h2>{"Ringkasan Eksekutif" if bm else "Executive Summary"}</h2>', "    <ul>"]
    h += [f"      <li>{x}</li>" for x in art["summary"]]
    h += ["    </ul>", "  </section>"]
    for head, paras in art["sections"]:
        h += ["  <section>", f"    <h2>{head}</h2>"]
        h += [_block(p) for p in paras]
        h.append("  </section>")
    if art.get("table"):
        cap, cols, rows = art["table"]
        h += ["  <section>", f"    <h3>{cap}</h3>", "    <table>",
              "      <thead><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr></thead>", "      <tbody>"]
        h += ["        <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows]
        h += ["      </tbody>", "    </table>", "  </section>"]
    h += ["  <section>", f'    <h2>{"Soalan Lazim" if bm else "Frequently Asked Questions"}</h2>']
    for q, ans in art["faq"]:
        h += [f"    <h3>{q}</h3>", f"    <p>{ans}</p>"]
    h.append("  </section>")
    h += ["  <section>", f'    <h2>{"Hubungi Kami" if bm else "Call to Action"}</h2>',
          f'    <p>{art["cta"]} <a href="mailto:hello@kitamen.my">{"Hubungi KITAMEN" if bm else "Contact KITAMEN"}</a> '
          f'{"atau lihat" if bm else "or explore"} <a href="https://kitamen.my/services/">'
          f'{"perkhidmatan kami" if bm else "our services"}</a>.</p>', "  </section>"]
    h += ["  <section>", f'    <h3>{"Artikel Berkaitan" if bm else "Related Knowledgebase Articles"}</h3>', "    <ul>"]
    h += [f'      <li><a href="{u}">{t}</a></li>' for u, t in art["related"]]
    h += ["    </ul>", "  </section>"]
    h += ["  <section>", f'    <h2>{"English Summary" if bm else "Versi Bahasa Melayu"}</h2>',
          f'    <p>{art["flip"]}</p>', "  </section>", "</article>", "",
          "<!-- JSON-LD: BlogPosting + FAQPage -->", '<script type="application/ld+json">',
          jsonld(art), "</script>"]
    return "\n".join(h)


# --- gates that run on the BUILT html, so a bad article never reaches WordPress -----------------
_EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")


def check_built(key, art):
    """Return a list of problems with a built article (empty = clean)."""
    bad = []
    h = art["html"]
    names = [html.unescape(q) for q in re.findall(r"<h3>([^<]*\?)</h3>", h)]
    ld = json.loads(re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S).group(1))
    if names != [q["name"] for q in ld["mainEntity"]]:
        bad.append(f"{key}: FAQ parity")
    if not 140 <= len(art["desc"]) <= 160:
        bad.append(f"{key}: desc {len(art['desc'])} chars")
    if _EMOJI.search(h):
        bad.append(f"{key}: emoji")
    if not 3 <= len(names) <= 7:
        bad.append(f"{key}: {len(names)} FAQ items")
    if len(re.findall(r'href="https://kitamen\.my/', h)) < 3:
        bad.append(f"{key}: <3 internal links")
    if "Kitamen Holdings" in h or "Sdn" in h:
        bad.append(f"{key}: legal entity name present")
    for m in ("&#8217;", "&#8220;", "&#8221;"):
        if m in art["faq"][0][0] + "".join(q for q, _ in art["faq"]):
            bad.append(f"{key}: entity in FAQ question (breaks parity)")
            break
    if "<script" in re.sub(r'<script type="application/ld\+json">.*?</script>', "", h, flags=re.S):
        bad.append(f"{key}: stray script")
    return bad
