# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/pian86/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/pian86/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper-front-page infographic summing up Thursday, 3 December 2026 in one image. Entry for the [make.fun](https://make.fun/bounty/news-image-20261203) bounty "Sum up 3 December's world news in one image" ($100 pool, 50 places paid).

## What it is

43 stories in one 1024×1024 image: 13 main story cards (each with a hand-drawn flat-vector scene, region and credibility tags, a "WHY IT MATTERS" line and its source), a UTC timeline, six big-number stat bars, a world map with numbered pins, 30 one-line stories, a DATE CHECK box, and a credibility legend.

1. **USA** — Senate votes to open the Epstein files
2. **Asia** — Xi and Kim agree closer ties in Beijing
3. **Europe** — Russia claims gains; Kyiv pleads for air defence
4. **Middle East** — Lebanon and Israel talk directly, a first in decades
5. **USA** — Immigration paused from 19 countries
6. **Middle East** — Trump authorises military aid to Syria
7. **Asia** — Blast kills three schoolchildren in Pakistan
8. **Americas** — US sinks suspected drug boat; six dead
9. **USA** — Extreme rain floods Southern California
10. **Europe** — UK plans to scrap jury trials for some offences
11. **Asia** — India votes to expand parliament
12. **Sport** — Arsenal draw again; Marsh's 105 powers Australia
13. **Tech** — OpenAI joins Grok; Tesla cuts chip; Huang testifies

Plus a markets strip (Dow 51,257, +0.63%, 7th straight gain; gold ~$3,687; Bitcoin ~$59,300). Sources: AP, Reuters, AFP, NZ Herald, Manila Times, Qatar Tribune, Times Now, Investopedia. See `SOURCES.md` for the exact headlines and facts used.

## Run it

`main.py` (Python 3.13, standard library only) copies the pre-rendered
`entry.png` to `/output/entry.png`. It imports nothing beyond the
standard library, uses no network, and is fully deterministic — every
run writes the identical bytes.

```sh
python3 main.py
# writes /output/entry.png — 1024×1024 PNG, 194,600 bytes
```

The image was drawn beforehand with a Pillow program (`draw.py`,
see `BUILD_LOG.md`) and stored in this repository as `entry.png`;
the entrypoint only copies it, because the grading sandbox installs
nothing and has no Pillow. All scenes are drawn with code, not photos.
