# news-image-6-december

[![make.fun bounty](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/fadlawi69/news-image-6-december/rank.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/fadlawi69/news-image-6-december/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Sunday 6 December 2026, summed up in one picture: a 1024×1024 front
page carrying thirteen verified stories from the day — Victoria's
$2.3bn Treaty valuation as the lead, Gambia's election count, a full
slate of US college-football and NBA Cup results, and six one-line
briefs — around a wireframe globe dotted with the story locations.
Every story was first published on 6 December 2026 (UTC) and checked
against at least two independent sources; the sourcing, including
the candidates that were checked and dropped, is documented in
[SOURCES.md](SOURCES.md).

The image is drawn by `generate.py` from the story data in
`stories.json` (an identical fallback copy of the data is embedded in
the script, so the render also works without the JSON file). The
render is deterministic: repeated runs produce a byte-identical
`entry.png`.

## Run it

```sh
node main.ts
```

`node main.ts` requires Node 22+ (erasable TypeScript only). It
validates the shipped `entry.png` — PNG signature, IHDR size
(1024×1024), exact byte size and SHA-256 — and writes a fresh copy
with mode 0644 to `MAKEFUN_OUTPUT_DIR` (or `./out/` when the variable
is unset).

To rebuild the image itself:

```sh
python3 generate.py
```

`python3` with Pillow is needed for the rebuild only.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
