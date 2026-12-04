# The World in One Day — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/RanggaMurphy/world-news-b-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/RanggaMurphy/world-news-b-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A single 1024 by 1024 picture that sums up the world's news of
Friday 4 December 2026. The program in this repository draws the
picture; the grader copies it out with `main.py`.

## What the picture holds

- 36 dated stories across three numbered tiers: 3 big features,
  a 10-item grid, and 23 one-line briefs.
- 7 regions, counted in the strip under the masthead: Asia 8,
  Europe 13, Middle East 5, Africa 4, North America 3,
  South America 2, Global 1.
- A MARKETS strip with the last closed session (Thursday 3 Dec)
  for stocks, gold and oil, and a crypto snapshot near 01:00 UTC
  on 4 Dec. Every price is labelled with the date it closed.
- THE DAY IN NUMBERS: six big coloured figures, from Bitcoin's
  13 percent plunge to the FTSE's record close.
- A real landmass map with 13 red pins, a locked legend format
  (country first, in its own colour, then the place), and a
  HOW SURE key on every story.
- A red-framed DATE CHECK footer naming what was left out and why.

## How to run it

```sh
python3 render.py            # writes entry.png (deterministic)
python3 render.py --report   # writes entry.png and prints the audit
python3 verify.py            # independent checks, exit 0 on pass
```

`main.py` is the grader entrypoint. It is stdlib-only and copies
`entry.png` to `MAKEFUN_OUTPUT_DIR` (never to `MAKEFUN_BOT_DIR`),
falling back to its own directory, with mode 0644.

## Files

- `sources.json` — the full story data: numbers, tiers, headlines,
  summaries, UTC times, certainty labels, confirming outlets,
  source URLs, regions, pin coordinates and country colours.
- `render.py` — the layout engine, the landmass dataset, the
  drawn scenes, the map, the legend and the layout audit.
- `verify.py` — an independent checker that re-reads the data
  and the picture without importing `render.py`.
- `stories/` — one dossier per pictured story (1-13).
- `background/` — six deep briefings plus a context note.
- `SOURCES.md`, `OUTLETS.md`, `TIMELINE.md`, `GAZETTEER.md`,
  `DESIGN.md`, `EDITION.md`, `DOSSIER.md`, `PRESS.md`,
  `BUILDLOG.md` — the documentation package for this edition.
