# BUILD.md — news-image-20261203

Built in a fresh session started after the competition opened
(2026-12-03T00:00:00Z). Every file written from scratch in this session;
no earlier entry's code and no kit starter code was read or copied.

## Stories

- 11 stories total: 3 heroes + 8 briefs (see STORIES.md for full facts,
  true dates and sources).
- News freeze: early edition, stories reported by **01:30 UTC, Thu 3 Dec
  2026** (unchanged in v2; printed as a literal on the image, never from
  the clock). India vote schedule and NZ housing were both published
  before the freeze.
- Every item prints its own true event date on the image:
  lead 1–3 Dec; Epstein 2 Dec; India 3 Dec; briefs 3 Dec (NZ housing),
  2 Dec (Syria, space, AI, measles, Mauritania), 1 Dec (Buffett),
  1–2 Dec (weather).

## Render

- `render.py` (Pillow, build-time only) renders at 2048×2048 and downscales
  to 1024×1024. Fonts: DejaVu Serif Bold (masthead/lead) and DejaVu Sans
  Bold (heroes/briefs), system paths, raise if missing.
- `entry.png`: **1024×1024, 336,210 bytes** (≤ 1 MiB), valid PNG.
- SHA-256: `be1f7a25cc79e1993686dce0036ea50f77fea6392facbe1c4851581058c33df0`

## Verification

### v1 (original build)
1. `python3 render.py` — rendered clean; fail-loud wrap/overflow checks
   passed (two wrap bugs found and fixed during the build: render-scale
   widths and render-px vs 1024-space heights).
2. `main.py` run twice into clean output dirs
   (`MAKEFUN_OUTPUT_DIR=/tmp/o1` and `/tmp/o2`), plus once with no env var
   (validated in place in the repo dir):
   - run 1: 345,154 bytes, SHA-256
     `5e7681e4f0963b9122c2cb5fa809a6d15b544756af78c9c65c109c2f8f48a0cd`
   - run 2: identical bytes and SHA-256 (`cmp` confirms byte-identical)
   - run 3 (no env var): same SHA-256
3. Visual check at full size (1024×1024) and at 300×300:
   - Masthead: "THURSDAY / 3 DECEMBER 2026" registers first; freeze line
     "11 STORIES · EVERY ITEM DATED · NEWS TO 01:30 UTC" sits cleanly
     above its rule (fixed after the first render, where the rule struck
     through the line).
   - Lead: "Kim heads home" + "First state visit in 44 years." +
     "REPORTED 3 DEC" on the dark panel; train + carriage on rails.
   - Heroes: "Senate passes Epstein files bill — 2 DEC · WASHINGTON"
     with Capitol dome (fixed: dome now joins the drum); "India expands
     parliament to 850 seats — 1 DEC · NEW DELHI" with hemicycle seats
     (fixed: arc math now draws a proper arc above the podium).
   - All eight briefs complete, no truncation, no overlap, no smear;
     every brief shows category + headline + true date.
   - At 300×300: date + lead register immediately; heroes and all eight
     briefs remain readable without zooming.

### v2 — GPT-review fixes (2026-12-03, new commit on main)
GPT-6.2 Astra High verdict: FIX FIRST. Fixes applied, in brief order:

1. **India hero reworked** — old "India expands parliament to 850 seats"
   was wrong (a lower-house vote presented as a completed expansion).
   New: "India's upper house votes today" + "3 DEC · NEW DELHI"
   (the brief's first-option headline; the longer "Upper house votes on
   women's quota today" does not fit 3 lines at hero width in DejaVu —
   measured, not guessed).
2. **Kim lead qualified and re-dated** — headline now "Kim Jong Un heads
   home" (48pt, was 54pt, so the full name fits two lines), dek "First
   state visit to China in 44 years.", date line "1–3 DEC" (visit spans
   1–3 Dec; departure late 2 Dec, reported 3 Dec Korean time).
3. **Fed replaced by NZ housing** — new brief "Auckland homes fall below
   $1m · 3 DEC" (Cotality, median $999,787, first time since Aug 2020);
   new house-with-down-arrow pictogram. Genuine 3 Dec item, adds Oceania.
4. **Syria flag redrawn** — green-white-black with THREE RED STARS
   (v1's red-white-black, no stars, was wrong); brief reworded to
   "US makes Syria aid-eligible" (determination published 2 Dec, no
   package announced).
5. **Measles restored** — "Pennsylvania measles total 1,771 · 2 DEC"
   (cumulative 2026 count, up 64 from 1,707); HEALTH label dropped for
   room, as the brief allows.
6. **Senate hero consequence** — "Senate backs Epstein victims' right to
   sue" + "2 DEC · WASHINGTON" (was "Senate passes Epstein files bill").
7. **California place + impact** — "Storm floods Southern California ·
   1–2 DEC" (the "…; 1 missing" wording does not fit two lines at brief
   width in DejaVu — measured; the missing man and the Tijuana crossing
   closure are in STORIES.md).
8. **Space specific** — "SPACE · Firm launches space lab · 2 DEC"
   (AZSPACE, Kuaizhou-11, DEAR-6/DEAR-11, 600 kg, Jiuquan 19:56 Beijing
   time; "Chinese firm" and "prototype" are in STORIES.md — "Chinese
   firm launches prototype space lab" does not fit two lines at brief
   width in DejaVu, measured).
9. **AI copyright named** — "AI-copyright rehearing refused · 2 DEC"
   (Thomson Reuters v. Ross; Ross plans Supreme Court review). LAW label
   dropped for fit; the issue is named in the headline itself.
10. **Row-rule defect fixed** — horizontal row rules REMOVED (they crossed
    descenders: "military aid" y≈764, "rehearing" y≈842). Vertical centre
    rule stays (gutter, touches no text).
11. **Train pictogram** — stray short ladder-like track under the
    locomotive removed (the shared rails in main() carry the train);
    engine and carriage coupled with a connector bar.
12. **main.py output-fallback bug fixed** — output dir is now
    MAKEFUN_OUTPUT_DIR → /output (created with makedirs if missing) →
    fail loudly; NEVER silently falls back to the script directory.
    Validation strengthened: full PNG validation BEFORE copying (magic,
    IHDR dimensions, size bound, every chunk length/CRC via zlib, IDAT
    present, IEND last, no trailing bytes) and the written file is
    re-verified after copying (exists, same SHA-256, same size).
13. **STORIES.md ledger corrections** — Kim (KCNA vs Yonhap sourcing,
    01:20 Seoul 3 Dec = 16:20 UTC 2 Dec; Xi on the leaders' mutual
    visits); India (850 PROPOSED max, existing max 550; 2029 target not
    guaranteed; Rajya Sabha + half of state legislatures still needed);
    Syria (signed 20 Nov, filed 1 Dec, published 2 Dec; no package;
    "Congress must still authorise any sale" DELETED as inaccurate);
    Senate ("lets" → "would let"; qualifying victims, state officials
    incl. district attorneys, members of Congress, after request/notice
    procedures); Mauritania (coast guard denial + IOM "still being
    verified", dated 2 Dec; 224 not used); California (just over 10 in,
    ~25 cm, Thousand Oaks; Level 4/4 was a forecast outlook ahead of the
    event, Ventura + Los Angeles counties); Fed deleted, NZ housing
    added; Buffett kept at 1 Dec. Publication times/timezones added.
14. **Masthead freeze line** — now "EARLY EDITION · 11 STORIES · NEWS TO
    01:30 UTC". News freeze unchanged at 01:30 UTC.
15. **Category labels** — kept where they add information (SYRIA, SPACE,
    MAURITANIA, BUSINESS); dropped where the place/name needs the room
    (HOUSING, LAW, HEALTH, WEATHER — see items 3/5/9 above).

Type sizes changed for fit (all measured with the real DejaVu metrics,
not estimated): lead headline 54pt → 48pt, heroes 34pt → 30pt, briefs
34pt → 30pt (leading 32). The smaller brief/hero type also eases the
dense text-wall look GPT flagged.

Spot-checks (this session, one web search each): India Rajya Sabha vote
Thu 3 Dec confirmed (Jagran Josh, Deccan Chronicle, Lalluram,
Mathrubhumi: 363–166 Lok Sabha, 16-hour debate 2 Dec, vote 3 Dec,
850 proposed max, 163 needed, ~178 projected); NZ Auckland median
$999,787 confirmed (1news dated 2026/12/03, The Press, Newstalk ZB:
first below $1m since Aug 2020, national $786,669, −0.4% Nov, 8th
consecutive monthly fall).

v2 verification results:
1. `python3 render.py` — rendered clean; fail-loud wrap checks passed.
   entry.png 1024×1024, 336,210 bytes, SHA-256
   `be1f7a25cc79e1993686dce0036ea50f77fea6392facbe1c4851581058c33df0`.
2. `main.py` run twice into clean output dirs
   (`MAKEFUN_OUTPUT_DIR=/tmp/o1` and `/tmp/o2`): identical bytes and
   SHA-256 (`cmp` confirms byte-identical). No-env-var run:
   MAKEFUN_OUTPUT_DIR unset, /output absent beforehand → created
   /output, wrote /output/entry.png with the same SHA-256; the repo's
   entry.png mtime unchanged (never written in place).
3. PNG validation sanity: truncated copy correctly rejected
   ("truncated PNG chunk 'IDAT'"); CRC-corrupted copy correctly
   rejected ("PNG chunk 'IDAT' CRC mismatch").
4. Visual check at full size (1024×1024) and at 300×300:
   - Masthead: "THURSDAY / 3 DECEMBER 2026" + "EARLY EDITION · 11
     STORIES · NEWS TO 01:30 UTC" clean above its rule.
   - Lead: "Kim Jong Un heads home" + "First state visit to China in
     44 years." + "1–3 DEC" on the dark panel; train coupled to its
     carriage, no stray track, on the shared rails.
   - Heroes: "Senate backs Epstein victims' right to sue — 2 DEC ·
     WASHINGTON" with Capitol dome; "India's upper house votes today —
     3 DEC · NEW DELHI" with hemicycle seats.
   - All eight briefs complete, no truncation, no overlap, no smear;
     no row rules to cross descenders. Zoomed crops confirm the Syria
     flag (green-white-black, three red stars) and the train coupling.
   - At 300×300: date + lead register immediately; heroes and all eight
     briefs remain readable without zooming.

## Repo

- Local git repo, branch `main`, three commits (LICENSE first, then the
  entry, then the v2 GPT-review fixes). HEAD: see final report.
- Not pushed, no GitHub repo created, not bundled, not submitted — the
  parent session handles bundling/submission (usage rows still to attach).
