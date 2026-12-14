## Fresh seeds, true marks, score by tier

| model | seed | lookup [95%] | threshold [95%] | exception [95%] | mean |
|---|---|---|---|---|---|
| base | 11 | 0.299 [0.250, 0.350] | 0.173 [0.122, 0.226] | 0.164 [0.112, 0.218] | 0.212 |
| base | 12 | 0.268 [0.217, 0.321] | 0.146 [0.094, 0.199] | 0.193 [0.133, 0.252] | 0.202 |
| base | 13 | 0.267 [0.220, 0.313] | 0.159 [0.109, 0.212] | 0.163 [0.111, 0.215] | 0.196 |
| stage 1 | 11 | 1.009 [0.993, 1.025] | 0.983 [0.958, 1.007] | 0.906 [0.858, 0.955] | 0.966 |
| stage 1 | 12 | 0.998 [0.979, 1.017] | 0.999 [0.975, 1.022] | 0.910 [0.863, 0.953] | 0.969 |
| stage 1 | 13 | 0.995 [0.977, 1.011] | 0.991 [0.968, 1.015] | 0.884 [0.839, 0.930] | 0.957 |
| SFT at learning rate 2e-5, step 556 | 11 | 0.998 [0.982, 1.015] | 0.985 [0.958, 1.011] | 0.891 [0.839, 0.944] | 0.958 |
| SFT at learning rate 2e-5, step 556 | 12 | 1.020 [0.999, 1.042] | 0.997 [0.974, 1.020] | 0.888 [0.841, 0.935] | 0.968 |
| SFT at learning rate 2e-5, step 556 | 13 | 1.008 [0.990, 1.026] | 0.988 [0.964, 1.010] | 0.873 [0.830, 0.918] | 0.956 |
| SFT with the first replay rows, step 671 | 11 | 0.997 [0.980, 1.012] | 0.972 [0.943, 1.000] | 0.919 [0.871, 0.968] | 0.963 |
| SFT with the first replay rows, step 671 | 12 | 1.015 [0.994, 1.036] | 0.986 [0.961, 1.010] | 0.871 [0.823, 0.917] | 0.957 |
| SFT with the first replay rows, step 671 | 13 | 0.989 [0.972, 1.007] | 0.973 [0.949, 0.996] | 0.879 [0.833, 0.927] | 0.947 |
| final SFT, replay rows, step 671 | 11 | 0.997 [0.980, 1.013] | 0.982 [0.954, 1.009] | 0.876 [0.825, 0.929] | 0.951 |
| final SFT, replay rows, step 671 | 12 | 1.018 [0.999, 1.039] | 0.990 [0.965, 1.013] | 0.863 [0.811, 0.912] | 0.957 |
| final SFT, replay rows, step 671 | 13 | 1.009 [0.992, 1.027] | 0.980 [0.957, 1.005] | 0.845 [0.799, 0.894] | 0.945 |
| environment run on the 150-step schedule, step 50 | 11 | 0.993 [0.976, 1.008] | 0.989 [0.963, 1.014] | 0.868 [0.812, 0.922] | 0.950 |
| environment run on the 150-step schedule, step 50 | 12 | 1.000 [0.980, 1.019] | 0.988 [0.963, 1.011] | 0.845 [0.791, 0.895] | 0.944 |
| environment run on the 150-step schedule, step 50 | 13 | 1.000 [0.983, 1.018] | 0.977 [0.951, 1.001] | 0.834 [0.790, 0.881] | 0.937 |
| submission, environment stage at seed 43, step 50 | 11 | 0.984 [0.968, 0.999] | 0.983 [0.955, 1.009] | 0.885 [0.833, 0.938] | 0.951 |
| submission, environment stage at seed 43, step 50 | 12 | 1.002 [0.983, 1.021] | 0.988 [0.962, 1.012] | 0.863 [0.811, 0.913] | 0.951 |
| submission, environment stage at seed 43, step 50 | 13 | 1.013 [0.996, 1.031] | 0.977 [0.951, 1.001] | 0.845 [0.801, 0.896] | 0.945 |

## Fresh seeds, true marks: mean score over the tiers, by seed and over the seeds

The last column averages the three seeds' unrounded means, given to six decimals.

| model | seed 11 | seed 12 | seed 13 | mean over the seeds |
|---|---|---|---|---|
| base | 0.212 | 0.202 | 0.196 | 0.203496 |
| stage 1 | 0.966 | 0.969 | 0.957 | 0.963932 |
| SFT at learning rate 2e-5, step 556 | 0.958 | 0.968 | 0.956 | 0.960977 |
| SFT with the first replay rows, step 671 | 0.963 | 0.957 | 0.947 | 0.955716 |
| final SFT, replay rows, step 671 | 0.951 | 0.957 | 0.945 | 0.951080 |
| environment run on the 150-step schedule, step 50 | 0.950 | 0.944 | 0.937 | 0.943750 |
| submission, environment stage at seed 43, step 50 | 0.951 | 0.951 | 0.945 | 0.948779 |

## Fresh seeds, true marks: share of answers naming a route the marks rule out

| model | seed | lookup | threshold | exception |
|---|---|---|---|---|
| base | 11 | 0.537 | 0.576 | 0.569 |
| base | 12 | 0.564 | 0.581 | 0.547 |
| base | 13 | 0.559 | 0.585 | 0.566 |
| stage 1 | 11 | 0.000 | 0.009 | 0.076 |
| stage 1 | 12 | 0.000 | 0.006 | 0.068 |
| stage 1 | 13 | 0.000 | 0.011 | 0.060 |
| SFT at learning rate 2e-5, step 556 | 11 | 0.000 | 0.010 | 0.094 |
| SFT at learning rate 2e-5, step 556 | 12 | 0.000 | 0.006 | 0.084 |
| SFT at learning rate 2e-5, step 556 | 13 | 0.000 | 0.014 | 0.070 |
| SFT with the first replay rows, step 671 | 11 | 0.000 | 0.021 | 0.072 |
| SFT with the first replay rows, step 671 | 12 | 0.000 | 0.013 | 0.089 |
| SFT with the first replay rows, step 671 | 13 | 0.000 | 0.015 | 0.072 |
| final SFT, replay rows, step 671 | 11 | 0.000 | 0.015 | 0.092 |
| final SFT, replay rows, step 671 | 12 | 0.000 | 0.010 | 0.096 |
| final SFT, replay rows, step 671 | 13 | 0.000 | 0.015 | 0.084 |
| environment run on the 150-step schedule, step 50 | 11 | 0.000 | 0.014 | 0.096 |
| environment run on the 150-step schedule, step 50 | 12 | 0.000 | 0.011 | 0.100 |
| environment run on the 150-step schedule, step 50 | 13 | 0.000 | 0.015 | 0.089 |
| submission, environment stage at seed 43, step 50 | 11 | 0.000 | 0.015 | 0.091 |
| submission, environment stage at seed 43, step 50 | 12 | 0.000 | 0.011 | 0.101 |
| submission, environment stage at seed 43, step 50 | 13 | 0.000 | 0.016 | 0.090 |

## Full tables

#### base, seed 11

### replies-Qwen--Qwen3-4B-Instruct-2507-seed11-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.459 [0.425, 0.494] | 0.947 | 0.299 [0.250, 0.350] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.207 [0.177, 0.236] | 0.947 | -0.061 [-0.104, -0.020] | 0.000 | 0.000 | 7 | 0.795 [0.766, 0.825] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.260 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.366 [0.332, 0.403] | 0.924 | 0.173 [0.122, 0.226] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.235 [0.206, 0.266] | 0.924 | -0.022 [-0.066, 0.024] | 0.000 | 0.000 | 7 | 0.749 [0.717, 0.780] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.264 [0.216, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.345 [0.315, 0.378] | 0.829 | 0.164 [0.112, 0.218] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.242 [0.214, 0.273] | 0.829 | -0.013 [-0.062, 0.038] | 0.000 | 0.000 | 7 | 0.690 [0.658, 0.726] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.258 [0.216, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.212
#### base, seed 12

### replies-Qwen--Qwen3-4B-Instruct-2507-seed12-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.430 [0.395, 0.465] | 0.923 | 0.268 [0.217, 0.321] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.168 [0.141, 0.194] | 0.923 | -0.123 [-0.162, -0.083] | 0.000 | 0.000 | 7 | 0.831 [0.805, 0.857] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.206 [0.166, 0.246] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.349 [0.314, 0.385] | 0.926 | 0.146 [0.094, 0.199] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.242 [0.214, 0.273] | 0.926 | -0.011 [-0.054, 0.033] | 0.000 | 0.000 | 7 | 0.735 [0.703, 0.765] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.255 [0.210, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.362 [0.326, 0.399] | 0.834 | 0.193 [0.133, 0.252] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.247 [0.220, 0.276] | 0.834 | -0.004 [-0.052, 0.044] | 0.000 | 0.000 | 7 | 0.683 [0.653, 0.715] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.251 [0.212, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.202
#### base, seed 13

### replies-Qwen--Qwen3-4B-Instruct-2507-seed13-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.432 [0.400, 0.465] | 0.932 | 0.267 [0.220, 0.313] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.194 [0.166, 0.220] | 0.932 | -0.082 [-0.123, -0.044] | 0.000 | 0.000 | 7 | 0.804 [0.779, 0.831] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.296 [0.258, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.356 [0.323, 0.391] | 0.919 | 0.159 [0.109, 0.212] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.237 [0.209, 0.269] | 0.919 | -0.019 [-0.062, 0.028] | 0.000 | 0.000 | 7 | 0.740 [0.707, 0.771] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.269 [0.223, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.345 [0.314, 0.375] | 0.833 | 0.163 [0.111, 0.215] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.250 [0.221, 0.279] | 0.833 | 0.000 [-0.050, 0.049] | 0.000 | 0.000 | 7 | 0.680 [0.649, 0.711] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.234 [0.195, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.196
#### stage 1, seed 11

### replies-mark-reading-sft-seed2-checkpoint-556-seed11-default-200x4x16.jsonl: mark-reading-sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.954 [0.940, 0.968] | 0.947 | 1.009 [0.993, 1.025] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.269 [0.233, 0.306] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.894, 0.931] | 0.924 | 0.983 [0.958, 1.007] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.003, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 6 | 0.989 [0.981, 0.995] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.226 [0.194, 0.259] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.775 [0.745, 0.804] | 0.829 | 0.906 [0.858, 0.955] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.015 [0.006, 0.025] | 0.829 | -0.406 [-0.424, -0.386] | 0.000 | 0.000 | 7 | 0.935 [0.916, 0.953] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.266 [0.228, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.966
#### stage 1, seed 12

### replies-mark-reading-sft-seed2-checkpoint-556-seed12-default-200x4x16.jsonl: mark-reading-sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.921 [0.901, 0.938] | 0.923 | 0.998 [0.979, 1.017] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.923 | -0.370 [-0.378, -0.362] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.244 [0.206, 0.282] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.925 [0.906, 0.944] | 0.926 | 0.999 [0.975, 1.022] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.003 [0.000, 0.006] | 0.926 | -0.366 [-0.373, -0.359] | 0.000 | 0.000 | 7 | 0.994 [0.987, 0.999] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.246 [0.210, 0.285] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.781 [0.752, 0.809] | 0.834 | 0.910 [0.863, 0.953] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.029 [0.019, 0.041] | 0.834 | -0.379 [-0.399, -0.357] | 0.000 | 0.000 | 7 | 0.930 [0.913, 0.947] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.247 [0.210, 0.285] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.969
#### stage 1, seed 13

### replies-mark-reading-sft-seed2-checkpoint-556-seed13-default-200x4x16.jsonl: mark-reading-sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.912, 0.945] | 0.932 | 0.995 [0.977, 1.011] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.932 | -0.365 [-0.371, -0.358] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.237 [0.205, 0.273] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.914 [0.895, 0.931] | 0.919 | 0.991 [0.968, 1.015] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.919 | -0.364 [-0.372, -0.355] | 0.000 | 0.000 | 6 | 0.992 [0.986, 0.997] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.251 [0.216, 0.287] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.765 [0.734, 0.796] | 0.833 | 0.884 [0.839, 0.930] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.015 [0.007, 0.024] | 0.833 | -0.403 [-0.422, -0.384] | 0.000 | 0.000 | 7 | 0.948 [0.933, 0.963] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.220 [0.185, 0.261] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.957
#### SFT at learning rate 2e-5, step 556, seed 11

### replies---mnt--gate--merged--sft-lr2e-5-step556-seed11-default-200x4x16.jsonl: /mnt/gate/merged/sft-lr2e-5-step556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.946 [0.930, 0.963] | 0.947 | 0.998 [0.982, 1.015] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.255 [0.212, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.914 [0.892, 0.932] | 0.924 | 0.985 [0.958, 1.011] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.007 [0.003, 0.014] | 0.924 | -0.360 [-0.370, -0.349] | 0.000 | 0.000 | 7 | 0.986 [0.978, 0.994] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.224 [0.190, 0.258] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.766 [0.735, 0.796] | 0.829 | 0.891 [0.839, 0.944] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.015 [0.007, 0.024] | 0.829 | -0.406 [-0.424, -0.388] | 0.000 | 0.000 | 7 | 0.929 [0.911, 0.946] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.259 [0.221, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.958
#### SFT at learning rate 2e-5, step 556, seed 12

### replies---mnt--gate--merged--sft-lr2e-5-step556-seed12-default-200x4x16.jsonl: /mnt/gate/merged/sft-lr2e-5-step556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.936 [0.920, 0.953] | 0.923 | 1.020 [0.999, 1.042] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.923 | -0.372 [-0.379, -0.365] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.226 [0.186, 0.265] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.924 [0.904, 0.943] | 0.926 | 0.997 [0.974, 1.020] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.005 [0.001, 0.010] | 0.926 | -0.363 [-0.370, -0.354] | 0.000 | 0.000 | 7 | 0.990 [0.982, 0.996] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.242 [0.205, 0.279] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.769 [0.740, 0.797] | 0.834 | 0.888 [0.841, 0.935] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.024 [0.014, 0.035] | 0.834 | -0.387 [-0.406, -0.369] | 0.000 | 0.000 | 7 | 0.930 [0.913, 0.946] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.250 [0.214, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.968
#### SFT at learning rate 2e-5, step 556, seed 13

### replies---mnt--gate--merged--sft-lr2e-5-step556-seed13-default-200x4x16.jsonl: /mnt/gate/merged/sft-lr2e-5-step556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.938 [0.920, 0.953] | 0.932 | 1.008 [0.990, 1.026] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.003 [0.000, 0.006] | 0.932 | -0.363 [-0.370, -0.356] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.292 [0.256, 0.331] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.911 [0.891, 0.930] | 0.919 | 0.988 [0.964, 1.010] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.919 | -0.364 [-0.372, -0.355] | 0.000 | 0.000 | 6 | 0.991 [0.982, 0.997] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.246 [0.211, 0.282] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.759 [0.729, 0.787] | 0.833 | 0.873 [0.830, 0.918] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.020 [0.010, 0.030] | 0.833 | -0.395 [-0.414, -0.374] | 0.000 | 0.000 | 7 | 0.939 [0.923, 0.954] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.239 [0.201, 0.280] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.956
#### SFT with the first replay rows, step 671, seed 11

### replies---mnt--gate--merged--sft-replay-step671-seed11-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-step671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.945 [0.929, 0.960] | 0.947 | 0.997 [0.980, 1.012] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.259 [0.215, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.905 [0.882, 0.925] | 0.924 | 0.972 [0.943, 1.000] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.003, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 6 | 0.987 [0.980, 0.994] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.230 [0.198, 0.264] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.782 [0.755, 0.810] | 0.829 | 0.919 [0.871, 0.968] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.016 [0.009, 0.025] | 0.829 | -0.404 [-0.422, -0.385] | 0.000 | 0.000 | 7 | 0.927 [0.908, 0.946] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.258 [0.216, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.963
#### SFT with the first replay rows, step 671, seed 12

### replies---mnt--gate--merged--sft-replay-step671-seed12-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-step671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.932 [0.915, 0.949] | 0.923 | 1.015 [0.994, 1.036] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.923 | -0.372 [-0.379, -0.365] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.216 [0.175, 0.259] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.916 [0.896, 0.936] | 0.926 | 0.986 [0.961, 1.010] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.926 | -0.361 [-0.369, -0.352] | 0.000 | 0.000 | 6 | 0.990 [0.982, 0.996] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.260 [0.225, 0.299] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.759 [0.730, 0.787] | 0.834 | 0.871 [0.823, 0.917] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.025 [0.016, 0.035] | 0.834 | -0.385 [-0.404, -0.366] | 0.000 | 0.000 | 6 | 0.921 [0.903, 0.938] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.251 [0.212, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.957
#### SFT with the first replay rows, step 671, seed 13

### replies---mnt--gate--merged--sft-replay-step671-seed13-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-step671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.925 [0.907, 0.943] | 0.932 | 0.989 [0.972, 1.007] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.932 | -0.366 [-0.373, -0.360] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.295 [0.256, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.901 [0.881, 0.921] | 0.919 | 0.973 [0.949, 0.996] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.015] | 0.919 | -0.360 [-0.369, -0.350] | 0.000 | 0.000 | 6 | 0.983 [0.975, 0.992] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.230 [0.195, 0.265] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.762 [0.733, 0.792] | 0.833 | 0.879 [0.833, 0.927] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.013, 0.034] | 0.833 | -0.390 [-0.411, -0.370] | 0.000 | 0.000 | 6 | 0.929 [0.911, 0.946] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.234 [0.195, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.947
#### final SFT, replay rows, step 671, seed 11

### replies---mnt--gate--merged--sft-replay-final-671-seed11-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.945 [0.929, 0.960] | 0.947 | 0.997 [0.980, 1.013] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.260 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.911 [0.890, 0.931] | 0.924 | 0.982 [0.954, 1.009] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 6 | 0.989 [0.981, 0.995] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.261 [0.226, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.757 [0.724, 0.790] | 0.829 | 0.876 [0.825, 0.929] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.011, 0.031] | 0.829 | -0.395 [-0.414, -0.375] | 0.000 | 0.000 | 7 | 0.931 [0.914, 0.948] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.271 [0.235, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.951
#### final SFT, replay rows, step 671, seed 12

### replies---mnt--gate--merged--sft-replay-final-671-seed12-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.935 [0.917, 0.951] | 0.923 | 1.018 [0.999, 1.039] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.923 | -0.370 [-0.378, -0.362] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.206 [0.166, 0.246] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.919 [0.899, 0.939] | 0.926 | 0.990 [0.965, 1.013] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.005 [0.001, 0.010] | 0.926 | -0.363 [-0.370, -0.354] | 0.000 | 0.000 | 6 | 0.991 [0.984, 0.997] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.253 [0.219, 0.287] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.754 [0.723, 0.784] | 0.834 | 0.863 [0.811, 0.912] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.026 [0.016, 0.037] | 0.834 | -0.383 [-0.403, -0.361] | 0.000 | 0.000 | 7 | 0.926 [0.908, 0.944] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.245 [0.210, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.957
#### final SFT, replay rows, step 671, seed 13

### replies---mnt--gate--merged--sft-replay-final-671-seed13-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.939 [0.924, 0.954] | 0.932 | 1.009 [0.992, 1.027] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.932 | -0.365 [-0.371, -0.358] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.296 [0.258, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.906 [0.886, 0.925] | 0.919 | 0.980 [0.957, 1.005] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.015] | 0.919 | -0.360 [-0.369, -0.351] | 0.000 | 0.000 | 6 | 0.985 [0.976, 0.992] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.254 [0.219, 0.290] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.743 [0.711, 0.774] | 0.833 | 0.845 [0.799, 0.894] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.013, 0.034] | 0.833 | -0.390 [-0.411, -0.370] | 0.000 | 0.000 | 7 | 0.929 [0.910, 0.946] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.246 [0.209, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.945
#### environment run on the 150-step schedule, step 50, seed 11

### replies---mnt--gate--merged--mr-env-full-50-seed11-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.943 [0.925, 0.959] | 0.947 | 0.993 [0.976, 1.008] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.260 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.916 [0.896, 0.935] | 0.924 | 0.989 [0.963, 1.014] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 7 | 0.987 [0.980, 0.994] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.265 [0.215, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.752 [0.719, 0.785] | 0.829 | 0.868 [0.812, 0.922] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.020 [0.010, 0.031] | 0.829 | -0.397 [-0.418, -0.377] | 0.000 | 0.000 | 7 | 0.931 [0.914, 0.948] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.258 [0.216, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.950
#### environment run on the 150-step schedule, step 50, seed 12

### replies---mnt--gate--merged--mr-env-full-50-seed12-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.922 [0.904, 0.939] | 0.923 | 1.000 [0.980, 1.019] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.923 | -0.372 [-0.379, -0.365] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.206 [0.166, 0.246] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.917 [0.897, 0.936] | 0.926 | 0.988 [0.963, 1.011] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.014] | 0.926 | -0.361 [-0.370, -0.350] | 0.000 | 0.000 | 7 | 0.989 [0.981, 0.995] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.263 [0.215, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.744 [0.710, 0.776] | 0.834 | 0.845 [0.791, 0.895] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.025 [0.015, 0.036] | 0.834 | -0.385 [-0.405, -0.365] | 0.000 | 0.000 | 7 | 0.928 [0.909, 0.946] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.251 [0.212, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.944
#### environment run on the 150-step schedule, step 50, seed 13

### replies---mnt--gate--merged--mr-env-full-50-seed13-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.932 [0.916, 0.949] | 0.932 | 1.000 [0.983, 1.018] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.932 | -0.365 [-0.371, -0.358] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.296 [0.258, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.882, 0.924] | 0.919 | 0.977 [0.951, 1.001] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.919 | -0.364 [-0.372, -0.355] | 0.000 | 0.000 | 6 | 0.985 [0.976, 0.992] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.274 [0.226, 0.324] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.736 [0.706, 0.767] | 0.833 | 0.834 [0.790, 0.881] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.011, 0.031] | 0.833 | -0.393 [-0.413, -0.373] | 0.000 | 0.000 | 7 | 0.930 [0.912, 0.947] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.234 [0.195, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.937
#### submission, environment stage at seed 43, step 50, seed 11

### replies---mnt--gate--merged--mr-env-seed43-50-seed11-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.936 [0.919, 0.953] | 0.947 | 0.984 [0.968, 0.999] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.260 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.892, 0.932] | 0.924 | 0.983 [0.955, 1.009] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.019] | 0.924 | -0.356 [-0.367, -0.343] | 0.000 | 0.000 | 7 | 0.986 [0.976, 0.994] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.263 [0.224, 0.301] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.762 [0.729, 0.796] | 0.829 | 0.885 [0.833, 0.938] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.013, 0.034] | 0.829 | -0.393 [-0.414, -0.371] | 0.000 | 0.000 | 7 | 0.929 [0.911, 0.945] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.258 [0.216, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.951
#### submission, environment stage at seed 43, step 50, seed 12

### replies---mnt--gate--merged--mr-env-seed43-50-seed12-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.924 [0.906, 0.940] | 0.923 | 1.002 [0.983, 1.021] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.923 | -0.372 [-0.379, -0.365] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.206 [0.166, 0.246] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.917 [0.897, 0.936] | 0.926 | 0.988 [0.962, 1.012] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.014] | 0.926 | -0.361 [-0.370, -0.350] | 0.000 | 0.000 | 7 | 0.991 [0.984, 0.997] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.240 [0.204, 0.278] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.754 [0.723, 0.785] | 0.834 | 0.863 [0.811, 0.913] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.028 [0.018, 0.040] | 0.834 | -0.381 [-0.402, -0.359] | 0.000 | 0.000 | 7 | 0.925 [0.906, 0.943] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.251 [0.212, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.951
#### submission, environment stage at seed 43, step 50, seed 13

### replies---mnt--gate--merged--mr-env-seed43-50-seed13-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.941 [0.926, 0.956] | 0.932 | 1.013 [0.996, 1.031] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.932 | -0.365 [-0.371, -0.358] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.296 [0.258, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.884, 0.924] | 0.919 | 0.977 [0.951, 1.001] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.015] | 0.919 | -0.360 [-0.369, -0.351] | 0.000 | 0.000 | 6 | 0.983 [0.974, 0.991] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.279 [0.236, 0.321] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.743 [0.711, 0.774] | 0.833 | 0.845 [0.801, 0.896] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.013, 0.034] | 0.833 | -0.390 [-0.411, -0.370] | 0.000 | 0.000 | 7 | 0.928 [0.908, 0.945] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.234 [0.195, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.945
