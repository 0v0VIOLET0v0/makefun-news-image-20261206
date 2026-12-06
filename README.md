# The World in One Page — 6 December 2026

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/0v0VIOLET0v0/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/0v0VIOLET0v0/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A one-image newspaper front page summing up the world news of **Sunday, 6 December 2026**, for the [make.fun bounty "Sum up 6 December's world news in one image"](https://make.fun/bounty/news-image-20261206) ($100, 50 winners).

## How it works

`main.py` (Python 3.13, standard library only) draws a 1024×1024 PNG by hand: it writes the PNG chunks itself with `zlib`, and renders all text with a built-in 5×7 bitmap font. No PIL, no fonts on disk, no network. Running it twice writes byte-identical output.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

## The six stories

All six were first reported on 6 December 2026:

1. **Israel says it killed Hamas military chief in Gaza** — Nafez Sabih, chief of Hamas's Al-Qassam Brigades, killed in an overnight strike. *Sources: The New York Times (6 Dec 2026 front page); Horizon world news, 6 Dec 2026.*
2. **Schumer to retire in 2028** — Senate Democratic leader Chuck Schumer will not seek another term, ending a nearly 50-year career in Congress. *Source: The New York Times, 6 Dec 2026.*
3. **8 hostages killed in mining attack** — Gunmen hit the Reko Diq copper mine in Balochistan, Pakistan; eight hostages died (one Australian, two South Africans, five Pakistanis). *Sources: The New York Times; Horizon, 6 Dec 2026.*
4. **Army executes Fort Hood shooter** — Nidal Hasan, who killed 13 in the 2009 Fort Hood massacre, was executed by firing squad in Texas, the first US military execution since 1961. *Sources: The New York Times; Horizon; While You Were Out, 6 Dec 2026.*
5. **Gaia maps 2 billion stars** — ESA's Gaia mission released half of its 11-year survey, a landmark map of about 2 billion stars. *Source: Global Breaking News Summary, 6 Dec 2026 (iqmia.com).*
6. **Hadjar takes maiden F1 pole** — Isack Hadjar claimed his first Formula 1 pole at the season-ending Abu Dhabi Grand Prix, ahead of Verstappen. *Source: Global Breaking News Summary, 6 Dec 2026 (iqmia.com).*

The "In Brief" box adds three more verified items from the day: Warren Buffett's burial in Omaha, Gadi Eisenkot's midnight deadline to form an Israeli government, and the strongest El Niño on record lasting into 2027.

## License

MIT — see LICENSE.
