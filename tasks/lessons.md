# Lessons (kitamenweb)

## Never burst-crawl kitamen.my from the user's own machine
**Rule:** any check against the WordPress origin (kitamen.my) from this Mac goes through the Cloudflare worker
(`docs/wp-audit/enhance_post.py` auth) or stays under ~30 direct requests per run, sequential, with a pause, and
only ONE agent may touch the origin at a time. Never brief parallel agents to "curl with N user agents".
**Why:** 2026-11-29, six parallel audit agents hit kitamen.my from the user's network. Imunify360 WebShield
greylisted that public IP for the WHOLE server, so the owner was locked out of the site AND cPanel
(403 openresty) right when he needed cPanel for the security cleanup. The agents' own reports warned about
the block, and I didn't carry the warning through to "this is the user's IP, not a sandbox IP".
**How to apply:** for UA or bot-access testing, test from a different network or use the hosting panel's logs.
Before telling the user to do something in cPanel, check that their IP isn't blocked
(`curl -sI https://cpanel.kitamen.my/` shows 403 + openresty = blocked).

## On a phone, a visual and the text that explains it must be on screen together
**Rule:** when a desktop section puts text beside a visual (or pins a stage while a list highlights), design the phone
version on purpose: pin it too, or restructure it (one stacked card, a tile grid with one description line) so both fit
one screen. Never ship "the desktop columns, stacked" without scrolling it on a 390px and a 360px viewport and asking
whether the reader can see what the animation is about at every moment.
**Why:** 2026-11-29, the owner caught it twice in a row. The controller section was unpinned on phones, so the four
services had scrolled away before the controller finished coming apart; then the anatomy legend put layers 5 and 6
below the fold, away from the diagram. Both had passed my headless checks, because those checked that things rendered,
not that they made sense together.
**How to apply:** for every section with a linked visual, capture phone frames at the start, middle and end of the
interaction and check the explanatory text is in each frame. Measure section heights in screens
(`scripts/qa/mobile-audit.mjs`); anything over about 1.5 screens needs a reason.

## Test an interaction at its extremes, not just at rest
**Rule:** after adding drag, orbit, pinning or anything scrubbed by scroll, drive it to the far end before saying it
works: orbit all the way round at full deconstruct, drag a callout to the edge, jump to the end of the page, scroll fast.
**Why:** 2026-11-29, the owner found the orbited controller sliced at the column edge (the canvas was only as wide as
the column) and the buttons hidden under the lifted shell at full deconstruct. I had verified the default pose only.
**How to apply:** include at least one "extreme" frame in the verification set for every interactive piece.

## A scroll check beats IntersectionObserver for "play once when it scrolls in"
**Rule:** for one-shot reveals, use a rAF-throttled scroll/resize check with `getBoundingClientRect`, not an
IntersectionObserver.
**Why:** 2026-11-29, an observer created while the page was still busy loading delivered its pre-scroll state late and
then never fired again in headless Chrome, so the footer wordmark and the anatomy build silently did not start. It cost
several debugging rounds because some runs passed.
**How to apply:** see `FooterLogo.tsx` and `AnatomyStage.tsx`. If a headless check passes only sometimes, suspect the
trigger before the animation.

## A one-line feature request with two readings: say which one I'm building before building it
**Rule:** when a short request could mean two different interactions (not two styles of the same one), put my reading in
one line at the top of the plan or the first reply, and build the cheaper-to-change version first.
**Why:** 2026-11-30, "a slider to showcase wireframe" was built as a before/after split slider; the owner meant the whole
object turning from solid into wireframe. The split had to be thrown away. The same message later ("the touchpad as an
outline") was also ambiguous; there I named my reading in the reply, and that cost nothing.
**How to apply:** the test is "would the owner be surprised by the other reading?". If yes, name the reading. Do not
stop to ask: state it and carry on.

## `git rm` stages at once: read `git status` before every commit, and chain nothing after a commit
**Rule:** a file removed with `git rm` is already staged. Do not name it again in `git add` (it fails), and before each
`git commit` look at `git status --short` to see exactly what will go in. Put follow-up steps (docs edits, a second
commit) in a separate command, not after `&&` on the first commit.
**Why:** 2026-11-30, twice in one session. A staged deletion slid into the wrong commit (ProjectCard into the
shared-pieces commit), and later a failed `git add` stopped a chain halfway, so the next commit went through holding
only the staged deletion under a "Docs" message. Both were local and fixable, but the history briefly said the wrong thing.
**How to apply:** `git rm` + edits → `git add <edited files>` → `git status --short` → commit. If a commit fails, check
`git log -1 --stat` before running anything else.
