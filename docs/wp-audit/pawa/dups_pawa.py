#!/usr/bin/env python3
"""Show, per article, the phrases copied from pawa.world pages (merged 8-word shingles).
    python3 dups_pawa.py [key ...]"""
import re, sys, html
import build_pawa as BP

keys = sys.argv[1:] or list(BP.ARTS)
for k in keys:
    a = BP.ARTS[k]
    txt = BP.plain(re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', "", a["html"]))
    n = 8
    hits = set(BP.dup_hits(txt, n))
    spans = []
    for sent in BP._sentences(txt):
        w = BP._norm_words(sent)
        flags = [" ".join(w[i:i + n]) in hits for i in range(len(w) - n + 1)]
        i = 0
        while i < len(flags):
            if flags[i]:
                j = i
                while j + 1 < len(flags) and flags[j + 1]:
                    j += 1
                spans.append(" ".join(w[i:j + n]))
                i = j + 1
            else:
                i += 1
    print(f"\n=== {k}: {len(hits)} shingles in {len(spans)} passages")
    for s in spans:
        print("  -", s)
