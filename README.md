# The World in One Page — Sunday 29 November 2026

[![The World in One Page](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/nemesisbug/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/nemesisbug/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws a newspaper front page summing up the world news of Sunday 29 November 2026, as one 1024x1024 image.

## What it is

`main.py` draws "THE WORLD IN ONE PAGE": a broadsheet front page with a masthead, a lead story, two second-row stories, three third-row stories, and a red ticker strip of the day's other news. It is a picture of one day only — Sunday 29 November 2026 — so the date is printed under the masthead and in the footer.

Stories on the page:

- **Spain votes in a snap election** — 38.7 million voters elect 350 seats in Congress, polls 09:00–20:00 CET.
- **Quake rattles Los Angeles** — a magnitude 5.0 quake off Manhattan Beach; flames seen at the Chevron refinery in El Segundo.
- **Taiwan backs nuclear restart** — the opposition KMT sweeps local elections and voters back restarting nuclear power by 62% in a referendum.
- **Spain lifts the Davis Cup** — Spain beats Britain 2-0 in the final.
- **Blast hits a school in Kunar** — an explosion kills 10 and wounds 110.
- **Netanyahu offers a unity deal** — Benjamin Netanyahu offers Gadi Eisenkot a role in a unity government.
- **Also:** Saudi defences intercept Houthi drones; Myanmar airstrikes reported; Macy's marks its 100th Thanksgiving parade; Gukesh and Sindarov draw 2-2; the "Cloud One" data breach; MSF holds funerals in Gaza.

## How main.py works

The program uses only the Python 3 standard library — no network, no fonts, no image libraries.

- A tiny 5x7 pixel font is defined in the file itself, and all text on the page is drawn from it, scaled up for headlines.
- A small `Page` class holds the RGB pixel buffer and offers rectangles, lines, polygons, circles, and text.
- `build_page()` lays out the front page: masthead, rules, three story rows, small drawn illustrations (a ballot box in Spain's colours, a seismograph trace with flames, a checked ballot, a tennis ball, a schoolhouse, a parliament building), the red ticker strip, and the footer.
- `write_png()` encodes the buffer as a PNG with `zlib` — fixed compression, no timestamps — so two runs write byte-identical files.

## How to run

```sh
python3 main.py
```

That writes `/output/entry.png`. To write somewhere else:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The image is 1024x1024 pixels and under 1 MiB.

## Verification

The program is deterministic: run it twice into two folders and
compare the files — they are byte-identical, 1024x1024, and under
1 MiB.

## License

MIT — see `LICENSE`.
