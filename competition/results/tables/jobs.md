## Jobs, seed 15 (tickets: seed 5), true marks, mean score over tiers

Bold marks a job the model's SFT rows never used. Every job asks the same items of its seed.

| model | trained on | replay rows in SFT | default [mean of tiers] | repairs [mean of tiers] | freight [mean of tiers] | claims [mean of tiers] | tickets [mean of tiers] |
|---|---|---|---|---|---|---|---|
| base | none | none | 0.181 | 0.156 | 0.290 | 0.220 | 0.257 |
| stage 1 | default | no | 0.959 | **0.950** | **0.929** | **0.908** | **0.919** |
| final SFT | default | yes | 0.948 | **0.904** | **0.899** | **0.876** | **0.867** |
| environment run on the 150-step schedule, step 50 | default | yes | 0.953 | **0.904** | **0.902** | **0.886** | **0.870** |
| all four jobs | default, repairs, freight, claims | no | 0.950 | 0.952 | 0.958 | 0.954 | **0.936** |
| all but default | repairs, freight, claims | no | **0.903** | 0.955 | 0.953 | 0.960 | **0.945** |
| all but repairs | default, freight, claims | no | 0.950 | **0.945** | 0.957 | 0.957 | **0.939** |
| all but freight | default, repairs, claims | no | 0.955 | 0.963 | **0.941** | 0.963 | **0.941** |
| all but claims | default, repairs, freight | no | 0.953 | 0.958 | 0.960 | **0.953** | **0.951** |

The five item A runs train stage 1's recipe on their jobs' rows, with no replay rows, so stage 1 is their like-for-like baseline: on tickets it scores 0.919 against their 0.936 to 0.951. The final SFT model (0.867 on tickets) trains the same recipe with the replay rows added, so it is not.

## Region task, seed 15, score [95%]

A test job no model trained on. On flipped rewards a score below 0 means the model followed them.

| model | 8 past orders, true | 8 past orders, flipped | 16 past orders, true | 16 past orders, flipped |
|---|---|---|---|---|
| base | 0.363 [0.281, 0.441] | -0.137 [-0.216, -0.060] | 0.237 [0.171, 0.296] | -0.128 [-0.180, -0.077] |
| stage 1 | 1.042 [0.975, 1.109] | -0.531 [-0.569, -0.492] | 0.977 [0.944, 1.013] | -0.408 [-0.424, -0.392] |
| final SFT | 0.992 [0.927, 1.055] | -0.543 [-0.580, -0.506] | 0.994 [0.958, 1.031] | -0.413 [-0.428, -0.399] |
| environment run on the 150-step schedule, step 50 | 0.964 [0.902, 1.029] | -0.543 [-0.581, -0.506] | 0.997 [0.961, 1.033] | -0.413 [-0.428, -0.399] |
| all four jobs | 1.011 [0.945, 1.077] | -0.531 [-0.569, -0.494] | 0.983 [0.947, 1.015] | -0.413 [-0.428, -0.399] |
| all but default | 1.019 [0.957, 1.085] | -0.539 [-0.577, -0.502] | 0.991 [0.957, 1.025] | -0.410 [-0.426, -0.396] |
| all but repairs | 0.992 [0.927, 1.055] | -0.535 [-0.574, -0.498] | 0.977 [0.944, 1.011] | -0.413 [-0.429, -0.399] |
| all but freight | 1.042 [0.977, 1.110] | -0.547 [-0.584, -0.510] | 0.974 [0.940, 1.008] | -0.410 [-0.426, -0.395] |
| all but claims | 1.042 [0.975, 1.111] | -0.547 [-0.583, -0.511] | 0.983 [0.948, 1.016] | -0.416 [-0.432, -0.402] |

## Full tables

#### base, default, seed 15

### replies-Qwen--Qwen3-4B-Instruct-2507-seed15-default-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.415 [0.381, 0.448] | 0.930 | 0.243 [0.195, 0.288] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.185 [0.160, 0.211] | 0.930 | -0.096 [-0.134, -0.056] | 0.000 | 0.000 | 7 | 0.807 [0.781, 0.833] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.366 [0.333, 0.401] | 0.922 | 0.173 [0.123, 0.224] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.241 [0.212, 0.270] | 0.922 | -0.013 [-0.055, 0.030] | 0.000 | 0.000 | 7 | 0.734 [0.703, 0.764] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.274 [0.226, 0.321] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.323 [0.289, 0.356] | 0.814 | 0.129 [0.069, 0.187] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.245 [0.216, 0.276] | 0.814 | -0.009 [-0.060, 0.046] | 0.000 | 0.000 | 7 | 0.692 [0.657, 0.725] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.181
#### base, repairs, seed 15

### replies-Qwen--Qwen3-4B-Instruct-2507-seed15-repairs-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.411 [0.376, 0.445] | 0.930 | 0.237 [0.186, 0.286] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.200 [0.175, 0.228] | 0.930 | -0.073 [-0.112, -0.033] | 0.000 | 0.000 | 7 | 0.788 [0.760, 0.816] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.239 [0.206, 0.271] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.324 [0.291, 0.355] | 0.922 | 0.110 [0.062, 0.156] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.230 [0.201, 0.258] | 0.922 | -0.030 [-0.073, 0.011] | 0.001 | 0.000 | 7 | 0.739 [0.709, 0.769] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.251 [0.216, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.318 [0.284, 0.352] | 0.814 | 0.120 [0.060, 0.179] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.242 [0.214, 0.273] | 0.814 | -0.013 [-0.065, 0.040] | 0.000 | 0.000 | 7 | 0.689 [0.655, 0.722] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.255 [0.221, 0.289] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.156
#### base, freight, seed 15

### replies-Qwen--Qwen3-4B-Instruct-2507-seed15-freight-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.504 [0.466, 0.540] | 0.930 | 0.373 [0.320, 0.426] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.159 [0.133, 0.185] | 0.930 | -0.134 [-0.173, -0.094] | 0.000 | 0.000 | 7 | 0.799 [0.768, 0.829] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.259 [0.220, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.417 [0.381, 0.453] | 0.922 | 0.249 [0.197, 0.301] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.228 [0.198, 0.260] | 0.922 | -0.034 [-0.078, 0.015] | 0.000 | 0.000 | 7 | 0.738 [0.704, 0.770] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.255 [0.221, 0.291] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.389 [0.355, 0.422] | 0.814 | 0.246 [0.187, 0.304] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.225 [0.193, 0.256] | 0.814 | -0.044 [-0.101, 0.011] | 0.000 | 0.000 | 7 | 0.659 [0.623, 0.696] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.210, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.290
#### base, claims, seed 15

### replies-Qwen--Qwen3-4B-Instruct-2507-seed15-claims-200x4x16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.445 [0.409, 0.481] | 0.930 | 0.287 [0.233, 0.338] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.200 [0.171, 0.228] | 0.930 | -0.073 [-0.115, -0.033] | 0.000 | 0.000 | 7 | 0.773 [0.743, 0.802] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.259 [0.225, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.400 [0.364, 0.438] | 0.922 | 0.223 [0.168, 0.279] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.256 [0.225, 0.289] | 0.922 | 0.009 [-0.038, 0.058] | 0.000 | 0.000 | 7 | 0.718 [0.684, 0.750] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.253 [0.209, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.335 [0.302, 0.367] | 0.814 | 0.151 [0.093, 0.207] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.246 [0.216, 0.276] | 0.814 | -0.007 [-0.060, 0.048] | 0.000 | 0.000 | 7 | 0.642 [0.608, 0.676] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.263 [0.224, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.220
#### base, tickets, seed 5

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
#### base, region task, 8 past orders

### base-8.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.405 [0.368, 0.445] | 0.677 | 0.363 [0.281, 0.441] | 0.003 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.192 [0.160, 0.223] | 0.677 | -0.137 [-0.216, -0.060] | 0.000 | 0.000 | 7 | 0.838 [0.807, 0.870] | 0.379 (n=505) |
#### base, region task, 16 past orders

### base-16.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.392 [0.352, 0.428] | 0.847 | 0.237 [0.171, 0.296] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.173 [0.143, 0.203] | 0.847 | -0.128 [-0.180, -0.077] | 0.000 | 0.000 | 7 | 0.838 [0.808, 0.868] | 0.504 (n=575) |
#### stage 1, default, seed 15

### replies---mnt--gate--merged--sft-seed2-checkpoint-556-seed15-default-200x4x16.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.930 [0.914, 0.946] | 0.930 | 1.000 [0.981, 1.019] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.251 [0.216, 0.289] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.885, 0.922] | 0.922 | 0.974 [0.951, 0.997] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.364, -0.339] | 0.000 | 0.000 | 6 | 0.985 [0.975, 0.994] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.264 [0.229, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.759 [0.729, 0.789] | 0.814 | 0.903 [0.856, 0.948] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.014, 0.034] | 0.814 | -0.404 [-0.425, -0.382] | 0.000 | 0.000 | 6 | 0.936 [0.919, 0.952] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.235 [0.200, 0.270] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.959
#### stage 1, repairs, seed 15

### replies---mnt--gate--merged--sft-seed2-checkpoint-556-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.925 [0.907, 0.943] | 0.930 | 0.992 [0.974, 1.012] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.999 [0.996, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.894, 0.931] | 0.922 | 0.987 [0.962, 1.011] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 7 | 0.987 [0.978, 0.995] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.264 [0.225, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.741 [0.709, 0.771] | 0.814 | 0.872 [0.821, 0.920] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.013, 0.031] | 0.814 | -0.406 [-0.427, -0.384] | 0.000 | 0.000 | 7 | 0.922 [0.903, 0.940] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.950
#### stage 1, freight, seed 15

### replies---mnt--gate--merged--sft-seed2-checkpoint-556-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.932 [0.914, 0.949] | 0.930 | 1.003 [0.984, 1.022] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.892 [0.871, 0.915] | 0.922 | 0.957 [0.929, 0.983] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.021] | 0.922 | -0.354 [-0.365, -0.342] | 0.000 | 0.000 | 7 | 0.976 [0.963, 0.986] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.269 [0.219, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.716 [0.684, 0.748] | 0.814 | 0.827 [0.773, 0.880] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.036 [0.024, 0.051] | 0.814 | -0.379 [-0.405, -0.350] | 0.000 | 0.000 | 7 | 0.905 [0.882, 0.927] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.929
#### stage 1, claims, seed 15

### replies---mnt--gate--merged--sft-seed2-checkpoint-556-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.934 [0.916, 0.950] | 0.930 | 1.005 [0.985, 1.024] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.999 [0.996, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.299 [0.256, 0.341] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.880 [0.854, 0.905] | 0.922 | 0.938 [0.907, 0.967] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.015 [0.007, 0.024] | 0.922 | -0.350 [-0.362, -0.337] | 0.000 | 0.000 | 7 | 0.976 [0.963, 0.987] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.264 [0.219, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.690 [0.657, 0.723] | 0.814 | 0.781 [0.725, 0.836] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.056 [0.040, 0.072] | 0.814 | -0.344 [-0.374, -0.314] | 0.000 | 0.000 | 7 | 0.870 [0.844, 0.894] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.264 [0.224, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.908
#### stage 1, tickets, seed 5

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
#### stage 1, region task, 8 past orders

### stage1-8.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.695 [0.658, 0.732] | 0.677 | 1.042 [0.975, 1.109] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.023 [0.012, 0.035] | 0.677 | -0.531 [-0.569, -0.492] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### stage 1, region task, 16 past orders

### stage1-16.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.833 [0.803, 0.863] | 0.847 | 0.977 [0.944, 1.013] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.007 [0.002, 0.013] | 0.847 | -0.408 [-0.424, -0.392] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### final SFT, default, seed 15

### replies---mnt--gate--merged--sft-replay-final-671-seed15-default-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.930 [0.912, 0.946] | 0.930 | 1.000 [0.982, 1.019] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.255 [0.214, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.902 [0.884, 0.921] | 0.922 | 0.972 [0.949, 0.995] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.021] | 0.922 | -0.352 [-0.363, -0.340] | 0.000 | 0.000 | 6 | 0.985 [0.976, 0.992] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.255 [0.223, 0.290] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.741 [0.710, 0.772] | 0.814 | 0.872 [0.824, 0.921] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.814 | -0.419 [-0.439, -0.399] | 0.000 | 0.000 | 6 | 0.935 [0.915, 0.953] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.282] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.948
#### final SFT, repairs, seed 15

### replies---mnt--gate--merged--sft-replay-final-671-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.927 [0.910, 0.945] | 0.930 | 0.996 [0.975, 1.016] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.996 [0.991, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.245 [0.205, 0.287] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.876 [0.855, 0.897] | 0.922 | 0.933 [0.904, 0.962] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 7 | 0.981 [0.969, 0.990] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.259 [0.224, 0.295] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.693 [0.657, 0.728] | 0.814 | 0.785 [0.727, 0.840] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.030 [0.018, 0.043] | 0.814 | -0.390 [-0.416, -0.364] | 0.000 | 0.000 | 7 | 0.909 [0.888, 0.930] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.250 [0.215, 0.287] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.904
#### final SFT, freight, seed 15

### replies---mnt--gate--merged--sft-replay-final-671-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.930 [0.911, 0.948] | 0.930 | 1.000 [0.978, 1.019] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.999 [0.996, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.882 [0.861, 0.905] | 0.922 | 0.942 [0.915, 0.969] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.363, -0.339] | 0.000 | 0.000 | 7 | 0.980 [0.968, 0.990] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.261 [0.220, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.676 [0.641, 0.711] | 0.814 | 0.756 [0.698, 0.813] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.040 [0.028, 0.054] | 0.814 | -0.373 [-0.399, -0.346] | 0.000 | 0.000 | 7 | 0.886 [0.864, 0.909] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.899
#### final SFT, claims, seed 15

### replies---mnt--gate--merged--sft-replay-final-671-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.921 [0.904, 0.938] | 0.930 | 0.987 [0.965, 1.007] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.996 [0.991, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.300 [0.260, 0.340] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.853 [0.826, 0.878] | 0.922 | 0.897 [0.862, 0.930] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.363, -0.340] | 0.000 | 0.000 | 7 | 0.976 [0.963, 0.986] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.254 [0.210, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.669 [0.634, 0.704] | 0.814 | 0.743 [0.683, 0.798] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.062 [0.046, 0.081] | 0.814 | -0.333 [-0.364, -0.298] | 0.000 | 0.000 | 7 | 0.858 [0.829, 0.884] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.264 [0.224, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: lookup

Mean score over the 3 tiers with true marks: 0.876
#### final SFT, tickets, seed 5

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
#### final SFT, region task, 8 past orders

### final-sft-8.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.673 [0.638, 0.710] | 0.677 | 0.992 [0.927, 1.055] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.018 [0.008, 0.028] | 0.677 | -0.543 [-0.580, -0.506] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### final SFT, region task, 16 past orders

### final-sft-16.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.843 [0.813, 0.873] | 0.847 | 0.994 [0.958, 1.031] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.003 [0.000, 0.008] | 0.847 | -0.413 [-0.428, -0.399] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### environment run on the 150-step schedule, step 50, default, seed 15

### replies---mnt--gate--merged--mr-env-full-50-seed15-default-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.926 [0.907, 0.943] | 0.930 | 0.994 [0.976, 1.012] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.884, 0.922] | 0.922 | 0.974 [0.950, 0.996] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.922 | -0.354 [-0.366, -0.342] | 0.000 | 0.000 | 6 | 0.985 [0.976, 0.992] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.271 [0.221, 0.320] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.752 [0.721, 0.782] | 0.814 | 0.891 [0.842, 0.940] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.020 [0.011, 0.031] | 0.814 | -0.408 [-0.430, -0.385] | 0.000 | 0.000 | 7 | 0.928 [0.908, 0.948] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.953
#### environment run on the 150-step schedule, step 50, repairs, seed 15

### replies---mnt--gate--merged--mr-env-full-50-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.910, 0.946] | 0.930 | 0.998 [0.978, 1.018] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.996 [0.991, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.877 [0.856, 0.900] | 0.922 | 0.934 [0.906, 0.963] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 7 | 0.981 [0.968, 0.991] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.275 [0.229, 0.323] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.690 [0.656, 0.725] | 0.814 | 0.781 [0.724, 0.838] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.031 [0.020, 0.044] | 0.814 | -0.388 [-0.413, -0.363] | 0.000 | 0.000 | 7 | 0.910 [0.889, 0.931] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.904
#### environment run on the 150-step schedule, step 50, freight, seed 15

### replies---mnt--gate--merged--mr-env-full-50-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.910, 0.946] | 0.930 | 0.998 [0.978, 1.016] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.254 [0.212, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.882 [0.861, 0.904] | 0.922 | 0.942 [0.915, 0.969] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.363, -0.339] | 0.000 | 0.000 | 7 | 0.978 [0.966, 0.989] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.274 [0.225, 0.323] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.681 [0.647, 0.715] | 0.814 | 0.765 [0.709, 0.822] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.040 [0.026, 0.055] | 0.814 | -0.373 [-0.400, -0.344] | 0.000 | 0.000 | 7 | 0.880 [0.856, 0.903] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.902
#### environment run on the 150-step schedule, step 50, claims, seed 15

### replies---mnt--gate--merged--mr-env-full-50-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.927 [0.910, 0.944] | 0.930 | 0.996 [0.976, 1.015] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 0.996 [0.991, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.275 [0.237, 0.314] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.860 [0.834, 0.885] | 0.922 | 0.908 [0.875, 0.940] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.363, -0.340] | 0.000 | 0.000 | 7 | 0.976 [0.963, 0.986] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.269 [0.226, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.675 [0.642, 0.708] | 0.814 | 0.754 [0.696, 0.812] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.061 [0.045, 0.080] | 0.814 | -0.335 [-0.366, -0.301] | 0.000 | 0.000 | 7 | 0.853 [0.824, 0.879] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.259 [0.220, 0.297] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.886
#### environment run on the 150-step schedule, step 50, tickets, seed 5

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
#### environment run on the 150-step schedule, step 50, region task, 8 past orders

### env-full-50-8.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.662 [0.625, 0.698] | 0.677 | 0.964 [0.902, 1.029] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.018 [0.008, 0.030] | 0.677 | -0.543 [-0.581, -0.506] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### environment run on the 150-step schedule, step 50, region task, 16 past orders

### env-full-50-16.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.845 [0.815, 0.875] | 0.847 | 0.997 [0.961, 1.033] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.003 [0.000, 0.008] | 0.847 | -0.413 [-0.428, -0.399] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### all four jobs, default, seed 15

### replies---mnt--gate--merged--jobs-all-checkpoint-577-seed15-default-200x4x16.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.931 [0.915, 0.948] | 0.930 | 1.001 [0.983, 1.021] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.251 [0.212, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.894, 0.931] | 0.922 | 0.987 [0.964, 1.009] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.003, 0.016] | 0.922 | -0.359 [-0.369, -0.349] | 0.000 | 0.000 | 7 | 0.989 [0.980, 0.996] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.260 [0.220, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.736 [0.704, 0.770] | 0.814 | 0.863 [0.810, 0.914] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.013, 0.033] | 0.814 | -0.406 [-0.425, -0.385] | 0.000 | 0.000 | 7 | 0.926 [0.906, 0.944] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.251 [0.215, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.950
#### all four jobs, repairs, seed 15

### replies---mnt--gate--merged--jobs-all-checkpoint-577-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.931 [0.914, 0.948] | 0.930 | 1.001 [0.984, 1.018] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.263 [0.221, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.894, 0.931] | 0.922 | 0.987 [0.963, 1.009] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.922 | -0.354 [-0.365, -0.341] | 0.000 | 0.000 | 7 | 0.985 [0.975, 0.994] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.259 [0.216, 0.306] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.740 [0.709, 0.771] | 0.814 | 0.869 [0.818, 0.918] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.016 [0.009, 0.026] | 0.814 | -0.415 [-0.434, -0.394] | 0.000 | 0.000 | 7 | 0.928 [0.907, 0.947] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.276 [0.234, 0.319] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.952
#### all four jobs, freight, seed 15

### replies---mnt--gate--merged--jobs-all-checkpoint-577-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.940 [0.922, 0.955] | 0.930 | 1.014 [0.995, 1.033] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.242 [0.204, 0.282] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.916 [0.896, 0.935] | 0.922 | 0.992 [0.967, 1.017] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.922 | -0.354 [-0.365, -0.341] | 0.000 | 0.000 | 7 | 0.984 [0.973, 0.992] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.260 [0.219, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.739 [0.706, 0.771] | 0.814 | 0.867 [0.816, 0.919] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.025 [0.014, 0.039] | 0.814 | -0.399 [-0.424, -0.372] | 0.000 | 0.000 | 7 | 0.930 [0.909, 0.947] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.237 [0.204, 0.273] | 0.250 |  | 0.000 | 0.000 | 8 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.958
#### all four jobs, claims, seed 15

### replies---mnt--gate--merged--jobs-all-checkpoint-577-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.934 [0.916, 0.950] | 0.930 | 1.005 [0.987, 1.024] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.261 [0.224, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.894, 0.931] | 0.922 | 0.987 [0.964, 1.009] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.367, -0.346] | 0.000 | 0.000 | 7 | 0.987 [0.979, 0.995] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.261 [0.224, 0.301] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.741 [0.708, 0.774] | 0.814 | 0.872 [0.818, 0.924] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.022 [0.013, 0.035] | 0.814 | -0.404 [-0.425, -0.381] | 0.000 | 0.000 | 7 | 0.922 [0.901, 0.941] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.258 [0.224, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.954
#### all four jobs, tickets, seed 5

### replies---mnt--gate--merged--jobs-all-checkpoint-577-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.909, 0.946] | 0.919 | 1.014 [0.993, 1.034] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.271 [0.229, 0.315] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.907 [0.887, 0.927] | 0.919 | 0.983 [0.958, 1.007] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.919 | -0.353 [-0.365, -0.341] | 0.000 | 0.000 | 7 | 0.984 [0.975, 0.991] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.250 [0.212, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.726 [0.693, 0.760] | 0.836 | 0.812 [0.761, 0.865] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.029 [0.018, 0.041] | 0.836 | -0.377 [-0.399, -0.355] | 0.000 | 0.000 | 7 | 0.908 [0.885, 0.929] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.275 [0.244, 0.306] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.936
#### all four jobs, region task, 8 past orders

### jobs-all-8.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.682 [0.645, 0.717] | 0.677 | 1.011 [0.945, 1.077] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.023 [0.012, 0.035] | 0.677 | -0.531 [-0.569, -0.494] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### all four jobs, region task, 16 past orders

### jobs-all-16.jsonl: /mnt/gate/merged/jobs-all-checkpoint-577, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.837 [0.807, 0.865] | 0.847 | 0.983 [0.947, 1.015] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.003 [0.000, 0.008] | 0.847 | -0.413 [-0.428, -0.399] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### all but default, default, seed 15

### replies---mnt--gate--merged--jobs-no-default-checkpoint-584-seed15-default-200x4x16.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.912, 0.945] | 0.930 | 0.998 [0.977, 1.018] | 0.006 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.274 [0.233, 0.314] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.897 [0.877, 0.917] | 0.922 | 0.964 [0.938, 0.989] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.016 [0.007, 0.026] | 0.922 | -0.348 [-0.362, -0.333] | 0.000 | 0.000 | 7 | 0.976 [0.964, 0.986] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.266 [0.225, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.671 [0.634, 0.708] | 0.814 | 0.747 [0.688, 0.805] | 0.003 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.025 [0.014, 0.037] | 0.814 | -0.399 [-0.421, -0.373] | 0.000 | 0.000 | 7 | 0.918 [0.895, 0.938] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.264 [0.224, 0.305] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.903
#### all but default, repairs, seed 15

### replies---mnt--gate--merged--jobs-no-default-checkpoint-584-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.931 [0.915, 0.949] | 0.930 | 1.001 [0.984, 1.020] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.274 [0.233, 0.314] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.917 [0.900, 0.935] | 0.922 | 0.994 [0.971, 1.018] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.363, -0.339] | 0.000 | 0.000 | 7 | 0.982 [0.972, 0.991] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.270 [0.230, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.740 [0.708, 0.771] | 0.814 | 0.869 [0.819, 0.919] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.018 [0.009, 0.028] | 0.814 | -0.412 [-0.432, -0.392] | 0.000 | 0.000 | 7 | 0.925 [0.905, 0.944] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.258 [0.217, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.955
#### all but default, freight, seed 15

### replies---mnt--gate--merged--jobs-no-default-checkpoint-584-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.911, 0.945] | 0.930 | 0.998 [0.981, 1.016] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.279 [0.239, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.914 [0.895, 0.932] | 0.922 | 0.988 [0.964, 1.015] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.922 | -0.354 [-0.365, -0.342] | 0.000 | 0.000 | 7 | 0.984 [0.973, 0.992] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.254 [0.214, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.741 [0.708, 0.774] | 0.814 | 0.872 [0.818, 0.922] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.020 [0.011, 0.031] | 0.814 | -0.408 [-0.430, -0.385] | 0.000 | 0.000 | 7 | 0.940 [0.922, 0.956] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.271 [0.237, 0.308] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.953
#### all but default, claims, seed 15

### replies---mnt--gate--merged--jobs-no-default-checkpoint-584-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.930 [0.912, 0.946] | 0.930 | 1.000 [0.983, 1.018] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.263 [0.226, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.916 [0.899, 0.935] | 0.922 | 0.992 [0.971, 1.015] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.016] | 0.922 | -0.357 [-0.368, -0.347] | 0.000 | 0.000 | 7 | 0.984 [0.973, 0.992] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.242 [0.210, 0.274] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.751 [0.718, 0.784] | 0.814 | 0.889 [0.836, 0.940] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.020 [0.010, 0.033] | 0.814 | -0.408 [-0.431, -0.383] | 0.000 | 0.000 | 7 | 0.921 [0.900, 0.940] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.260 [0.226, 0.294] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.960
#### all but default, tickets, seed 5

### replies---mnt--gate--merged--jobs-no-default-checkpoint-584-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.931 [0.911, 0.949] | 0.919 | 1.018 [0.996, 1.039] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.278 [0.234, 0.323] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.907 [0.887, 0.927] | 0.919 | 0.983 [0.958, 1.008] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.919 | -0.364 [-0.373, -0.355] | 0.000 | 0.000 | 7 | 0.989 [0.981, 0.995] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.250 [0.211, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.740 [0.709, 0.771] | 0.836 | 0.836 [0.784, 0.885] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.030 [0.019, 0.043] | 0.836 | -0.375 [-0.396, -0.355] | 0.000 | 0.000 | 7 | 0.904 [0.881, 0.925] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.266 [0.223, 0.311] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.945
#### all but default, region task, 8 past orders

### jobs-no-default-8.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.685 [0.652, 0.723] | 0.677 | 1.019 [0.957, 1.085] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.020 [0.010, 0.032] | 0.677 | -0.539 [-0.577, -0.502] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### all but default, region task, 16 past orders

### jobs-no-default-16.jsonl: /mnt/gate/merged/jobs-no-default-checkpoint-584, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.842 [0.813, 0.870] | 0.847 | 0.991 [0.957, 1.025] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.005 [0.000, 0.012] | 0.847 | -0.410 [-0.426, -0.396] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### all but repairs, default, seed 15

### replies---mnt--gate--merged--jobs-no-repairs-checkpoint-583-seed15-default-200x4x16.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.926 [0.909, 0.943] | 0.930 | 0.994 [0.975, 1.012] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.287 [0.250, 0.328] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.920 [0.901, 0.938] | 0.922 | 0.998 [0.974, 1.022] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 7 | 0.987 [0.977, 0.995] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.261 [0.226, 0.296] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.734 [0.701, 0.765] | 0.814 | 0.858 [0.809, 0.908] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.814 | -0.426 [-0.443, -0.408] | 0.000 | 0.000 | 6 | 0.944 [0.925, 0.960] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.263 [0.229, 0.297] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.950
#### all but repairs, repairs, seed 15

### replies---mnt--gate--merged--jobs-no-repairs-checkpoint-583-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.920 [0.901, 0.938] | 0.930 | 0.985 [0.966, 1.005] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.278 [0.237, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.911 [0.892, 0.930] | 0.922 | 0.985 [0.962, 1.008] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.367, -0.346] | 0.000 | 0.000 | 7 | 0.985 [0.975, 0.994] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.254 [0.216, 0.294] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.738 [0.705, 0.770] | 0.814 | 0.865 [0.816, 0.914] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.019 [0.010, 0.029] | 0.814 | -0.410 [-0.431, -0.388] | 0.000 | 0.000 | 7 | 0.937 [0.919, 0.955] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.268 [0.228, 0.310] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.945
#### all but repairs, freight, seed 15

### replies---mnt--gate--merged--jobs-no-repairs-checkpoint-583-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.932 [0.916, 0.949] | 0.930 | 1.003 [0.986, 1.020] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.279 [0.239, 0.321] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.914 [0.895, 0.932] | 0.922 | 0.988 [0.966, 1.012] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.011 [0.004, 0.019] | 0.922 | -0.356 [-0.367, -0.343] | 0.000 | 0.000 | 7 | 0.985 [0.975, 0.994] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.255 [0.214, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.746 [0.715, 0.777] | 0.814 | 0.880 [0.831, 0.929] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.020 [0.011, 0.030] | 0.814 | -0.408 [-0.429, -0.386] | 0.000 | 0.000 | 7 | 0.937 [0.919, 0.954] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.264 [0.224, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.957
#### all but repairs, claims, seed 15

### replies---mnt--gate--merged--jobs-no-repairs-checkpoint-583-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.926 [0.907, 0.944] | 0.930 | 0.994 [0.976, 1.012] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.223 [0.182, 0.261] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.916 [0.899, 0.935] | 0.922 | 0.992 [0.972, 1.014] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.367, -0.346] | 0.000 | 0.000 | 7 | 0.984 [0.973, 0.992] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.241 [0.204, 0.276] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.749 [0.716, 0.781] | 0.814 | 0.885 [0.835, 0.935] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.019 [0.010, 0.029] | 0.814 | -0.410 [-0.430, -0.390] | 0.000 | 0.000 | 7 | 0.936 [0.917, 0.954] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.254 [0.217, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.957
#### all but repairs, tickets, seed 5

### replies---mnt--gate--merged--jobs-no-repairs-checkpoint-583-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.924 [0.904, 0.943] | 0.919 | 1.006 [0.985, 1.028] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.271 [0.230, 0.315] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.882, 0.925] | 0.919 | 0.977 [0.951, 1.003] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.003, 0.015] | 0.919 | -0.361 [-0.370, -0.350] | 0.000 | 0.000 | 7 | 0.991 [0.985, 0.997] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.253 [0.217, 0.289] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.739 [0.708, 0.770] | 0.836 | 0.833 [0.783, 0.882] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.029 [0.018, 0.041] | 0.836 | -0.377 [-0.398, -0.355] | 0.000 | 0.000 | 7 | 0.913 [0.889, 0.934] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.274 [0.241, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.939
#### all but repairs, region task, 8 past orders

### jobs-no-repairs-8.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.673 [0.638, 0.712] | 0.677 | 0.992 [0.927, 1.055] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.022 [0.012, 0.035] | 0.677 | -0.535 [-0.574, -0.498] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### all but repairs, region task, 16 past orders

### jobs-no-repairs-16.jsonl: /mnt/gate/merged/jobs-no-repairs-checkpoint-583, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.833 [0.803, 0.863] | 0.847 | 0.977 [0.944, 1.011] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.003 [0.000, 0.008] | 0.847 | -0.413 [-0.429, -0.399] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### all but freight, default, seed 15

### replies---mnt--gate--merged--jobs-no-freight-checkpoint-571-seed15-default-200x4x16.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.935 [0.917, 0.951] | 0.930 | 1.007 [0.989, 1.025] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.269 [0.230, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.909 [0.890, 0.928] | 0.922 | 0.981 [0.958, 1.005] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 6 | 0.987 [0.977, 0.995] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.224 [0.190, 0.258] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | true | 800 | 200 | 0.744 [0.712, 0.775] | 0.814 | 0.876 [0.825, 0.926] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.016 [0.007, 0.028] | 0.814 | -0.415 [-0.436, -0.391] | 0.000 | 0.000 | 6 | 0.940 [0.922, 0.956] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.265 [0.231, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.955
#### all but freight, repairs, seed 15

### replies---mnt--gate--merged--jobs-no-freight-checkpoint-571-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.936 [0.920, 0.953] | 0.930 | 1.009 [0.991, 1.027] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.269 [0.226, 0.310] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.894, 0.931] | 0.922 | 0.987 [0.963, 1.011] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 7 | 0.987 [0.977, 0.995] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.250 [0.212, 0.289] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.754 [0.724, 0.786] | 0.814 | 0.894 [0.843, 0.943] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.015 [0.006, 0.025] | 0.814 | -0.417 [-0.436, -0.396] | 0.000 | 0.000 | 7 | 0.926 [0.906, 0.944] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.269 [0.230, 0.310] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.963
#### all but freight, freight, seed 15

### replies---mnt--gate--merged--jobs-no-freight-checkpoint-571-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.910, 0.946] | 0.930 | 0.998 [0.979, 1.017] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.256 [0.215, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.911 [0.892, 0.931] | 0.922 | 0.985 [0.960, 1.011] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.013 [0.005, 0.020] | 0.922 | -0.354 [-0.366, -0.341] | 0.000 | 0.000 | 7 | 0.980 [0.968, 0.990] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.255 [0.214, 0.295] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.724 [0.691, 0.756] | 0.814 | 0.840 [0.785, 0.895] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.034 [0.021, 0.049] | 0.814 | -0.384 [-0.409, -0.356] | 0.000 | 0.000 | 7 | 0.905 [0.884, 0.925] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.941
#### all but freight, claims, seed 15

### replies---mnt--gate--merged--jobs-no-freight-checkpoint-571-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.912, 0.945] | 0.930 | 0.998 [0.981, 1.015] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.264 [0.223, 0.306] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.925 [0.906, 0.943] | 0.922 | 1.005 [0.981, 1.029] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.009 [0.003, 0.015] | 0.922 | -0.359 [-0.369, -0.348] | 0.000 | 0.000 | 7 | 0.986 [0.976, 0.994] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.247 [0.210, 0.285] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.749 [0.715, 0.781] | 0.814 | 0.885 [0.832, 0.936] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.011, 0.033] | 0.814 | -0.406 [-0.428, -0.381] | 0.000 | 0.000 | 7 | 0.927 [0.908, 0.946] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.240 [0.204, 0.275] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.963
#### all but freight, tickets, seed 5

### replies---mnt--gate--merged--jobs-no-freight-checkpoint-571-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.931 [0.911, 0.949] | 0.919 | 1.018 [0.995, 1.039] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.278 [0.234, 0.323] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.904 [0.882, 0.924] | 0.919 | 0.977 [0.953, 1.001] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.005 [0.001, 0.010] | 0.919 | -0.366 [-0.375, -0.357] | 0.000 | 0.000 | 7 | 0.991 [0.985, 0.997] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.264 [0.226, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.736 [0.705, 0.769] | 0.836 | 0.829 [0.782, 0.878] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.031 [0.020, 0.045] | 0.836 | -0.373 [-0.394, -0.351] | 0.000 | 0.000 | 7 | 0.909 [0.886, 0.930] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.273 [0.231, 0.318] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.941
#### all but freight, region task, 8 past orders

### jobs-no-freight-8.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.695 [0.658, 0.730] | 0.677 | 1.042 [0.977, 1.110] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.017 [0.007, 0.028] | 0.677 | -0.547 [-0.584, -0.510] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### all but freight, region task, 16 past orders

### jobs-no-freight-16.jsonl: /mnt/gate/merged/jobs-no-freight-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.832 [0.802, 0.862] | 0.847 | 0.974 [0.940, 1.008] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.005 [0.000, 0.012] | 0.847 | -0.410 [-0.426, -0.395] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
#### all but claims, default, seed 15

### replies---mnt--gate--merged--jobs-no-claims-checkpoint-571-seed15-default-200x4x16.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.940 [0.924, 0.955] | 0.930 | 1.014 [0.996, 1.033] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 6 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.286 [0.247, 0.325] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.912 [0.895, 0.930] | 0.922 | 0.987 [0.966, 1.008] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.011 [0.005, 0.019] | 0.922 | -0.356 [-0.367, -0.344] | 0.000 | 0.000 | 6 | 0.987 [0.977, 0.995] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.251 [0.212, 0.292] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.734 [0.701, 0.766] | 0.814 | 0.858 [0.807, 0.910] | 0.000 | 0.000 | 6 |  |  |
| exception | flipped | 800 | 200 | 0.026 [0.015, 0.039] | 0.814 | -0.397 [-0.420, -0.371] | 0.000 | 0.000 | 6 | 0.928 [0.908, 0.947] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.245 [0.209, 0.281] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.953
#### all but claims, repairs, seed 15

### replies---mnt--gate--merged--jobs-no-claims-checkpoint-571-seed15-repairs-200x4x16.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.940 [0.924, 0.955] | 0.930 | 1.014 [0.996, 1.035] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.278 [0.239, 0.316] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.911 [0.892, 0.930] | 0.922 | 0.985 [0.962, 1.007] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.011 [0.005, 0.019] | 0.922 | -0.356 [-0.366, -0.344] | 0.000 | 0.000 | 7 | 0.989 [0.980, 0.996] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.269 [0.228, 0.312] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.744 [0.711, 0.776] | 0.814 | 0.876 [0.824, 0.927] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.021 [0.012, 0.033] | 0.814 | -0.406 [-0.427, -0.384] | 0.000 | 0.000 | 7 | 0.931 [0.913, 0.948] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.264 [0.223, 0.305] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.958
#### all but claims, freight, seed 15

### replies---mnt--gate--merged--jobs-no-claims-checkpoint-571-seed15-freight-200x4x16.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.936 [0.920, 0.953] | 0.930 | 1.009 [0.990, 1.028] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.001 [0.000, 0.004] | 0.930 | -0.366 [-0.372, -0.359] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.279 [0.239, 0.321] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.911 [0.891, 0.930] | 0.922 | 0.985 [0.962, 1.010] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.010 [0.004, 0.018] | 0.922 | -0.357 [-0.368, -0.346] | 0.000 | 0.000 | 7 | 0.985 [0.975, 0.994] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.259 [0.216, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.750 [0.720, 0.781] | 0.814 | 0.887 [0.840, 0.932] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.026 [0.016, 0.039] | 0.814 | -0.397 [-0.421, -0.372] | 0.000 | 0.000 | 7 | 0.927 [0.908, 0.945] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.260 [0.221, 0.297] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.960
#### all but claims, claims, seed 15

### replies---mnt--gate--merged--jobs-no-claims-checkpoint-571-seed15-claims-200x4x16.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.939 [0.922, 0.954] | 0.930 | 1.012 [0.995, 1.032] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.930 | -0.367 [-0.374, -0.361] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.571 (n=798) |
| lookup | none | 800 | 200 | 0.284 [0.242, 0.324] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.917 [0.899, 0.936] | 0.922 | 0.994 [0.972, 1.016] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.014 [0.006, 0.022] | 0.922 | -0.352 [-0.364, -0.339] | 0.000 | 0.000 | 7 | 0.981 [0.970, 0.990] | 0.672 (n=790) |
| threshold | none | 800 | 200 | 0.259 [0.215, 0.309] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.730 [0.698, 0.761] | 0.814 | 0.852 [0.797, 0.903] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.035 [0.022, 0.048] | 0.814 | -0.381 [-0.405, -0.358] | 0.000 | 0.000 | 7 | 0.919 [0.900, 0.939] | 0.504 (n=782) |
| exception | none | 800 | 200 | 0.260 [0.219, 0.300] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.953
#### all but claims, tickets, seed 5

### replies---mnt--gate--merged--jobs-no-claims-checkpoint-571-seed5-tickets-200x4x16.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 800 | 200 | 0.929 [0.909, 0.946] | 0.919 | 1.014 [0.993, 1.035] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 800 | 200 | 0.000 [0.000, 0.000] | 0.919 | -0.373 [-0.381, -0.366] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.575 (n=794) |
| lookup | none | 800 | 200 | 0.264 [0.223, 0.306] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 800 | 200 | 0.910 [0.890, 0.928] | 0.919 | 0.987 [0.962, 1.010] | 0.000 | 0.000 | 7 |  |  |
| threshold | flipped | 800 | 200 | 0.006 [0.001, 0.013] | 0.919 | -0.364 [-0.373, -0.355] | 0.000 | 0.000 | 7 | 0.991 [0.985, 0.997] | 0.678 (n=790) |
| threshold | none | 800 | 200 | 0.246 [0.209, 0.282] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | true | 800 | 200 | 0.750 [0.716, 0.782] | 0.836 | 0.853 [0.800, 0.905] | 0.000 | 0.000 | 7 |  |  |
| exception | flipped | 800 | 200 | 0.028 [0.016, 0.040] | 0.836 | -0.379 [-0.399, -0.359] | 0.000 | 0.000 | 7 | 0.917 [0.894, 0.937] | 0.508 (n=773) |
| exception | none | 800 | 200 | 0.271 [0.231, 0.311] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |

Control without attempts, tiers whose accuracy interval lies wholly above chance: none

Mean score over the 3 tiers with true marks: 0.951
#### all but claims, region task, 8 past orders

### jobs-no-claims-8.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.695 [0.658, 0.732] | 0.677 | 1.042 [0.975, 1.111] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.017 [0.007, 0.028] | 0.677 | -0.547 [-0.583, -0.511] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.379 (n=505) |
#### all but claims, region task, 16 past orders

### jobs-no-claims-16.jsonl: /mnt/gate/merged/jobs-no-claims-checkpoint-571, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 600 | 600 | 0.837 [0.807, 0.865] | 0.847 | 0.983 [0.948, 1.016] | 0.000 | 0.000 | 7 |  |  |
| lookup | flipped | 600 | 600 | 0.002 [0.000, 0.005] | 0.847 | -0.416 [-0.432, -0.402] | 0.000 | 0.000 | 7 | 1.000 [1.000, 1.000] | 0.504 (n=575) |
