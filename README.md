# THE WORLD IN ONE DAY — news-image-20261203

[![make.fun competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/musemosmouses/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/musemosmouses/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-page newspaper front page for **Thursday 3 December 2026**,
rendered deterministically by `main.py` (Python 3, stdlib + PIL only,
no network) as a 1024×1024 PNG.

## What is on the page

- **Masthead** — "THE WORLD IN ONE DAY", Thursday 3 December 2026,
  45 stories, 10 regions, times in UTC.
- **Hero lead (story 1)** — Warren Buffett dies at 96: Berkshire
  Hathaway announced it after the close on Tuesday; tributes poured
  in, and the shares still closed higher on Wednesday — the
  succession, to chief executive Greg Abel and chairman Howard
  Buffett, was long done.
- **Two half leads** — (2) Kim Jong Un in Beijing, the first state
  visit by a North Korean leader since 1982: 21-gun salute, talks at
  the Great Hall of the People, a state banquet, tea at Zhongnanhai;
  (3) Michael Caine dies at 93, at home in London, his family said —
  two Oscars, more than 100 films, eight decades.
- **BY THE NUMBERS** — 96 Buffett's age; 93 Caine's age; 481 trade
  secrets; 850 Lok Sabha seats; 363–166 India vote; €6.7bn German
  space plan; 13 Fort Hood dead; 24 Myanmar bus dead; 6.8 Mexico
  quake; $575.96 BRK.B close.
- **Pictured stories 4–13** — the boom heard in Riyadh; the Hasan
  execution back on; Iran's reported Starlink use; the UN report on
  Lebanon; six settler outposts demolished; Germany's space plan;
  Nvidia's Huang on Capitol Hill; Apple v OpenAI, 481 secrets;
  China's orbital weapon test; the Dow's seventh straight gain.
- **The rest of the day, stories 14–45** — the Mexico quake, the
  Myanmar bus crash, the Sejong stabbing, India's delimitation vote,
  Syria, Sudan, Beirut, Mexico, the Nobel body, Senegal, Libya, the
  shadow fleet, NATO, Ukraine, famine warnings, Yemen, Pakistan,
  Israel, the EU far right, hybrid war, France, the Cloud One breach,
  Pantone's 2027 colour, Hasina, Sinner, the ATP Finals, the
  Champions League, the Nations League, the LA storm, Gaza, the
  West Bank.
- **World map with pins 1–13** and a **UTC timeline** (Tuesday's and
  Wednesday's overnight stories dated honestly).
- **Footer date check** — the rule for what counts as a 3 December story.

## The date rule

This page sums up **Thursday 3 December 2026**: Thursday's events,
plus Tuesday's and Wednesday's events first reported in Thursday's
editions (the Buffett and Caine deaths on Tuesday, the Kim visit, the
India vote on Tuesday, the Wednesday market close, the Hasan ruling
on Wednesday, the Apple filing on Monday). The UTC timeline dates
overnight stories honestly — Tuesday 1 December and Wednesday
2 December times where true.

Excluded, and named in the footer: the Alaska M7.5 quake and tsunami
warning (Sunday 29 November); Sinner's surgery itself (24 November —
only the 3 December surgeon outlook is kept).

Borderline calls, kept and dated honestly: the Champions League
results are Tuesday/Wednesday matches reported in Thursday's
editions; the Buffett and Caine deaths are Tuesday events, still the
dominant stories of Thursday's front pages.

## How to run

```sh
python3 main.py
```

This writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`).
It needs only the Python standard library and Pillow. If Pillow is
not installed, `main.py` falls back to copying the bundled `entry.png`
rendered by this same program — the fallback copy is byte-identical
to the Pillow render.

The render is deterministic: fixed seed `20261203`, no clock, no
unseeded randomness, no network. Two runs produce byte-identical PNGs
(1024×1024, ~416 KB).

## Design

Original composition for this entry: a full-width hero band for the
Buffett obituary (Omaha skyline, rising market line, big 96), two
half-width pictured leads (Kim's armoured train, Caine's film reel),
a navy BY THE NUMBERS strip, ten pictured stories in a 5×2 grid, a
three-column numbered list for stories 14–45, a schematic world map
with pins and a UTC timeline, and a footer date check. Palette: deep
navy `#16233F`, cream paper `#F6F0E1`, ink `#1B1B1B`, gold rules.
Every scene and pictogram is drawn in code; the paper grain is seeded.
