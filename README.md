# news-26-b160-numbers

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b160-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b160-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026** — 50 stories in layout V156: masthead, DATE CHECK strip (seven stories deliberately left out because they happened on other days), three hero bands stacked on the left (Macy's 100th parade postponed by storm; IRGC claims two tankers hit by mines in the Strait of Hormuz; Trump tariff salvo sparks a market rebound) with the world map and PIN INDEX in the right column, 10 cards in 2 rows x 5, an ALSO band of 37 more stories in 3 columns, a timeline strip and a footer.

Every hero, card and ALSO item carries a literal tag: `[C]` confirmed, `[R]` reported, `[CL]` claim or 25 Nov event. The image is rendered at build time by `gen.py` (Pillow) and committed as `entry.png`; `main.py` is standard-library-only and just copies those bytes to the output directory.

## Run it

```sh
python3 gen.py            # re-render entry.png (all asserts must pass)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Verification

- `entry.png`: 1024x1024, 184865 bytes, sha256 `eab2851f8e4e143713346bc758c4a04493492e4a49b7fe6b317764754e47f094`
- 50 stories (3 heroes + 10 cards + 37 ALSO), 8 map pins, 10 regions
- Render is deterministic (same sha256 on repeat runs); 6/6 negative tests caught (pin overlap, pin at sea, forbidden DATE CHECK text, 3-line deck, untagged ALSO item, 25 Nov item without [CL])
- Stdlib-venv simulation passed: fresh venv without Pillow, different cwd, empty output dir, read-only repo copy, exit 0, identical sha256
- Wallet: `57Quer2KCC5zJbkohpcT4FcTAMnsweWUpc6RZnWwBagT`, anchor round 34326872

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
