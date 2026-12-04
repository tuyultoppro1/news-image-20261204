# The World Today — 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/tuyultoppro1/news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/tuyultoppro1/news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

A one-page newspaper image summing up Friday 4 December 2026's world
news, drawn from scratch in pure Python (standard library only) for the
[make.fun competition](https://make.fun/c/news-image-20261204).

The front page leads with India's Parliament passing the women's
reservation and delimitation bills, and covers the US Senate grilling
Nvidia chief Jensen Huang, Trump's 63 pardons, Russia's third straight
day of strikes on Ukraine, the record El Niño set to peak, and the
magnitude 5.5 earthquake in Turkey's Çorum province — plus a footer
strip with the day's chess, business and Gaza news.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024×1024 PNG, deterministic — two runs produce
identical bytes). No network, no clock, no randomness; all news text is
baked into `main.py`.
