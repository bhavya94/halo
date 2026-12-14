## Reproduce runs

`bash competition/reproduce.sh` on one H100 in the Hopper image, against the run it reproduces. Dev scores of both are
in `dev.md`.

| recipe | rows sha256, reproduced = trained | steps | train_runtime, trained | train_runtime, reproduced | output tokens seen, both |
|---|---|---|---|---|---|
| stage 1, `qwen3-4b-mark-reading-lora.yaml` | `sft-seed2.jsonl`: `cdd4bc3fa32ec9647455bb9bad784a7546d3709525c1f9359bbdea02cb306bc9` | 556 | 2,418 s | 2,379 s | 451,597 |
| final SFT, `qwen3-4b-mark-reading-replay-lora.yaml` | `sft-seed2.jsonl`: `cdd4bc3fa32ec9647455bb9bad784a7546d3709525c1f9359bbdea02cb306bc9`, `replay-seed2.jsonl`: `58f7f446e7fcc132e9ae7fcbb97247d8eb5af4531d4aa2d3b24301b5d1bb623f` | 671 | 2,973 s | 3,009 s | 3,827,342 |
