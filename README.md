# Saturday 28 November 2026: the world in one day — 33 dated stories, 7 regions, 13 drawn, claims labelled

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/firlifirrizqi/news-image-28nov-makefun/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/firlifirrizqi/news-image-28nov-makefun/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One newspaper front page that sums up **Saturday 28 November 2026** in
**33 stories** from **7 regions** (Asia 6, Europe 13, Middle East 5,
Americas 5, Africa 2, Oceania 1, Space 1), drawn entirely in code as a
single 1024×1024 PNG. Entry for make.fun's "Sum up 28 November's world
news in one image" bounty ($100 in USDC, 50 paid places). It follows the
locked broadsheet concept from the 24 November entry — giant date
masthead, region chips, a UTC timeline, 13 illustrated cards, a numbered
world map, a numbered ALSO ON list, THE DAY IN NUMBERS, and a DATE CHECK
box. Every card carries a status badge (CONFIRMED / OFFICIAL / REPORTED /
CLAIM) and a source attribution; every story is numbered 1–33
consistently across the cards, the map and the list.

## The 13 illustrated stories

1. **Kunar, Afghanistan (lead)** — Blast beside a school kills 10
   pupils, wounds about 110. AP, BBC.
2. **Shan State, Myanmar (lead)** — Airstrikes kill dozens, about 20 at
   a wedding venue. Guardian, BBC.
3. **Riyadh, Saudi Arabia (lead)** — Houthi cruise missile aimed at the
   capital intercepted. Straits Times, CBS.
4. **Madrid, Spain** — Snap general election Sunday; PP leads polls.
   NPR, Guardian.
5. **Taipei, Taiwan** — KMT holds Taipei as DPP surges in local
   elections. Japan Times, France 24.
6. **Melbourne, Australia** — Labor loses Victoria after 12 years; Jess
   Wilson first woman premier. Guardian, ABC.
7. **Kyiv, Ukraine** — Russia says it downed 1,246 drones overnight
   (CLAIM). Reuters, CBS.
8. **Gulf of Oman** — US disables the Pacific Archer in the Iran
   blockade. Japan Times, PBS.
9. **Gaza City** — Israeli strike kills two MSF guards. BBC, CBS.
10. **New York, USA** — Wall Street rebounds on Black Friday; S&P 500
    +1.6%. UPI.
11. **Strait of Hormuz** — Brent near $91 as supply tightens.
    OilPrice, CNBC.
12. **Manchester, England** — Brentford thrash Man Utd 4-0 in
    Pochettino's first game. TNT Sports.
13. **Los Angeles, USA** — M5.0 quake off the coast, largest in ~12
    years. Guardian, Le Monde.

## Also on Saturday (14–33)

Netanyahu offers a rotating premiership; tribunal rejects Argentina's
Falklands oil-drilling bid; Zelensky calls the Trump–Putin friendship
"strange"; EU budget talks fail; UK energy bills +26% in January; Norse
Atlantic bankrupt; Shanghai +3.7%; Africa's first mRNA Ebola trial;
14 migrants dead off the Canaries; Mackenzie guilty over 123 deaths;
Tirana protests; Quebec symbols ban upheld; Denisovan remains found;
El Nino floods; DWP cyber-attack; $6.3bn crypto laundering; UK net
migration 77,000; S&P cuts France outlook; Germany's biggest defence
spending since the Cold War; black-hole jet imaged.

## How it is drawn

`main.py` is pure Python 3.13 standard library — no Pillow, no network,
no fonts on disk. It rasterises the page with its own primitives and a
hand-drawn 5×7 bitmap font, then writes a deterministic PNG
(`zlib`, fixed settings) to `$MAKEFUN_OUTPUT_DIR/entry.png`, so two runs
produce identical bytes. Run it with:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see LICENSE. All 33 stories are dated Saturday 28 November 2026
and sourced from the outlets named on each card; the drawings are
original illustrations, not photographs.
