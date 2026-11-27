# news-image-20261126

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/Erica-Chan/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/Erica-Chan/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of Thursday, 26 November 2026: 36 stories across 9 regions, with 16 drawn scenes (3 AI-rendered hero scenes and 13 flat illustrations drawn in code). The banner lead: a Thanksgiving nor'easter knocks out power to 500,000+ homes and businesses and grounds Macy's 100th parade — a first in a century. Five more large leads: drones kill two Italian technicians at a Kuwait air-defence station that Italy and Kuwait blame on Iran; hypersonic missiles hit Kyiv overnight as Ukraine strikes a Russian power plant; EU leaders pick Spain's Pablo Hernández de Cos as the next ECB president; Nvidia halts AI server shipments to four Southeast Asian states under new US export curbs; and DR Congo's Ebola outbreak passes 12,000 cases as fighting disrupts the response. Ten medium cards, each with its own drawn scene and a certainty badge (CONFIRMED / REPORTED): Trump's demand for a probe of "fake" GDP data, Gukesh–Sindarov Game 3 ending in a 60-move draw (1.5–1.5), India marking 18 years since 26/11, Israeli strikes in Gaza, Europa League night, China and Japan protesting the US tariff plan, Venezuela's Siemens grid deal and $237.5bn debt reveal, UK net migration falling to 77,000, Germany's arrests over a synagogue plot, and Zelenskyy's warning of a massive new strike on Ukraine's grid — plus a by-the-numbers panel, a UTC timeline, 20 more stories with certainty dots, a region strip, a world map with 16 numbered pins, and a date-check box naming stories left out because they happened on earlier days (notably the Solomon Islands–Australia treaty and the Cairo tanker fire, both Wednesday).

The poster is drawn by `compose_poster.py` (PIL; crisp text over the three hero illustrations in `hero_storm.png`, `hero_kuwait.png` and `hero_kyiv.png`, plus flat vector scenes drawn in code — no photographs) from the sourced, dated story list in `stories.json`, and shipped as `entry.png`. `main.ts` (Node 22, standard library only) copies it to `/output/entry.png`, so two runs write identical bytes with no network.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Regenerate the poster deterministically with `python3 compose_poster.py`, and check it with `python3 validate_poster.py`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=96p1ekwa&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
