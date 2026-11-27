[![News Image 26 Nov](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/Dhikas182/news-image-26-nov/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/Dhikas182/news-image-26-nov/reward.svg)](https://make.fun/bounty/news-image-20261126)

# News Image — Thursday 26 November 2026

One image summing up the world's news of Thursday 26 November 2026, built for the
[news-image-20261126](https://make.fun/bounty/news-image-20261126) bounty on make.fun.

- **Hero:** Iran vows the Strait of Hormuz stays shut as tankers burn; Brent jumps 3.5%.
- **49 verified stories:** 1 hero + 6 cards + 42 brief, with a UTC timeline strip.
- **Image:** `run1.png`, 1024x1024, 26,805 bytes,
  sha256 `50e5af03c7858920a685532189f6f2f0bc74b167e9feaa013af1cad9883a376b`
- **Program:** `main.py` (Python 3 standard library only) draws the image from scratch
  with its own 5x7 bitmap font and PNG encoder — no network, no timestamps,
  deterministic: three runs write byte-identical output.
- **Research:** `research-26-nov.md` lists every story with its sources, plus the
  items rejected as not 26 November news.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png`, identical to `run1.png`.
