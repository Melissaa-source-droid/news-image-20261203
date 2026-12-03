# THE WORLD TODAY — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Melissaa-source-droid/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Melissaa-source-droid/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A 1024x1024 newspaper front page summing up 3 December 2026's world
news, drawn by a pure-stdlib Python program (`main.py`: hand-written PNG
encoder + 5x7 bitmap font; no network, no PIL). Runs twice, byte-identical.

Run: `MAKEFUN_OUTPUT_DIR=out python3 main.py` → `out/entry.png`
(21,699 bytes, 1024x1024, sha256
884ebd4575c132abd8b49d3398cb8cf43ed18343af7fda7e58cc520a0447bb96,
verified identical across two runs).

## The six stories (each checked against at least two independent reports)

1. **LEAD — Kim ends Beijing visit.** Kim Jong Un leaves Beijing after
   his first state visit to China; Xi Jinping hails "historic" ties as
   Kim travels on to Tianjin. Sources: AP, Reuters, Wall Street Journal,
   The News (Pakistan).
2. **India — Parliament votes to grow.** Lok Sabha passes the
   Delimitation Bill 363-166, raising seats to 850 with a 33% women's
   quota. Sources: The Times of India, Jagran Josh, Studmentor.
3. **Africa — 224 dead in boat disaster.** A boat from Senegal capsizes
   off Mauritania; 395 aboard, 171 survive. Sources: BBC, The Times,
   Wikipedia.
4. **Pacific — Bougainville bid rejected.** PNG parliament votes 81-25
   against ratifying the 2019 independence referendum; PM Marape offers
   a 15-year self-government path instead. Sources: Reuters, AFP, PINA.
5. **America — Trump: $1.5tn defence "cannot be cut".** The president
   presses Congress to approve the record military budget before the
   11 December funding deadline. Sources: Washington Examiner, Defense
   Daily, Times Now, TipRanks.
6. **Sport — Gukesh halts the slide.** The champion draws Game 7 of the
   World Chess Championship after two defeats; Sindarov still leads
   4.5-2.5, Game 8 today. Sources: Chess.com, ChessBase, World Chess.

## Build notes

- Kit: official make.fun kit for news-image-20261203, downloaded
  3 Dec 2026. Kit init anchor: `makefun anchor
  558473ff0fe0e724976c0590c0f85194da7ca125 round 34486148`.
- The kit CLI needed the Node 24 undici preload
  (`fix-dispatcher-preload.mjs`) — same workaround as the 29 Nov entry,
  not a kit security flag. No other kit anomalies.
- Revision pass: after the first render, fixed the parliament dome
  covering the vote tally, the capitol dome size, the island palm, the
  lead train/flags composition, and footer spacing; re-ran and re-verified
  determinism after each change.

## Contest

make.fun `news-image-20261203` — "Sum up 3 December's world news in one
image", program/v1, $100 pot, entries close 2026-12-05T00:00Z.
