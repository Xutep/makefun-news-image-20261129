# The World in One Page: 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Xutep/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Xutep/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

Entry for the [make.fun bounty **news-image-20261129**](https://make.fun/bounty/news-image-20261129):
sum up 29 November's world news in one image.

## What it does

`main.py` (Python 3, standard library only — no network, no files read, no
randomness) draws a 1024×1024 newspaper front page, **"THE WORLD IN ONE
PAGE — SUNDAY, 29 NOVEMBER 2026"**, and writes it to `/output/entry.png`
(`$MAKEFUN_OUTPUT_DIR` stands in for `/output` outside the grader).

Six stories, each with a headline, a short report and a small drawn picture:

1. **Taiwan** — KMT wins the local elections (11 of 22 mayor/county posts);
   the nuclear referendum passes with 62% voting yes.
2. **Spain** — snap general election day: 38.7 million voters, 350 seats,
   176 for a majority.
3. **Strait of Hormuz** — two more tankers hit mines near Khasab; Iran says
   the strait will remain closed.
4. **Davis Cup** — Spain sweeps Britain 2–0 in Bologna (Alcaraz beats Fery
   6–2, 6–1) and reaches the final.
5. **United States** — hackers breach Cloud One, the US Air Force's flagship
   cloud platform.
6. **Afghanistan** — a blast beside a school in Kunar kills 10 and wounds
   110, most of them children.

A ticker along the foot carries four more stories reported the same day:
Netanyahu offering rival Eisenkot the first turn as prime minister, a
magnitude 5 quake in California, record Black Friday online sales of
$13.1bn, and the WHO's warning on measles immunity gaps in South-East Asia.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write byte-identical PNGs (24,629 bytes, within the 1 MiB cap).
The image is drawn entirely in code: a small built-in 5×7 bitmap font, a
framebuffer, and a hand-written PNG encoder (`zlib` + `struct`).
