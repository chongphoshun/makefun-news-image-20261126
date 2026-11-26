# The World in One Day — Thursday, 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/chongphoshun/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/chongphoshun/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A one-page newspaper front page that sums up Thursday, 26 November 2026
in a single 1024×1024 image: 36 verified stories across 9 regions.
Three heroes lead the page — Israel kills nine in Gaza, the EU splits
over a €45bn Ukraine loan, and DR Congo Ebola tops 12,021 — followed by
a schematic world map with a per-region story count, a BY THE NUMBERS
strip, twelve main stories and twenty-one briefs. v2 adds a UTC timeline
of the day (overnight strikes, the 02:10 BoK press conference, the 09:22
UK reservist letters, the 12:30 ECB account), a small drawn scene beside
every hero and main story, and reworked map labels with clean leader
lines. v3 redraws three scenes that read badly at 26 px — the Kyiv
missile is now a horizontal rocket, the Macy's balloon now carries a
basket, and the Dubai tanker now shows a blast burst at the bow. The
hero date lines are set at 17 pt, larger than the 16 pt decks, so the
date stays readable when the page is judged at ~300 px wide.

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

That writes `out/entry.png` (217,085 bytes, sha256
`eee1487b3c3d6f17e394a7471fa3b7773b00500a1f3ffb42548f51e6ba1c9a4e`).
Without `MAKEFUN_OUTPUT_DIR` set, the image goes to `/output/entry.png`.
Running `main.py` twice from any working directory writes byte-identical
output.
