# news-image-20261203 — Sum up 3 December's world news in one image

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/BrianChen33/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/BrianChen33/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-page newspaper front page summing up Thursday 3 December 2026 in
11 dated stories: Kim Jong Un heads home after his first state visit to
China in 44 years, the US Senate backs Epstein victims' right to sue,
India's upper house votes today on the women's-reservation and
delimitation package, Auckland homes fall below $1m, plus four more
illustrated briefs from Syria to Southern California. Every item prints its
own true event date; news freeze 01:30 UTC, 3 Dec 2026.

## How it is built

- `render.py` (build-time only) draws `entry.png` (1024×1024, PNG) with
  Pillow from the verified story data: DejaVu serif/sans type on warm ivory
  paper, geometric pictograms (train, Capitol dome, parliament hemicycle,
  and one per brief), no external images, no network. Text that does not
  fit its box raises an error instead of clipping.
- `main.py` (the graded program, Python stdlib only) copies `entry.png`
  into the output directory (`$MAKEFUN_OUTPUT_DIR`, else `/output`,
  created if missing — never the script's own directory) and validates
  it before copying and re-verifies it after: PNG magic bytes, ≤ 1 MiB,
  ≤ 1024×1024, full chunk/CRC structure, printing path, bytes,
  dimensions and SHA-256.
- `STORIES.md` lists all 11 stories in full, with facts, true dates and
  sources. `BUILD.md` records the build and verification.

## Verify

```sh
python3 render.py            # renders entry.png
MAKEFUN_OUTPUT_DIR=/tmp/o1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/o2 python3 main.py   # SHA-256 must match
```
