# Kunar School Blast Kills Seven Pupils — Saturday 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/competitions/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/oxrhein/news-image-20261128/rank.svg)](https://make.fun/competitions/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/oxrhein/news-image-20261128/reward.svg)](https://make.fun/competitions/news-image-20261128)

**Saturday 28 November 2026 — 37 dated stories, 10 regions, 12 map pins, a UTC timeline and a date-check audit, on one 1024×1024 page.**

An explosion at a depot storing mining explosives beside a middle school in Asadabad, Kunar, kills seven students and injures up to 99 on Saturday morning. Around it, the day's other news: the US disables the Iran blockade runner Pacific Archer in the Gulf of Oman, Russia claims 1,246 Ukrainian drones downed overnight, Germany passes a record €556bn budget, Taiwan votes under Chinese military pressure, Victoria's Labor government falls after 12 years, and Wall Street logs its best week in over a year.

## How it works

- `build_image.py` draws the whole front page with Pillow (masthead, dusk blast scene, world map, UTC timeline, 36 dated stories in 3 columns). Fonts are found by name at run time with a `load_default()` fallback — no hard-coded font path.
- `image.png` is the rendered page (1024×1024, under 1 MiB).
- `main.py` is standard library only: it copies `image.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, reads it back and fails hard unless it is byte-identical (and under the 1 MiB gate limit). It never writes into the repo and never deletes the output directory.

## How sure

Every story is tagged on the image: **CONFIRMED** = verified by several reports, **REPORTED** = as reported (single source or unconfirmed, e.g. Russia's drone-downing claim and Trump's strike remark). All 37 stories are dated Saturday 28 November 2026 — see the date-check audit at the foot of the image.
