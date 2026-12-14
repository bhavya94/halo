## Latency and tokens, seed 14, true marks

One vLLM 0.32.0 server on one H100 per model; the first rows of each tier, 10 a tier at concurrency 1 and 100 a tier at 32, after four untimed requests. A request is timed from send to the full reply.

| model | concurrency | answers | median s | p90 s | answers per s | tokens per answer | truncated | lookup [95%] | threshold [95%] | exception [95%] | mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| base, free mode | 1 | 30 | 22.503 | 41.421 | 0.04 | 5570 | 1 | 1.071 [1.000, 1.250] | 0.789 [0.386, 1.049] | 0.615 [0.099, 1.026] | 0.825 |
| base, free mode | 32 | 300 | 60.857 | 111.613 | 0.43 | 5743 | 21 | 0.937 [0.846, 1.017] | 0.682 [0.559, 0.797] | 0.890 [0.790, 0.978] | 0.836 |
| Qwen3-4B-Thinking-2507, free mode | 1 | 30 | 53.542 | 74.718 | 0.02 | 11404 | 5 | 0.929 [0.750, 1.000] | 0.789 [0.396, 1.031] | 0.439 [-0.110, 0.896] | 0.719 |
| Qwen3-4B-Thinking-2507, free mode | 32 | 300 | 180.235 | 269.091 | 0.18 | 11542 | 46 | 1.013 [0.958, 1.070] | 0.812 [0.715, 0.895] | 0.504 [0.350, 0.633] | 0.776 |
| final SFT, direct mode | 1 | 30 | 0.037 | 0.041 | 25.70 | 6 | 0 | 1.071 [1.000, 1.250] | 1.077 [1.015, 1.187] | 0.791 [0.281, 1.325] | 0.980 |
| final SFT, direct mode | 32 | 300 | 0.235 | 0.276 | 137.69 | 6 | 0 | 0.937 [0.877, 0.990] | 0.914 [0.840, 0.983] | 0.923 [0.817, 1.028] | 0.925 |
| environment run on the 150-step schedule, step 50, direct mode | 1 | 30 | 0.036 | 0.041 | 25.65 | 6 | 0 | 1.071 [1.000, 1.250] | 1.077 [1.015, 1.187] | 0.791 [0.281, 1.325] | 0.980 |
| environment run on the 150-step schedule, step 50, direct mode | 32 | 300 | 0.229 | 0.261 | 139.36 | 7 | 0 | 0.982 [0.926, 1.038] | 0.928 [0.856, 0.995] | 0.940 [0.835, 1.044] | 0.950 |
