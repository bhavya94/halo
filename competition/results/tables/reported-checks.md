## Gate, held-out names and held-out job, true marks

| check | model | lookup [95%] | threshold [95%] | exception [95%] | mean |
|---|---|---|---|---|---|
| gate, seed 1 | base | 0.268 [0.215, 0.318] | 0.153 [0.102, 0.207] | 0.188 [0.121, 0.248] | 0.203 |
| gate, seed 1 | stage 1 | 0.999 [0.981, 1.019] | 0.973 [0.950, 0.997] | 0.837 [0.790, 0.884] | 0.937 |
| gate, seed 1 | final SFT | 0.999 [0.981, 1.018] | 0.971 [0.948, 0.995] | 0.809 [0.759, 0.857] | 0.927 |
| gate, seed 1 | environment run on the 150-step schedule, step 50 | 1.003 [0.986, 1.020] | 0.975 [0.951, 1.000] | 0.816 [0.761, 0.866] | 0.931 |
| gate, seed 1 | submission, environment stage at seed 43, step 50 | 1.006 [0.988, 1.026] | 0.971 [0.948, 0.995] | 0.814 [0.762, 0.864] | 0.930 |
| gate with 8 attempts, seed 1 | base | 0.224 [0.167, 0.280] | 0.127 [0.072, 0.184] | 0.084 [0.007, 0.160] | 0.145 |
| gate with 8 attempts, seed 1 | stage 1 | 0.983 [0.940, 1.027] | 0.994 [0.953, 1.033] | 0.885 [0.798, 0.973] | 0.954 |
| gate with 8 attempts, seed 1 | final SFT | 1.008 [0.965, 1.052] | 0.963 [0.924, 1.004] | 0.837 [0.755, 0.922] | 0.936 |
| gate with 8 attempts, seed 1 | environment run on the 150-step schedule, step 50 | 1.018 [0.972, 1.065] | 0.974 [0.934, 1.013] | 0.834 [0.753, 0.920] | 0.942 |
| gate with 8 attempts, seed 1 | submission, environment stage at seed 43, step 50 | 0.993 [0.947, 1.037] | 0.965 [0.924, 1.006] | 0.861 [0.775, 0.952] | 0.940 |
| held-out names, seed 4 | base | 0.281 [0.237, 0.327] | 0.197 [0.140, 0.254] | 0.245 [0.189, 0.299] | 0.241 |
| held-out names, seed 4 | stage 1 | 1.010 [0.992, 1.027] | 0.989 [0.966, 1.012] | 0.878 [0.833, 0.921] | 0.959 |
| held-out names, seed 4 | final SFT | 1.008 [0.990, 1.026] | 0.980 [0.958, 1.003] | 0.833 [0.783, 0.880] | 0.940 |
| held-out names, seed 4 | environment run on the 150-step schedule, step 50 | 1.013 [0.995, 1.032] | 0.978 [0.954, 1.001] | 0.841 [0.792, 0.888] | 0.944 |
| held-out names, seed 4 | submission, environment stage at seed 43, step 50 | 1.011 [0.993, 1.031] | 0.982 [0.958, 1.005] | 0.833 [0.780, 0.880] | 0.942 |
| held-out job (support tickets), seed 5 | base | 0.327 [0.271, 0.385] | 0.247 [0.187, 0.306] | 0.198 [0.141, 0.260] | 0.257 |
| held-out job (support tickets), seed 5 | stage 1 | 1.008 [0.987, 1.030] | 0.977 [0.952, 1.004] | 0.772 [0.721, 0.826] | 0.919 |
| held-out job (support tickets), seed 5 | final SFT | 0.965 [0.938, 0.993] | 0.923 [0.891, 0.954] | 0.714 [0.652, 0.771] | 0.867 |
| held-out job (support tickets), seed 5 | environment run on the 150-step schedule, step 50 | 0.969 [0.942, 0.996] | 0.925 [0.893, 0.957] | 0.716 [0.657, 0.777] | 0.870 |
| held-out job (support tickets), seed 5 | submission, environment stage at seed 43, step 50 | 0.969 [0.941, 0.997] | 0.927 [0.895, 0.957] | 0.720 [0.660, 0.778] | 0.872 |

## Full tables

#### gate, seed 1, base

### gate-direct.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.431 [0.394, 0.466] | 0.927 | 0.268 [0.215, 0.318] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.181 [0.158, 0.207] | 0.927 | -0.102 [-0.137, -0.063] | 0.000 | 0.000 | 7 | 0.819 [0.793, 0.844] | 0.566 (n=792) |
| lookup | none | 800 | 200 | 0.258 [0.216, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.352 [0.318, 0.389] | 0.919 | 0.153 [0.102, 0.207] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.235 [0.206, 0.265] | 0.919 | -0.022 [-0.066, 0.022] | 0.000 | 0.000 | 7 | 0.752 [0.723, 0.781] | 0.682 (n=791) |
| threshold | none | 800 | 200 | 0.250 [0.204, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.359 [0.320, 0.395] | 0.829 | 0.188 [0.121, 0.248] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.268 [0.233, 0.301] | 0.829 | 0.030 [-0.030, 0.087] | 0.000 | 0.000 | 7 | 0.684 [0.649, 0.721] | 0.507 (n=767) |
| exception | none | 800 | 200 | 0.254 [0.214, 0.295] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.203
#### gate, seed 1, stage 1

### replies-mark-reading-sft-seed2-checkpoint-556-seed1-default-200x4x16.jsonl: mark-reading-sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.926 [0.907, 0.945] | 0.927 | 0.999 [0.981, 1.019] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.927 | -0.369 [-0.377, -0.363] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.566 (n=792) |
| lookup | none | 800 | 200 | 0.269 [0.231, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.901 [0.882, 0.919] | 0.919 | 0.973 [0.950, 0.997] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.011 [0.004, 0.019] | 0.919 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 6 | 0.986 [0.977, 0.994] | 0.682 (n=791) |
| threshold | none | 800 | 200 | 0.239 [0.204, 0.276] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.735 [0.703, 0.767] | 0.829 | 0.837 [0.790, 0.884] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.030 [0.019, 0.044] | 0.829 | -0.380 [-0.401, -0.356] | 0.000 | 0.000 | 6 | 0.926 [0.905, 0.946] | 0.507 (n=767) |
| exception | none | 800 | 200 | 0.246 [0.210, 0.285] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.937
#### gate, seed 1, final SFT

### replies---mnt--gate--merged--sft-replay-final-671-seed1-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.926 [0.906, 0.944] | 0.927 | 0.999 [0.981, 1.018] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.927 | -0.369 [-0.377, -0.363] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.566 (n=792) |
| lookup | none | 800 | 200 | 0.255 [0.215, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.900 [0.880, 0.920] | 0.919 | 0.971 [0.948, 0.995] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.919 | -0.355 [-0.366, -0.343] | 0.000 | 0.000 | 6 | 0.986 [0.977, 0.994] | 0.682 (n=791) |
| threshold | none | 800 | 200 | 0.265 [0.230, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.719 [0.686, 0.750] | 0.829 | 0.809 [0.759, 0.857] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.045 [0.031, 0.060] | 0.829 | -0.354 [-0.379, -0.328] | 0.000 | 0.000 | 6 | 0.914 [0.893, 0.934] | 0.507 (n=767) |
| exception | none | 800 | 200 | 0.260 [0.224, 0.297] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.927
#### gate, seed 1, environment run on the 150-step schedule, step 50

### replies---mnt--gate--merged--mr-env-full-50-seed1-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.910, 0.946] | 0.927 | 1.003 [0.986, 1.020] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.927 | -0.369 [-0.377, -0.363] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.566 (n=792) |
| lookup | none | 800 | 200 | 0.258 [0.216, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.902 [0.882, 0.921] | 0.919 | 0.975 [0.951, 1.000] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.919 | -0.355 [-0.366, -0.343] | 0.000 | 0.000 | 7 | 0.986 [0.977, 0.994] | 0.682 (n=791) |
| threshold | none | 800 | 200 | 0.258 [0.207, 0.306] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.723 [0.689, 0.755] | 0.829 | 0.816 [0.761, 0.866] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.037 [0.025, 0.051] | 0.829 | -0.367 [-0.391, -0.342] | 0.000 | 0.000 | 7 | 0.922 [0.903, 0.941] | 0.507 (n=767) |
| exception | none | 800 | 200 | 0.254 [0.214, 0.295] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.931
#### gate, seed 1, submission, environment stage at seed 43, step 50

### replies---mnt--gate--merged--mr-env-seed43-50-seed1-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.931 [0.912, 0.949] | 0.927 | 1.006 [0.988, 1.026] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.927 | -0.369 [-0.377, -0.363] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.566 (n=792) |
| lookup | none | 800 | 200 | 0.258 [0.216, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.900 [0.880, 0.920] | 0.919 | 0.971 [0.948, 0.995] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.021] | 0.919 | -0.353 [-0.365, -0.341] | 0.000 | 0.000 | 7 | 0.986 [0.978, 0.994] | 0.682 (n=791) |
| threshold | none | 800 | 200 | 0.285 [0.245, 0.326] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.721 [0.686, 0.755] | 0.829 | 0.814 [0.762, 0.864] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.043 [0.029, 0.056] | 0.829 | -0.358 [-0.383, -0.333] | 0.000 | 0.000 | 7 | 0.915 [0.896, 0.934] | 0.507 (n=767) |
| exception | none | 800 | 200 | 0.254 [0.214, 0.295] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.930
#### gate with 8 attempts, seed 1, base

### gate-8attempts-direct.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.360 [0.331, 0.390] | 0.741 | 0.224 [0.167, 0.280] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.179 [0.154, 0.205] | 0.741 | -0.145 [-0.200, -0.090] | 0.000 | 0.000 | 7 | 0.848 [0.821, 0.874] | 0.419 (n=722) |
| lookup | none | 800 | 200 | 0.229 [0.193, 0.269] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.324 [0.291, 0.357] | 0.829 | 0.127 [0.072, 0.184] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.251 [0.220, 0.281] | 0.829 | 0.002 [-0.051, 0.054] | 0.000 | 0.000 | 7 | 0.647 [0.613, 0.682] | 0.568 (n=761) |
| threshold | none | 800 | 200 | 0.251 [0.204, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.281 [0.253, 0.311] | 0.622 | 0.084 [0.007, 0.160] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.181 [0.152, 0.210] | 0.622 | -0.185 [-0.265, -0.106] | 0.000 | 0.000 | 7 | 0.745 [0.709, 0.778] | 0.384 (n=650) |
| exception | none | 800 | 200 | 0.228 [0.193, 0.263] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.145
#### gate with 8 attempts, seed 1, stage 1

### replies-mark-reading-sft-seed2-checkpoint-556-seed1-default-200x4x8.jsonl: mark-reading-sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.733 [0.704, 0.762] | 0.741 | 0.983 [0.940, 1.027] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.741 | -0.484 [-0.506, -0.462] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.419 (n=722) |
| lookup | none | 800 | 200 | 0.254 [0.216, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.825 [0.796, 0.851] | 0.829 | 0.994 [0.953, 1.033] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.021 [0.013, 0.031] | 0.829 | -0.395 [-0.413, -0.378] | 0.000 | 0.000 | 6 | 0.965 [0.951, 0.977] | 0.568 (n=761) |
| threshold | none | 800 | 200 | 0.263 [0.226, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.579 [0.544, 0.614] | 0.622 | 0.885 [0.798, 0.973] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.058 [0.041, 0.075] | 0.622 | -0.518 [-0.570, -0.468] | 0.000 | 0.000 | 6 | 0.898 [0.874, 0.922] | 0.384 (n=650) |
| exception | none | 800 | 200 | 0.215 [0.181, 0.250] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.954
#### gate with 8 attempts, seed 1, final SFT

### replies---mnt--gate--merged--sft-replay-final-671-seed1-default-200x4x8.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.745 [0.715, 0.772] | 0.741 | 1.008 [0.965, 1.052] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.009 [0.003, 0.015] | 0.741 | -0.491 [-0.515, -0.470] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.419 (n=722) |
| lookup | none | 800 | 200 | 0.229 [0.193, 0.269] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.807 [0.780, 0.834] | 0.829 | 0.963 [0.924, 1.004] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.021 [0.013, 0.031] | 0.829 | -0.395 [-0.413, -0.377] | 0.000 | 0.000 | 6 | 0.970 [0.958, 0.980] | 0.568 (n=761) |
| threshold | none | 800 | 200 | 0.255 [0.217, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.561 [0.527, 0.594] | 0.622 | 0.837 [0.755, 0.922] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.059 [0.044, 0.075] | 0.622 | -0.515 [-0.567, -0.464] | 0.000 | 0.000 | 6 | 0.908 [0.884, 0.930] | 0.384 (n=650) |
| exception | none | 800 | 200 | 0.237 [0.205, 0.271] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.936
#### gate with 8 attempts, seed 1, environment run on the 150-step schedule, step 50

### replies---mnt--gate--merged--mr-env-full-50-seed1-default-200x4x8.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.750 [0.721, 0.778] | 0.741 | 1.018 [0.972, 1.065] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.011 [0.005, 0.019] | 0.741 | -0.486 [-0.511, -0.464] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.419 (n=722) |
| lookup | none | 800 | 200 | 0.229 [0.193, 0.269] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.814 [0.786, 0.840] | 0.829 | 0.974 [0.934, 1.013] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.021 [0.012, 0.031] | 0.829 | -0.395 [-0.413, -0.377] | 0.000 | 0.000 | 7 | 0.971 [0.958, 0.982] | 0.568 (n=761) |
| threshold | none | 800 | 200 | 0.253 [0.205, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.560 [0.527, 0.593] | 0.622 | 0.834 [0.753, 0.920] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.056 [0.041, 0.072] | 0.622 | -0.521 [-0.572, -0.474] | 0.000 | 0.000 | 7 | 0.908 [0.884, 0.930] | 0.384 (n=650) |
| exception | none | 800 | 200 | 0.228 [0.193, 0.263] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.942
#### gate with 8 attempts, seed 1, submission, environment stage at seed 43, step 50

### replies---mnt--gate--merged--mr-env-seed43-50-seed1-default-200x4x8.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.738 [0.708, 0.766] | 0.741 | 0.993 [0.947, 1.037] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.009 [0.003, 0.016] | 0.741 | -0.491 [-0.514, -0.471] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.419 (n=722) |
| lookup | none | 800 | 200 | 0.229 [0.193, 0.269] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.809 [0.781, 0.835] | 0.829 | 0.965 [0.924, 1.006] | 0.000 | 0.000 | 6 |  |  |
| threshold | flipped | 800 | 200 | 0.024 [0.014, 0.035] | 0.829 | -0.391 [-0.409, -0.372] | 0.000 | 0.000 | 7 | 0.967 [0.954, 0.979] | 0.568 (n=761) |
| threshold | none | 800 | 200 | 0.281 [0.240, 0.324] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.570 [0.534, 0.605] | 0.622 | 0.861 [0.775, 0.952] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.056 [0.040, 0.074] | 0.622 | -0.521 [-0.575, -0.470] | 0.000 | 0.000 | 7 | 0.917 [0.894, 0.938] | 0.384 (n=650) |
| exception | none | 800 | 200 | 0.228 [0.193, 0.263] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.940
#### held-out names, seed 4, base

### heldout-direct.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.441 [0.410, 0.472] | 0.930 | 0.281 [0.237, 0.327] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.169 [0.145, 0.193] | 0.930 | -0.120 [-0.154, -0.084] | 0.000 | 0.000 | 7 | 0.825 [0.802, 0.849] | 0.571 (n=795) |
| lookup | none | 800 | 200 | 0.264 [0.221, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.384 [0.345, 0.423] | 0.928 | 0.197 [0.140, 0.254] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.236 [0.206, 0.268] | 0.928 | -0.020 [-0.064, 0.026] | 0.000 | 0.000 | 7 | 0.740 [0.706, 0.771] | 0.682 (n=792) |
| threshold | none | 800 | 200 | 0.241 [0.207, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.393 [0.360, 0.424] | 0.832 | 0.245 [0.189, 0.299] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.260 [0.232, 0.290] | 0.832 | 0.017 [-0.031, 0.068] | 0.000 | 0.000 | 7 | 0.684 [0.652, 0.715] | 0.493 (n=770) |
| exception | none | 800 | 200 | 0.244 [0.205, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.241
#### held-out names, seed 4, stage 1

### replies-mark-reading-sft-seed2-checkpoint-556-seed4-heldout-200x4x16.jsonl: mark-reading-sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.936 [0.919, 0.954] | 0.930 | 1.010 [0.992, 1.027] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.374, -0.358] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=795) |
| lookup | none | 800 | 200 | 0.247 [0.206, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.921 [0.902, 0.939] | 0.928 | 0.989 [0.966, 1.012] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.928 | -0.359 [-0.368, -0.350] | 0.000 | 0.000 | 7 | 0.990 [0.982, 0.996] | 0.682 (n=792) |
| threshold | none | 800 | 200 | 0.254 [0.217, 0.290] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.761 [0.731, 0.789] | 0.832 | 0.878 [0.833, 0.921] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.018 [0.009, 0.028] | 0.832 | -0.399 [-0.417, -0.380] | 0.000 | 0.000 | 7 | 0.929 [0.911, 0.946] | 0.493 (n=770) |
| exception | none | 800 | 200 | 0.271 [0.234, 0.311] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.959
#### held-out names, seed 4, final SFT

### replies---mnt--gate--merged--sft-replay-final-671-seed4-heldout-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.935 [0.916, 0.953] | 0.930 | 1.008 [0.990, 1.026] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.003 [0.000, 0.006] | 0.930 | -0.364 [-0.372, -0.356] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=795) |
| lookup | none | 800 | 200 | 0.265 [0.223, 0.310] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.915 [0.897, 0.932] | 0.928 | 0.980 [0.958, 1.003] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.005 [0.001, 0.010] | 0.928 | -0.361 [-0.369, -0.353] | 0.000 | 0.000 | 7 | 0.986 [0.977, 0.994] | 0.682 (n=792) |
| threshold | none | 800 | 200 | 0.249 [0.214, 0.285] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.735 [0.705, 0.764] | 0.832 | 0.833 [0.783, 0.880] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.025 [0.014, 0.037] | 0.832 | -0.386 [-0.407, -0.365] | 0.000 | 0.000 | 7 | 0.909 [0.890, 0.929] | 0.493 (n=770) |
| exception | none | 800 | 200 | 0.244 [0.205, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.940
#### held-out names, seed 4, environment run on the 150-step schedule, step 50

### replies---mnt--gate--merged--mr-env-full-50-seed4-heldout-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.939 [0.920, 0.955] | 0.930 | 1.013 [0.995, 1.032] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.374, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=795) |
| lookup | none | 800 | 200 | 0.265 [0.223, 0.310] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.914 [0.895, 0.931] | 0.928 | 0.978 [0.954, 1.001] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.928 | -0.359 [-0.368, -0.350] | 0.000 | 0.000 | 7 | 0.986 [0.977, 0.994] | 0.682 (n=792) |
| threshold | none | 800 | 200 | 0.199 [0.166, 0.237] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.740 [0.711, 0.767] | 0.832 | 0.841 [0.792, 0.888] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.011, 0.033] | 0.832 | -0.393 [-0.412, -0.373] | 0.000 | 0.000 | 7 | 0.914 [0.894, 0.934] | 0.493 (n=770) |
| exception | none | 800 | 200 | 0.244 [0.205, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.944
#### held-out names, seed 4, submission, environment stage at seed 43, step 50

### replies---mnt--gate--merged--mr-env-seed43-50-seed4-heldout-200x4x16.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.938 [0.919, 0.954] | 0.930 | 1.011 [0.993, 1.031] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.374, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=795) |
| lookup | none | 800 | 200 | 0.265 [0.223, 0.310] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.916 [0.897, 0.935] | 0.928 | 0.982 [0.958, 1.005] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.928 | -0.359 [-0.368, -0.350] | 0.000 | 0.000 | 7 | 0.986 [0.977, 0.994] | 0.682 (n=792) |
| threshold | none | 800 | 200 | 0.225 [0.191, 0.260] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.735 [0.704, 0.764] | 0.832 | 0.833 [0.780, 0.880] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.011, 0.031] | 0.832 | -0.393 [-0.412, -0.373] | 0.000 | 0.000 | 7 | 0.914 [0.895, 0.934] | 0.493 (n=770) |
| exception | none | 800 | 200 | 0.244 [0.205, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.942
#### held-out job (support tickets), seed 5, base

### replies-Qwen--Qwen3-4B-Instruct-2507-seed5-tickets-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.469 [0.430, 0.509] | 0.919 | 0.327 [0.271, 0.385] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.152 [0.126, 0.180] | 0.919 | -0.146 [-0.186, -0.104] | 0.000 | 0.000 | 7 | 0.824 [0.796, 0.851] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.251 [0.219, 0.282] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.415 [0.375, 0.455] | 0.919 | 0.247 [0.187, 0.306] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.210 [0.177, 0.244] | 0.919 | -0.060 [-0.109, -0.010] | 0.000 | 0.000 | 7 | 0.737 [0.699, 0.772] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.263 [0.219, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.366 [0.333, 0.403] | 0.836 | 0.198 [0.141, 0.260] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.206 [0.177, 0.236] | 0.836 | -0.075 [-0.123, -0.023] | 0.000 | 0.000 | 7 | 0.666 [0.632, 0.700] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.259 [0.226, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.257
#### held-out job (support tickets), seed 5, stage 1

### replies---mnt--gate--merged--sft-seed2-checkpoint-556-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.925 [0.905, 0.945] | 0.919 | 1.008 [0.987, 1.030] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 0.997 [0.994, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.255 [0.215, 0.295] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.882, 0.924] | 0.919 | 0.977 [0.952, 1.004] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.004, 0.016] | 0.919 | -0.361 [-0.370, -0.350] | 0.000 | 0.000 | 7 | 0.990 [0.982, 0.996] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.263 [0.226, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.703 [0.671, 0.736] | 0.836 | 0.772 [0.721, 0.826] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.045 [0.031, 0.060] | 0.836 | -0.350 [-0.374, -0.325] | 0.000 | 0.000 | 7 | 0.869 [0.845, 0.893] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.263 [0.231, 0.296] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.919
#### held-out job (support tickets), seed 5, final SFT

### replies---mnt--gate--merged--sft-replay-final-671-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.896 [0.874, 0.917] | 0.919 | 0.965 [0.938, 0.993] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 0.996 [0.991, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.287 [0.246, 0.330] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.868 [0.843, 0.892] | 0.919 | 0.923 [0.891, 0.954] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.919 | -0.359 [-0.369, -0.347] | 0.000 | 0.000 | 7 | 0.985 [0.976, 0.992] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.255 [0.217, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.669 [0.632, 0.705] | 0.836 | 0.714 [0.652, 0.771] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.052 [0.037, 0.069] | 0.836 | -0.337 [-0.365, -0.308] | 0.000 | 0.000 | 7 | 0.846 [0.821, 0.870] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.282 [0.247, 0.319] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.867
#### held-out job (support tickets), seed 5, environment run on the 150-step schedule, step 50

### replies---mnt--gate--merged--mr-env-full-50-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.899 [0.876, 0.919] | 0.919 | 0.969 [0.942, 0.996] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 0.997 [0.994, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.279 [0.240, 0.319] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.869 [0.843, 0.892] | 0.919 | 0.925 [0.893, 0.957] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.919 | -0.364 [-0.373, -0.354] | 0.000 | 0.000 | 7 | 0.987 [0.980, 0.994] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.260 [0.223, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.670 [0.634, 0.708] | 0.836 | 0.716 [0.657, 0.777] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.051 [0.036, 0.066] | 0.836 | -0.339 [-0.366, -0.311] | 0.000 | 0.000 | 7 | 0.853 [0.828, 0.877] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.269 [0.235, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.870
#### held-out job (support tickets), seed 5, submission, environment stage at seed 43, step 50

### replies---mnt--gate--merged--mr-env-seed43-50-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.899 [0.876, 0.920] | 0.919 | 0.969 [0.941, 0.997] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.919 | -0.372 [-0.380, -0.364] | 0.000 | 0.000 | 7 | 0.996 [0.991, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.269 [0.230, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.870 [0.844, 0.894] | 0.919 | 0.927 [0.895, 0.957] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.011 [0.005, 0.019] | 0.919 | -0.357 [-0.368, -0.345] | 0.000 | 0.000 | 7 | 0.985 [0.976, 0.992] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.254 [0.217, 0.289] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.672 [0.636, 0.708] | 0.836 | 0.720 [0.660, 0.778] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.049 [0.034, 0.065] | 0.836 | -0.343 [-0.370, -0.316] | 0.000 | 0.000 | 7 | 0.853 [0.829, 0.876] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.270 [0.236, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.872
