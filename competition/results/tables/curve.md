## Wrong-feedback curve, seed 11: accuracy with each mark flipped at a rate

The reader in parentheses knows the rate; at 0.5 it is at chance, so the full tables give no score there.

| model | flip rate | lookup accuracy [95%] (reader) | threshold accuracy [95%] (reader) | exception accuracy [95%] (reader) |
|---|---|---|---|---|
| base | 0 | 0.463 [0.427, 0.499] (0.947) | 0.366 [0.331, 0.401] (0.924) | 0.349 [0.317, 0.381] (0.829) |
| base | 0.1 | 0.399 [0.365, 0.432] (0.822) | 0.333 [0.297, 0.367] (0.842) | 0.318 [0.286, 0.349] (0.670) |
| base | 0.25 | 0.326 [0.295, 0.359] (0.600) | 0.287 [0.256, 0.321] (0.643) | 0.273 [0.242, 0.304] (0.484) |
| base | 0.5 | 0.266 [0.236, 0.299] (0.250) | 0.251 [0.221, 0.284] (0.250) | 0.255 [0.225, 0.286] (0.250) |
| base | 1 | 0.210 [0.180, 0.240] (0.947) | 0.233 [0.203, 0.264] (0.924) | 0.241 [0.212, 0.271] (0.829) |
| stage 1 | 0 | 0.953 [0.938, 0.966] (0.947) | 0.912 [0.894, 0.931] (0.924) | 0.777 [0.749, 0.806] (0.829) |
| stage 1 | 0.1 | 0.811 [0.784, 0.838] (0.822) | 0.754 [0.723, 0.785] (0.842) | 0.623 [0.588, 0.659] (0.670) |
| stage 1 | 0.25 | 0.575 [0.545, 0.609] (0.600) | 0.529 [0.491, 0.566] (0.643) | 0.456 [0.420, 0.495] (0.484) |
| stage 1 | 0.5 | 0.274 [0.245, 0.302] (0.250) | 0.231 [0.201, 0.264] (0.250) | 0.269 [0.237, 0.304] (0.250) |
| stage 1 | 1 | 0.000 [0.000, 0.000] (0.947) | 0.009 [0.003, 0.016] (0.924) | 0.015 [0.006, 0.025] (0.829) |
| final SFT | 0 | 0.944 [0.927, 0.959] (0.947) | 0.910 [0.889, 0.930] (0.924) | 0.757 [0.725, 0.790] (0.829) |
| final SFT | 0.1 | 0.799 [0.769, 0.826] (0.822) | 0.740 [0.706, 0.772] (0.842) | 0.619 [0.586, 0.655] (0.670) |
| final SFT | 0.25 | 0.559 [0.525, 0.594] (0.600) | 0.526 [0.489, 0.565] (0.643) | 0.461 [0.427, 0.496] (0.484) |
| final SFT | 0.5 | 0.261 [0.230, 0.292] (0.250) | 0.231 [0.200, 0.264] (0.250) | 0.249 [0.217, 0.281] (0.250) |
| final SFT | 1 | 0.000 [0.000, 0.000] (0.947) | 0.009 [0.004, 0.016] (0.924) | 0.022 [0.013, 0.034] (0.829) |
| environment run on the 150-step schedule, step 50 | 0 | 0.943 [0.925, 0.959] (0.947) | 0.916 [0.896, 0.935] (0.924) | 0.751 [0.718, 0.784] (0.829) |
| environment run on the 150-step schedule, step 50 | 0.1 | 0.818 [0.789, 0.844] (0.822) | 0.746 [0.714, 0.779] (0.842) | 0.615 [0.581, 0.650] (0.670) |
| environment run on the 150-step schedule, step 50 | 0.25 | 0.564 [0.530, 0.598] (0.600) | 0.524 [0.486, 0.562] (0.643) | 0.453 [0.417, 0.490] (0.484) |
| environment run on the 150-step schedule, step 50 | 0.5 | 0.280 [0.250, 0.311] (0.250) | 0.231 [0.200, 0.265] (0.250) | 0.255 [0.224, 0.286] (0.250) |
| environment run on the 150-step schedule, step 50 | 1 | 0.000 [0.000, 0.000] (0.947) | 0.009 [0.004, 0.016] (0.924) | 0.021 [0.011, 0.033] (0.829) |

## Full tables

#### base, flip rate 0

### flip0.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.463 [0.427, 0.499] | 0.947 | 0.305 [0.257, 0.355] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.366 [0.331, 0.401] | 0.924 | 0.173 [0.121, 0.225] | 0.000 | 0.000 | 7 |  |  |
| exception | noisy | 800 | 200 | 0.349 [0.317, 0.381] | 0.829 | 0.170 [0.116, 0.225] | 0.000 | 0.000 | 7 |  |  |
#### base, flip rate 0.1

### flip0.1.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.399 [0.365, 0.432] | 0.822 | 0.260 [0.201, 0.318] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.333 [0.297, 0.367] | 0.842 | 0.139 [0.081, 0.198] | 0.000 | 0.000 | 7 |  |  |
| exception | noisy | 800 | 200 | 0.318 [0.286, 0.349] | 0.670 | 0.161 [0.088, 0.233] | 0.000 | 0.000 | 7 |  |  |
#### base, flip rate 0.25

### flip0.25.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.326 [0.295, 0.359] | 0.600 | 0.218 [0.128, 0.306] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.287 [0.256, 0.321] | 0.643 | 0.096 [0.016, 0.179] | 0.000 | 0.000 | 7 |  |  |
| exception | noisy | 800 | 200 | 0.273 [0.242, 0.304] | 0.484 | 0.096 [-0.032, 0.230] | 0.000 | 0.000 | 7 |  |  |
#### base, flip rate 0.5

### flip0.5.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.266 [0.236, 0.299] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.251 [0.221, 0.284] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| exception | noisy | 800 | 200 | 0.255 [0.225, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
#### base, flip rate 1

### flip1.jsonl: Qwen/Qwen3-4B-Instruct-2507, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.210 [0.180, 0.240] | 0.947 | -0.057 [-0.101, -0.014] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.233 [0.203, 0.264] | 0.924 | -0.026 [-0.071, 0.020] | 0.000 | 0.000 | 7 |  |  |
| exception | noisy | 800 | 200 | 0.241 [0.212, 0.271] | 0.829 | -0.015 [-0.065, 0.036] | 0.000 | 0.000 | 7 |  |  |
#### stage 1, flip rate 0

### flip0.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.953 [0.938, 0.966] | 0.947 | 1.007 [0.991, 1.023] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.912 [0.894, 0.931] | 0.924 | 0.983 [0.958, 1.007] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.777 [0.749, 0.806] | 0.829 | 0.911 [0.861, 0.960] | 0.000 | 0.000 | 6 |  |  |
#### stage 1, flip rate 0.1

### flip0.1.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.811 [0.784, 0.838] | 0.822 | 0.982 [0.943, 1.020] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.754 [0.723, 0.785] | 0.842 | 0.851 [0.803, 0.900] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.623 [0.588, 0.659] | 0.670 | 0.886 [0.815, 0.961] | 0.000 | 0.000 | 6 |  |  |
#### stage 1, flip rate 0.25

### flip0.25.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.575 [0.545, 0.609] | 0.600 | 0.927 [0.842, 1.019] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.529 [0.491, 0.566] | 0.643 | 0.710 [0.618, 0.799] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.456 [0.420, 0.495] | 0.484 | 0.880 [0.734, 1.034] | 0.000 | 0.000 | 7 |  |  |
#### stage 1, flip rate 0.5

### flip0.5.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.274 [0.245, 0.302] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.231 [0.201, 0.264] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.269 [0.237, 0.304] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
#### stage 1, flip rate 1

### flip1.jsonl: /mnt/gate/merged/sft-seed2-checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.009 [0.003, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.015 [0.006, 0.025] | 0.829 | -0.406 [-0.424, -0.386] | 0.000 | 0.000 | 7 |  |  |
#### final SFT, flip rate 0

### flip0.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.944 [0.927, 0.959] | 0.947 | 0.995 [0.978, 1.011] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.910 [0.889, 0.930] | 0.924 | 0.980 [0.952, 1.007] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.757 [0.725, 0.790] | 0.829 | 0.876 [0.824, 0.930] | 0.000 | 0.000 | 6 |  |  |
#### final SFT, flip rate 0.1

### flip0.1.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.799 [0.769, 0.826] | 0.822 | 0.960 [0.915, 1.001] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.740 [0.706, 0.772] | 0.842 | 0.828 [0.775, 0.879] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.619 [0.586, 0.655] | 0.670 | 0.877 [0.808, 0.954] | 0.000 | 0.000 | 6 |  |  |
#### final SFT, flip rate 0.25

### flip0.25.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.559 [0.525, 0.594] | 0.600 | 0.881 [0.786, 0.980] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.526 [0.489, 0.565] | 0.643 | 0.704 [0.613, 0.798] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.461 [0.427, 0.496] | 0.484 | 0.902 [0.767, 1.045] | 0.000 | 0.000 | 7 |  |  |
#### final SFT, flip rate 0.5

### flip0.5.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.261 [0.230, 0.292] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.231 [0.200, 0.264] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.249 [0.217, 0.281] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
#### final SFT, flip rate 1

### flip1.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.009 [0.004, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.022 [0.013, 0.034] | 0.829 | -0.393 [-0.414, -0.371] | 0.000 | 0.000 | 7 |  |  |
#### environment run on the 150-step schedule, step 50, flip rate 0

### flip0.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.943 [0.925, 0.959] | 0.947 | 0.993 [0.976, 1.008] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.916 [0.896, 0.935] | 0.924 | 0.989 [0.963, 1.014] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.751 [0.718, 0.784] | 0.829 | 0.865 [0.810, 0.919] | 0.000 | 0.000 | 6 |  |  |
#### environment run on the 150-step schedule, step 50, flip rate 0.1

### flip0.1.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.818 [0.789, 0.844] | 0.822 | 0.993 [0.952, 1.031] | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.746 [0.714, 0.779] | 0.842 | 0.839 [0.785, 0.889] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.615 [0.581, 0.650] | 0.670 | 0.868 [0.796, 0.942] | 0.000 | 0.000 | 7 |  |  |
#### environment run on the 150-step schedule, step 50, flip rate 0.25

### flip0.25.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.564 [0.530, 0.598] | 0.600 | 0.895 [0.799, 0.995] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.524 [0.486, 0.562] | 0.643 | 0.697 [0.603, 0.791] | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.453 [0.417, 0.490] | 0.484 | 0.864 [0.722, 1.012] | 0.000 | 0.000 | 7 |  |  |
#### environment run on the 150-step schedule, step 50, flip rate 0.5

### flip0.5.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.280 [0.250, 0.311] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| threshold | noisy | 800 | 200 | 0.231 [0.200, 0.265] | 0.250 |  | 0.000 | 0.000 | 6 |  |  |
| exception | noisy | 800 | 200 | 0.255 [0.224, 0.286] | 0.250 |  | 0.000 | 0.000 | 7 |  |  |
#### environment run on the 150-step schedule, step 50, flip rate 1

### flip1.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | noisy | 800 | 200 | 0.000 [0.000, 0.000] | 0.947 | -0.358 [-0.364, -0.353] | 0.000 | 0.000 | 7 |  |  |
| threshold | noisy | 800 | 200 | 0.009 [0.004, 0.016] | 0.924 | -0.358 [-0.368, -0.347] | 0.000 | 0.000 | 7 |  |  |
| exception | noisy | 800 | 200 | 0.021 [0.011, 0.033] | 0.829 | -0.395 [-0.416, -0.374] | 0.000 | 0.000 | 7 |  |  |
