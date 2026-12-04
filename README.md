[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/laylajenap/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/laylajenap/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# THE WORLD TODAY — Friday, 4 December 2026

A one-page newspaper front page that sums up the world news of
Friday 4 December 2026 in a single 1024x1024 image, drawn entirely in
code (Python 3 standard library only — no PIL, no network, no downloads).

## What's on the page

- **Masthead:** THE WORLD TODAY — FRIDAY, 4 DECEMBER 2026.
- **Lead story (top third):** KIM GOES HOME. Kim Jong Un returns to
  North Korea on Friday morning by armoured train after his first
  state visit to China, welcomed by Xi Jinping with a 21-gun salute
  at the Great Hall of the People in Beijing. The scene is drawn in
  code: a green armoured train, the red Chinese flag with gold stars,
  and a silhouette figure.
- **Also on Friday (two columns, five headlines):**
  - INDIA — India passes women's quota bills
  - AFRICA — UN seeks $2.8bn to fight hunger in Africa
  - MIDDLE EAST — UAE quits Sudan peace quad
  - CLIMATE — Strongest El Niño on record to peak
  - ASIA — Nepal declares 3,915 flood missing dead

Black ink on warm white, one calm red accent. No dense body copy, so
every headline stays legible at ~300 px wide.

## How to run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, ≤1 MiB). Fully deterministic:
running it twice produces byte-identical output.

## Build note

Design for this edition was reviewed by gpt-6.1-sol (Sol) via Xingchi:
claude-opus-5-5 (Opus) was still returning 403 "API Key grup dihapus"
at build time, so the heavy design/review step fell back to Sol once,
as instructed. All files were written fresh in the build session for
make.fun competition `news-image-20261204` ($100 prize pool, deadline
6 December 2026 07:00 WIB).

## License

MIT — see `LICENSE`.

## Competition

make.fun [`news-image-20261204`](https://make.fun/bounty/news-image-20261204) — "Sum up 4 December's world news in one image". Free entry, $100 pot, deadline 6 December 2026 00:00 UTC.
