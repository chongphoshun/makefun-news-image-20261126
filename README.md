# The World in One Day — Thursday, 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/chongphoshun/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/chongphoshun/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A one-page newspaper front page that sums up Thursday, 26 November 2026
in a single 1024×1024 image: 36 verified stories across 9 regions.
Three heroes lead the page — Israel kills nine in Gaza overnight, the EU
splits over a €45bn Ukraine loan, and DR Congo Ebola tops 12,021 cases —
followed by a schematic world map with a per-region story count, a
BY THE NUMBERS strip, twelve main stories and twenty-one briefs.

Every story happened or was first reported on 26 November 2026, and every
story carries its own date line. Items first reported that day are marked
REPORTED; unverified claims are marked CLAIMED. Sources: Reuters, AP, BBC,
CNN, Xinhua, KCNA.

## How the image is built

`draw.py` renders the front page with Pillow and DejaVu fonts (build time
only — regenerate with `python3 draw.py`). It refuses to finish if any
headline wraps past its slot or the page runs past 1024 px, so a bad
layout fails loudly instead of shipping truncated text.

The submitted program, `main.py`, is standard-library only: it copies the
finished `entry.png` into the output directory, checks the PNG header is
exactly 1024×1024, and verifies the copy's sha256 matches the source.

## Run it

```sh
python3 draw.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (215,925 bytes, sha256
`ce63626ad780db508d712cfb560bdcc3a24f35526b5bc12364d7a72e40292782`).
Without `MAKEFUN_OUTPUT_DIR` set, the image goes to `/output/entry.png`.
Running `main.py` twice from any working directory writes byte-identical
output.
