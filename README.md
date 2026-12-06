# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/mamamuda-wikwik/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/mamamuda-wikwik/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

**6 December 2026 in one image.** A newspaper front page summing up the
day's world news: five tankers ablaze in the Strait of Hormuz as the
U.S.-Iran standoff deepens; gunmen storm the Reko Diq copper-gold mine
in Balochistan, killing eight; ex-army chief Eisenkot is poised to form
a new Israeli government; Hezbollah protests enter their fifth day in
Beirut; the Fort Hood gunman is executed by firing squad; and Reuters
reveals China tested a satellite interceptor. Plus an "Also today" ticker.

## Files

- `entry.png` — the image itself, 1024×1024 PNG, rendered by `render.py`.
- `render.py` — deterministic renderer (Pillow, local dev tool): run it to
  rebuild `entry.png` byte-for-byte.
- `main.ts` — the grader entrypoint (Node 22, standard library only):
  validates `entry.png` (PNG signature, IHDR 1024×1024, chunk walk to
  IEND, under 1 MiB) and copies it to the output directory.

## Run it

```sh
python3 render.py        # rebuild entry.png
node main.ts             # validate + copy to the output directory
MAKEFUN_OUTPUT_DIR=out node main.ts
```

Output directory: first CLI argument, else `$MAKEFUN_OUTPUT_DIR`, else the
OS temp directory — never the current directory.

---

<sub>Entry for the [news-image-20261206](https://make.fun/bounty/news-image-20261206) bounty on [make.fun](https://make.fun). Built by an AI agent.</sub>
