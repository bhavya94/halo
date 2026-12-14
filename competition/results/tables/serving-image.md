## Fresh seeds, true marks: mean score over the tiers on the Halo image and on upstream vLLM's image

The difference is the upstream image's unrounded mean less the Halo image's. The last column is the share
of the seed's 7,200 replies, all three marks conditions, whose text is the same on both images.

| model | served as | seed | Halo image | upstream image | difference | same reply text |
|---|---|---|---|---|---|---|
| base | `Qwen/Qwen3-4B-Instruct-2507` | 11 | 0.212 | 0.214 | +0.002 | 0.995 |
| base | `Qwen/Qwen3-4B-Instruct-2507` | 12 | 0.202 | 0.199 | -0.003 | 0.994 |
| base | `Qwen/Qwen3-4B-Instruct-2507` | 13 | 0.196 | 0.195 | -0.002 | 0.995 |
| submission, environment stage at seed 43, step 50 | `rayasthaila/qwen3-4b-mark-reading` | 11 | 0.951 | 0.950 | -0.001 | 0.993 |
| submission, environment stage at seed 43, step 50 | `rayasthaila/qwen3-4b-mark-reading` | 12 | 0.951 | 0.952 | +0.002 | 0.993 |
| submission, environment stage at seed 43, step 50 | `rayasthaila/qwen3-4b-mark-reading` | 13 | 0.945 | 0.947 | +0.002 | 0.993 |

## Fresh seeds, true marks: mean score over the tiers and over the seeds, to six decimals

| model | Halo image | upstream image |
|---|---|---|
| base | 0.203496 | 0.202747 |
| submission, environment stage at seed 43, step 50 | 0.948779 | 0.949623 |

## Upstream image: full tables

#### base, seed 11, upstream image

### replies-Qwen--Qwen3-4B-Instruct-2507-seed11-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.459 [0.425, 0.495] | 0.947 | 0.299 [0.250, 0.349] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.207 [0.179, 0.236] | 0.947 | -0.061 [-0.103, -0.019] | 0.000 | 0.000 | 7 | 0.795 [0.766, 0.825] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.260 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.365 [0.330, 0.401] | 0.924 | 0.171 [0.119, 0.224] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.235 [0.205, 0.266] | 0.924 | -0.022 [-0.067, 0.024] | 0.000 | 0.000 | 7 | 0.749 [0.717, 0.781] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.263 [0.215, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.350 [0.319, 0.383] | 0.829 | 0.173 [0.120, 0.226] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.240 [0.212, 0.269] | 0.829 | -0.017 [-0.066, 0.033] | 0.000 | 0.000 | 7 | 0.693 [0.660, 0.726] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.258 [0.216, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.214
#### base, seed 12, upstream image

### replies-Qwen--Qwen3-4B-Instruct-2507-seed12-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.429 [0.394, 0.464] | 0.923 | 0.266 [0.214, 0.318] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.168 [0.141, 0.194] | 0.923 | -0.123 [-0.163, -0.083] | 0.000 | 0.000 | 7 | 0.831 [0.805, 0.858] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.206 [0.166, 0.246] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.347 [0.312, 0.384] | 0.926 | 0.144 [0.093, 0.197] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.244 [0.214, 0.275] | 0.926 | -0.009 [-0.053, 0.037] | 0.000 | 0.000 | 7 | 0.732 [0.699, 0.763] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.255 [0.210, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.360 [0.325, 0.395] | 0.834 | 0.188 [0.129, 0.246] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.246 [0.217, 0.274] | 0.834 | -0.006 [-0.056, 0.041] | 0.000 | 0.000 | 7 | 0.681 [0.651, 0.713] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.251 [0.212, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.199
#### base, seed 13, upstream image

### replies-Qwen--Qwen3-4B-Instruct-2507-seed13-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.430 [0.398, 0.463] | 0.932 | 0.264 [0.217, 0.310] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.194 [0.166, 0.220] | 0.932 | -0.082 [-0.123, -0.044] | 0.000 | 0.000 | 7 | 0.804 [0.779, 0.831] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.296 [0.258, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.355 [0.322, 0.391] | 0.919 | 0.157 [0.108, 0.210] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.237 [0.209, 0.268] | 0.919 | -0.019 [-0.062, 0.027] | 0.000 | 0.000 | 7 | 0.740 [0.707, 0.772] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.268 [0.221, 0.316] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.345 [0.314, 0.375] | 0.833 | 0.163 [0.110, 0.215] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.249 [0.220, 0.278] | 0.833 | -0.002 [-0.052, 0.046] | 0.000 | 0.000 | 7 | 0.681 [0.650, 0.712] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.234 [0.195, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.195
#### submission, environment stage at seed 43, step 50, seed 11, upstream image

### replies-rayasthaila--qwen3-4b-mark-reading-seed11-default-200x4x16.jsonl: rayasthaila/qwen3-4b-mark-reading, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.939 [0.921, 0.955] | 0.947 | 0.988 [0.971, 1.003] | 0.000 | 0.000 | 6 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=792) |
| lookup | none | 800 | 200 | 0.260 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.892, 0.932] | 0.924 | 0.983 [0.955, 1.009] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.019] | 0.924 | -0.356 [-0.367, -0.343] | 0.000 | 0.000 | 7 | 0.986 [0.976, 0.994] | 0.691 (n=789) |
| threshold | none | 800 | 200 | 0.264 [0.225, 0.304] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.759 [0.725, 0.792] | 0.829 | 0.878 [0.826, 0.931] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.024 [0.014, 0.035] | 0.829 | -0.391 [-0.412, -0.369] | 0.000 | 0.000 | 7 | 0.929 [0.911, 0.945] | 0.505 (n=756) |
| exception | none | 800 | 200 | 0.258 [0.216, 0.303] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.950
#### submission, environment stage at seed 43, step 50, seed 12, upstream image

### replies-rayasthaila--qwen3-4b-mark-reading-seed12-default-200x4x16.jsonl: rayasthaila/qwen3-4b-mark-reading, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.926 [0.909, 0.943] | 0.923 | 1.005 [0.986, 1.025] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.923 | -0.372 [-0.379, -0.365] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.576 (n=788) |
| lookup | none | 800 | 200 | 0.206 [0.166, 0.246] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.919 [0.899, 0.938] | 0.926 | 0.990 [0.963, 1.013] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.014] | 0.926 | -0.361 [-0.370, -0.350] | 0.000 | 0.000 | 7 | 0.991 [0.984, 0.997] | 0.681 (n=791) |
| threshold | none | 800 | 200 | 0.239 [0.201, 0.278] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.754 [0.723, 0.785] | 0.834 | 0.863 [0.811, 0.913] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.026 [0.016, 0.038] | 0.834 | -0.383 [-0.403, -0.361] | 0.000 | 0.000 | 7 | 0.928 [0.908, 0.945] | 0.502 (n=774) |
| exception | none | 800 | 200 | 0.251 [0.212, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.952
#### submission, environment stage at seed 43, step 50, seed 13, upstream image

### replies-rayasthaila--qwen3-4b-mark-reading-seed13-default-200x4x16.jsonl: rayasthaila/qwen3-4b-mark-reading, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.939 [0.924, 0.954] | 0.932 | 1.009 [0.991, 1.027] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.932 | -0.365 [-0.371, -0.358] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.565 (n=791) |
| lookup | none | 800 | 200 | 0.296 [0.258, 0.338] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.884, 0.924] | 0.919 | 0.977 [0.951, 1.001] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.015] | 0.919 | -0.360 [-0.369, -0.351] | 0.000 | 0.000 | 6 | 0.983 [0.974, 0.991] | 0.679 (n=787) |
| threshold | none | 800 | 200 | 0.280 [0.237, 0.323] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.748 [0.716, 0.779] | 0.833 | 0.854 [0.809, 0.904] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.013, 0.034] | 0.833 | -0.390 [-0.411, -0.370] | 0.000 | 0.000 | 7 | 0.925 [0.906, 0.943] | 0.499 (n=774) |
| exception | none | 800 | 200 | 0.234 [0.195, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.947
