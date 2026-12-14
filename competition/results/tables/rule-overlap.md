## Eval rules that are also training rules (200 rules a tier per seed)

| eval seed | lookup: SFT rules / any training draw | threshold: SFT rules / any training draw | exception: SFT rules / any training draw |
|---|---|---|---|
| 0 | 19 / 38 | 200 / 200 | 2 / 4 |
| 1 | 22 / 32 | 200 / 200 | 1 / 1 |
| 3 | 24 / 37 | 200 / 200 | 0 / 1 |
| 4 | 18 / 31 | 200 / 200 | 2 / 3 |
| 5 | 22 / 41 | 200 / 200 | 1 / 2 |
| 11 | 20 / 40 | 200 / 200 | 0 / 0 |
| 12 | 26 / 39 | 200 / 200 | 1 / 1 |
| 13 | 18 / 34 | 200 / 200 | 1 / 2 |
| 15 | 30 / 43 | 200 / 200 | 2 / 4 |

## final SFT, true marks on seeds 11, 12, 13: accuracy by whether the rule is an SFT rule

| tier | items of SFT rules | accuracy | other items | accuracy |
|---|---|---|---|---|
| lookup | 256 | 0.934 | 2144 | 0.940 |
| threshold | 2400 | 0.912 | 0 | none |
| exception | 8 | 0.750 | 2392 | 0.751 |
