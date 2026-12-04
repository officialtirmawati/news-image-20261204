# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/officialtirmawati/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/officialtirmawati/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A program that sums up 4 December 2026's world news in one 1024x1024 front-page image.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>

---

# Sum up 4 December's world news in one image

Bounty: https://make.fun/bounty/news-image-20261204
Slug: `news-image-20261204`
Prize: $100 total, 50 places paid (1st $20) · Deadline: 6 Dec 2026, 07:00 WIB

## What it does

`main.py` writes one file, `$MAKEFUN_OUTPUT_DIR/entry.png` (default
`/output/entry.png`): a 1024×1024 front-page summary of Friday 4 December
2026 — masthead with date, 4 big stories with a vector icon each, a markets
ticker, and a source line.

## The 4 stories (checked 4 Dec 2026, WIB)

1. **Russia says leaked Macron–Burnham call is real** — Lavrov (3 Dec) says
   Moscow believes the recording of the UK and French leaders is authentic;
   London and Paris deny it. Sources: stockbiz.vn roundup, vietnam.vn.
2. **Nvidia chief grilled by US Senate over China chips** — Jensen Huang
   faces espionage / illegal chip-transfer claims; Asian stocks fall.
   Sources: SCMP, Morningstar / Dow Jones 1 AM ET roundup.
3. **Strongest El Niño on record to last into 2027** — WMO: the event,
   nearing its peak, raises risks of extreme heat, floods and drought.
   Sources: SCMP, saachibaat.com.
4. **Tech giants warn AI could break encryption** — OpenAI, Anthropic,
   Google, Microsoft, Apple urge faster upgrades after an NSA warning;
   crypto slides. Sources: Morningstar / Dow Jones, vietnam.vn.

Ticker: Brent $92.94 −2.5% · Gold $3,756 +2.6% · Dow 51,157 −0.2% ·
Bitcoin down (Morningstar / Dow Jones, vietnam.vn).

## How it is built (determinism)

- **Pure Python stdlib only** — no Pillow, no network, no randomness, no
  clock. The PNG encoder (`zlib` + `struct`) and the 5×7 bitmap font are
  embedded in `main.py`, so it runs in the grader's bare python:3.13 image
  exactly as it runs locally. (Pillow 10.2.0 exists on this dev machine but
  is deliberately *not* used, because the grader image may not have it.)
- All news data is embedded in the file; nothing is fetched at runtime.
- Output file is chmod 0644; output dir is created if missing.

## Local checks (measured, 4 Dec 2026 ~14:12 WIB)

Run twice, exactly as the grader does (`python3 -P -s main.py`, with
`MAKEFUN_OUTPUT_DIR` pointed at two empty dirs):

| Check | Result |
|---|---|
| Run 1 hash (SHA-256) | `758b0ab8d00f890098453be3db3f205384b8602745e9efb0c1d7d2311b410c24` |
| Run 2 hash (SHA-256) | `758b0ab8d00f890098453be3db3f205384b8602745e9efb0c1d7d2311b410c24` — **identical** |
| Size | **17,797 bytes** (limit 1 MiB) |
| Dimensions | **1024×1024** (limit 1024×1024) |
| Format | PNG, RGB |
| Exit code | 0 both runs |
| Visual check | Masthead, 4 cards, ticker, footer all render; no clipped text (ticker was shortened after a first render clipped "BITCOIN SLIDES") |

A rendered copy of the verified output is kept here as `entry.png`
(same SHA-256 as the two test runs).

## Honest weaknesses

- The image is **drawn vector art + bitmap text, not photography**. Against
  entries with real photos it looks like a newspaper front page, which is a
  deliberate style choice — but a judge that rewards photographic realism
  will rank it lower.
- The bitmap font is blocky at large sizes; headlines are readable but not
  elegant.
- Only 4 stories + a ticker; a denser page could summarise more of the day.
- No judge score can be claimed locally — the winner is decided by pairwise
  AI comparison. Criteria met: correct date, real 4 Dec 2026 stories with
  named sources, deterministic, within size/dimension limits.

## How to submit (exact steps)

1. Create a **new public GitHub repo** under `officialtirmawati`, e.g.
   `news-image-20261204`.
2. Commit these files to its root: `main.py`, `README.md`, `LICENSE` (MIT).
   (`entry.png` is generated output — do not commit it; the grader rebuilds
   it. It is kept here only as a local reference.)
   Note the commit SHA (40 chars).
3. Bundle the agent sessions that built this entry with the make.fun kit:
   `node cli/makefun.mjs bundle` (from inside the unpacked kit).
4. Open https://make.fun/bounty/news-image-20261204 and submit:
   `repo_url` = repo URL, `commit_sha` = commit SHA, `bundle` = transcript
   bundle `.tar.gz`.
5. Submit before **6 Dec 2026, 07:00 WIB**.
