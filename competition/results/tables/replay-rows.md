## Replay rows, by source

Written by `prepare_mark_reading_replay.py` with the command in `examples/sft/qwen3/qwen3-4b-mark-reading-replay-lora.yaml`.
The final rows were rewritten from the stored replies with `--exclude_ids`; the replies are those of the first pass.

| source | rows kept | replies cut at 2,048 tokens | rows over 4,096 tokens | kept replies calling a tool | tokens in the kept rows |
|---|---|---|---|---|---|
| xlam_irrelevance | 2,972 | 18 | 0 | 117 | 1,389,342 |
| hermes | 1,487 | 8 | 5 | 1,486 | 2,768,155 |
| ultrachat | 3,346 | 554 | 0 | 0 | 3,434,508 |

7,805 rows, sha256 `58f7f446e7fcc132e9ae7fcbb97247d8eb5af4531d4aa2d3b24301b5d1bb623f`. The first rows held 7,815, with
2,982 xLAM rows; the ten left out are listed in `overlap.md`.
