# Ladybug at Dawn

A deterministic offline Python entry that writes a finished 1024×1024 portrait — a ginger kitten in a cream knitted nest reaching gently toward a ladybug in warm dawn light — byte-for-byte to `/output/entry.png`.

## Run

```bash
python3 main.py
```

For a local grader-style sandbox choose an empty output directory:

```bash
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The entrypoint uses only the Python standard library. The shipped artifact is JPEG data at the required `entry.png` path, which the competition rules expressly permit; it is 1024×1024 and below the 1 MiB gate. `render_artwork.py` documents the local finishing pass used to prepare the shipped artwork.

[![make.fun · u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![rank](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/verrysimatupang99/makefun-kitten-12030412/rank.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![reward](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/verrysimatupang99/makefun-kitten-12030412/reward.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
