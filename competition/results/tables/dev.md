## Dev, true marks, score by tier

| run | step | lookup [95%] | threshold [95%] | exception [95%] | mean |
|---|---|---|---|---|---|
| stage 1 SFT | 50 | 0.970 [0.929, 1.006] | 0.951 [0.894, 1.010] | 0.661 [0.536, 0.789] | 0.861 |
| stage 1 SFT | 100 | 1.015 [0.980, 1.052] | 0.958 [0.900, 1.013] | 0.797 [0.685, 0.907] | 0.923 |
| stage 1 SFT | 150 | 1.007 [0.971, 1.044] | 0.966 [0.911, 1.014] | 0.797 [0.671, 0.920] | 0.923 |
| stage 1 SFT | 300 | 1.007 [0.972, 1.045] | 0.981 [0.930, 1.030] | 0.724 [0.594, 0.852] | 0.904 |
| stage 1 SFT | 450 | 1.007 [0.971, 1.042] | 0.981 [0.931, 1.028] | 0.851 [0.734, 0.960] | 0.946 |
| stage 1 SFT | 556 | 1.022 [0.985, 1.061] | 0.988 [0.938, 1.035] | 0.851 [0.726, 0.973] | 0.954 |
| stage 1 SFT, reproduced | 556 | 1.007 [0.970, 1.043] | 0.988 [0.949, 1.032] | 0.869 [0.748, 0.988] | 0.955 |
| SFT at learning rate 2e-5 | 150 | 0.985 [0.944, 1.025] | 0.958 [0.911, 1.005] | 0.769 [0.639, 0.898] | 0.904 |
| SFT at learning rate 2e-5 | 300 | 0.993 [0.958, 1.029] | 0.981 [0.930, 1.030] | 0.769 [0.649, 0.894] | 0.914 |
| SFT at learning rate 2e-5 | 450 | 1.007 [0.970, 1.047] | 0.988 [0.946, 1.030] | 0.751 [0.634, 0.875] | 0.916 |
| SFT at learning rate 2e-5 | 556 | 1.022 [0.988, 1.062] | 0.981 [0.930, 1.028] | 0.787 [0.662, 0.914] | 0.930 |
| SFT with the first replay rows | 150 | 1.000 [0.961, 1.039] | 0.891 [0.821, 0.956] | 0.606 [0.469, 0.755] | 0.832 |
| SFT with the first replay rows | 300 | 1.007 [0.965, 1.049] | 0.981 [0.927, 1.029] | 0.787 [0.655, 0.919] | 0.925 |
| SFT with the first replay rows | 450 | 1.000 [0.957, 1.042] | 0.973 [0.922, 1.021] | 0.769 [0.635, 0.904] | 0.914 |
| SFT with the first replay rows | 600 | 1.007 [0.972, 1.044] | 0.973 [0.919, 1.022] | 0.769 [0.640, 0.897] | 0.917 |
| SFT with the first replay rows | 671 | 1.022 [0.987, 1.059] | 0.973 [0.919, 1.022] | 0.787 [0.659, 0.917] | 0.928 |
| final SFT, replay rows | 300 | 1.007 [0.971, 1.045] | 0.973 [0.925, 1.021] | 0.851 [0.727, 0.973] | 0.944 |
| final SFT, replay rows | 450 | 1.000 [0.969, 1.030] | 0.988 [0.948, 1.031] | 0.797 [0.674, 0.925] | 0.928 |
| final SFT, replay rows | 600 | 1.000 [0.970, 1.031] | 1.003 [0.961, 1.047] | 0.787 [0.663, 0.920] | 0.930 |
| final SFT, replay rows | 671 | 0.985 [0.953, 1.017] | 0.988 [0.944, 1.032] | 0.806 [0.685, 0.931] | 0.926 |
| final SFT, reproduced | 671 | 0.993 [0.954, 1.033] | 0.996 [0.945, 1.047] | 0.751 [0.627, 0.882] | 0.913 |
| DPO from base | 125 | 0.844 [0.782, 0.905] | 0.778 [0.701, 0.858] | 0.588 [0.469, 0.708] | 0.737 |
| DPO from base | 250 | 0.867 [0.804, 0.927] | 0.838 [0.763, 0.915] | 0.615 [0.497, 0.739] | 0.773 |
| DPO from base | 258 | 0.874 [0.809, 0.937] | 0.823 [0.747, 0.901] | 0.606 [0.487, 0.729] | 0.768 |
| GRPO run 1 from base, temperature 1.0 | 125 | 0.881 [0.820, 0.946] | 0.749 [0.653, 0.843] | 0.516 [0.389, 0.638] | 0.715 |
| GRPO run 1 from base, temperature 1.0 | 250 | 0.859 [0.786, 0.926] | 0.749 [0.651, 0.843] | 0.425 [0.306, 0.545] | 0.678 |
| GRPO run 1 from base, temperature 1.0 | 375 | 0.815 [0.738, 0.895] | 0.801 [0.697, 0.899] | 0.299 [0.175, 0.430] | 0.638 |
| GRPO run 1 from base, temperature 1.0 | 500 | 0.911 [0.854, 0.964] | 0.831 [0.746, 0.914] | 0.643 [0.520, 0.764] | 0.795 |
| GRPO run 2 from base, temperature 1.5 | 125 | 0.852 [0.784, 0.916] | 0.771 [0.681, 0.857] | 0.588 [0.450, 0.718] | 0.737 |
| GRPO run 2 from base, temperature 1.5 | 250 | 0.948 [0.892, 1.003] | 0.861 [0.783, 0.936] | 0.625 [0.498, 0.756] | 0.811 |
| GRPO run 2 from base, temperature 1.5 | 375 | 0.881 [0.816, 0.944] | 0.853 [0.772, 0.924] | 0.579 [0.449, 0.707] | 0.771 |
| GRPO run 2 from base, temperature 1.5 | 500 | 0.978 [0.935, 1.025] | 0.853 [0.788, 0.917] | 0.652 [0.536, 0.762] | 0.828 |
| GRPO run 3 from base, 16 answers a question | 125 | 0.793 [0.714, 0.861] | 0.734 [0.650, 0.814] | 0.525 [0.401, 0.651] | 0.684 |
| GRPO run 3 from base, 16 answers a question | 250 | 0.844 [0.772, 0.914] | 0.778 [0.681, 0.867] | 0.597 [0.463, 0.723] | 0.740 |
| GRPO run 3 from base, 16 answers a question | 375 | 0.852 [0.784, 0.916] | 0.771 [0.671, 0.868] | 0.534 [0.403, 0.663] | 0.719 |
| GRPO run 3 from base, 16 answers a question | 500 | 0.548 [0.448, 0.650] | 0.666 [0.565, 0.765] | 0.317 [0.184, 0.446] | 0.510 |
| environment pilot from stage 1 | 40 | 1.052 [1.014, 1.092] | 0.981 [0.927, 1.032] | 0.851 [0.726, 0.976] | 0.961 |
| environment run on the 150-step schedule | 50 | 0.993 [0.960, 1.026] | 0.988 [0.947, 1.029] | 0.806 [0.679, 0.936] | 0.929 |
| environment run on the 150-step schedule | 100 | 1.000 [0.960, 1.040] | 0.973 [0.928, 1.018] | 0.769 [0.648, 0.885] | 0.914 |
| environment run on the 150-step schedule | 150 | 0.978 [0.938, 1.018] | 0.906 [0.853, 0.958] | 0.634 [0.512, 0.752] | 0.839 |
| environment stage at seed 43, the submission | 50 | 1.007 [0.976, 1.040] | 0.973 [0.926, 1.019] | 0.806 [0.672, 0.939] | 0.929 |

## Full tables

#### stage 1 SFT, step 50

### checkpoint-50.jsonl: checkpoint-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.905 [0.860, 0.945] | 0.925 | 0.970 [0.929, 1.006] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.885 [0.840, 0.930] | 0.918 | 0.951 [0.894, 1.010] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.615 [0.540, 0.690] | 0.802 | 0.661 [0.536, 0.789] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.861
#### stage 1 SFT, step 100

### checkpoint-100.jsonl: checkpoint-100, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.935 [0.905, 0.965] | 0.925 | 1.015 [0.980, 1.052] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.890 [0.845, 0.930] | 0.918 | 0.958 [0.900, 1.013] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.690 [0.620, 0.760] | 0.802 | 0.797 [0.685, 0.907] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.923
#### stage 1 SFT, step 150

### checkpoint-150.jsonl: checkpoint-150, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.890, 0.965] | 0.925 | 1.007 [0.971, 1.044] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.895 [0.850, 0.935] | 0.918 | 0.966 [0.911, 1.014] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.690 [0.610, 0.765] | 0.802 | 0.797 [0.671, 0.920] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.923
#### stage 1 SFT, step 300

### checkpoint-300.jsonl: checkpoint-300, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.895, 0.965] | 0.925 | 1.007 [0.972, 1.045] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.905 [0.860, 0.945] | 0.918 | 0.981 [0.930, 1.030] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.650 [0.570, 0.725] | 0.802 | 0.724 [0.594, 0.852] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.904
#### stage 1 SFT, step 450

### checkpoint-450.jsonl: checkpoint-450, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.890, 0.965] | 0.925 | 1.007 [0.971, 1.042] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.905 [0.860, 0.945] | 0.918 | 0.981 [0.931, 1.028] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.720 [0.645, 0.785] | 0.802 | 0.851 [0.734, 0.960] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.946
#### stage 1 SFT, step 556

### checkpoint-556.jsonl: checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.940 [0.905, 0.970] | 0.925 | 1.022 [0.985, 1.061] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.910 [0.865, 0.945] | 0.918 | 0.988 [0.938, 1.035] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.720 [0.645, 0.790] | 0.802 | 0.851 [0.726, 0.973] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.954
#### stage 1 SFT, reproduced, step 556

### checkpoint-556.jsonl: checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.890, 0.965] | 0.925 | 1.007 [0.970, 1.043] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.910 [0.875, 0.945] | 0.918 | 0.988 [0.949, 1.032] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.730 [0.655, 0.800] | 0.802 | 0.869 [0.748, 0.988] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.955
#### SFT at learning rate 2e-5, step 150

### checkpoint-150.jsonl: checkpoint-150, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.915 [0.875, 0.950] | 0.925 | 0.985 [0.944, 1.025] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.890 [0.850, 0.930] | 0.918 | 0.958 [0.911, 1.005] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.675 [0.595, 0.750] | 0.802 | 0.769 [0.639, 0.898] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.904
#### SFT at learning rate 2e-5, step 300

### checkpoint-300.jsonl: checkpoint-300, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.920 [0.880, 0.955] | 0.925 | 0.993 [0.958, 1.029] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.905 [0.860, 0.945] | 0.918 | 0.981 [0.930, 1.030] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.675 [0.595, 0.750] | 0.802 | 0.769 [0.649, 0.894] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.914
#### SFT at learning rate 2e-5, step 450

### checkpoint-450.jsonl: checkpoint-450, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.895, 0.965] | 0.925 | 1.007 [0.970, 1.047] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.910 [0.870, 0.945] | 0.918 | 0.988 [0.946, 1.030] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.665 [0.590, 0.740] | 0.802 | 0.751 [0.634, 0.875] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.916
#### SFT at learning rate 2e-5, step 556

### checkpoint-556.jsonl: checkpoint-556, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.940 [0.905, 0.970] | 0.925 | 1.022 [0.988, 1.062] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.905 [0.860, 0.940] | 0.918 | 0.981 [0.930, 1.028] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.685 [0.610, 0.760] | 0.802 | 0.787 [0.662, 0.914] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.930
#### SFT with the first replay rows, step 150

### checkpoint-150.jsonl: checkpoint-150, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.925 [0.890, 0.955] | 0.925 | 1.000 [0.961, 1.039] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.845 [0.795, 0.890] | 0.918 | 0.891 [0.821, 0.956] | 0.000 | 0.000 | 6 |  |  |
| exception | true | 200 | 50 | 0.585 [0.505, 0.670] | 0.802 | 0.606 [0.469, 0.755] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.832
#### SFT with the first replay rows, step 300

### checkpoint-300.jsonl: checkpoint-300, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.890, 0.965] | 0.925 | 1.007 [0.965, 1.049] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.905 [0.860, 0.945] | 0.918 | 0.981 [0.927, 1.029] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.685 [0.605, 0.765] | 0.802 | 0.787 [0.655, 0.919] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.925
#### SFT with the first replay rows, step 450

### checkpoint-450.jsonl: checkpoint-450, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.925 [0.885, 0.960] | 0.925 | 1.000 [0.957, 1.042] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.900 [0.855, 0.940] | 0.918 | 0.973 [0.922, 1.021] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.675 [0.595, 0.755] | 0.802 | 0.769 [0.635, 0.904] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.914
#### SFT with the first replay rows, step 600

### checkpoint-600.jsonl: checkpoint-600, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.890, 0.965] | 0.925 | 1.007 [0.972, 1.044] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.900 [0.855, 0.940] | 0.918 | 0.973 [0.919, 1.022] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.675 [0.595, 0.755] | 0.802 | 0.769 [0.640, 0.897] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.917
#### SFT with the first replay rows, step 671

### checkpoint-671.jsonl: checkpoint-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.940 [0.905, 0.970] | 0.925 | 1.022 [0.987, 1.059] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.900 [0.855, 0.940] | 0.918 | 0.973 [0.919, 1.022] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.685 [0.605, 0.765] | 0.802 | 0.787 [0.659, 0.917] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.928
#### final SFT, replay rows, step 300

### checkpoint-300.jsonl: checkpoint-300, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.890, 0.965] | 0.925 | 1.007 [0.971, 1.045] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.900 [0.860, 0.940] | 0.918 | 0.973 [0.925, 1.021] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.720 [0.645, 0.790] | 0.802 | 0.851 [0.727, 0.973] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.944
#### final SFT, replay rows, step 450

### checkpoint-450.jsonl: checkpoint-450, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.925 [0.890, 0.960] | 0.925 | 1.000 [0.969, 1.030] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.910 [0.875, 0.940] | 0.918 | 0.988 [0.948, 1.031] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.690 [0.615, 0.765] | 0.802 | 0.797 [0.674, 0.925] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.928
#### final SFT, replay rows, step 600

### checkpoint-600.jsonl: checkpoint-600, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.925 [0.890, 0.960] | 0.925 | 1.000 [0.970, 1.031] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.920 [0.885, 0.950] | 0.918 | 1.003 [0.961, 1.047] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.685 [0.605, 0.765] | 0.802 | 0.787 [0.663, 0.920] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.930
#### final SFT, replay rows, step 671

### sft-replay-final-671.jsonl: /mnt/gate/merged/sft-replay-final-671, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.915 [0.875, 0.950] | 0.925 | 0.985 [0.953, 1.017] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.910 [0.875, 0.945] | 0.918 | 0.988 [0.944, 1.032] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.695 [0.620, 0.770] | 0.802 | 0.806 [0.685, 0.931] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.926
#### final SFT, reproduced, step 671

### repro-replay.jsonl: /mnt/gate/checkpoints/repro-replay/checkpoints/sft-qwen3-4b-mark-reading-replay-lora/merged, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.920 [0.880, 0.960] | 0.925 | 0.993 [0.954, 1.033] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.915 [0.870, 0.950] | 0.918 | 0.996 [0.945, 1.047] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.665 [0.590, 0.740] | 0.802 | 0.751 [0.627, 0.882] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.913
#### DPO from base, step 125

### checkpoint-125.jsonl: checkpoint-125, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.820 [0.770, 0.870] | 0.925 | 0.844 [0.782, 0.905] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.770 [0.710, 0.830] | 0.918 | 0.778 [0.701, 0.858] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.575 [0.500, 0.650] | 0.802 | 0.588 [0.469, 0.708] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.737
#### DPO from base, step 250

### checkpoint-250.jsonl: checkpoint-250, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.835 [0.785, 0.885] | 0.925 | 0.867 [0.804, 0.927] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.810 [0.755, 0.865] | 0.918 | 0.838 [0.763, 0.915] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.590 [0.520, 0.665] | 0.802 | 0.615 [0.497, 0.739] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.773
#### DPO from base, step 258

### checkpoint-258.jsonl: checkpoint-258, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.840 [0.790, 0.890] | 0.925 | 0.874 [0.809, 0.937] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.800 [0.745, 0.855] | 0.918 | 0.823 [0.747, 0.901] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.585 [0.515, 0.660] | 0.802 | 0.606 [0.487, 0.729] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.768
#### GRPO run 1 from base, temperature 1.0, step 125

### checkpoint-125.jsonl: checkpoint-125, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.845 [0.795, 0.895] | 0.925 | 0.881 [0.820, 0.946] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.750 [0.680, 0.820] | 0.918 | 0.749 [0.653, 0.843] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.535 [0.465, 0.610] | 0.802 | 0.516 [0.389, 0.638] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.715
#### GRPO run 1 from base, temperature 1.0, step 250

### checkpoint-250.jsonl: checkpoint-250, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.830 [0.775, 0.885] | 0.925 | 0.859 [0.786, 0.926] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.750 [0.680, 0.815] | 0.918 | 0.749 [0.651, 0.843] | 0.000 | 0.000 | 6 |  |  |
| exception | true | 200 | 50 | 0.485 [0.415, 0.555] | 0.802 | 0.425 [0.306, 0.545] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.678
#### GRPO run 1 from base, temperature 1.0, step 375

### checkpoint-375.jsonl: checkpoint-375, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.800 [0.745, 0.860] | 0.925 | 0.815 [0.738, 0.895] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.785 [0.710, 0.855] | 0.918 | 0.801 [0.697, 0.899] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.415 [0.345, 0.490] | 0.802 | 0.299 [0.175, 0.430] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.638
#### GRPO run 1 from base, temperature 1.0, step 500

### checkpoint-500.jsonl: checkpoint-500, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.865 [0.815, 0.910] | 0.925 | 0.911 [0.854, 0.964] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.805 [0.745, 0.865] | 0.918 | 0.831 [0.746, 0.914] | 0.000 | 0.000 | 6 |  |  |
| exception | true | 200 | 50 | 0.605 [0.530, 0.680] | 0.802 | 0.643 [0.520, 0.764] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.795
#### GRPO run 2 from base, temperature 1.5, step 125

### checkpoint-125.jsonl: checkpoint-125, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.825 [0.775, 0.875] | 0.925 | 0.852 [0.784, 0.916] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.765 [0.700, 0.830] | 0.918 | 0.771 [0.681, 0.857] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.575 [0.495, 0.655] | 0.802 | 0.588 [0.450, 0.718] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.737
#### GRPO run 2 from base, temperature 1.5, step 250

### checkpoint-250.jsonl: checkpoint-250, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.890 [0.840, 0.935] | 0.925 | 0.948 [0.892, 1.003] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.825 [0.770, 0.880] | 0.918 | 0.861 [0.783, 0.936] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.595 [0.515, 0.675] | 0.802 | 0.625 [0.498, 0.756] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.811
#### GRPO run 2 from base, temperature 1.5, step 375

### checkpoint-375.jsonl: checkpoint-375, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.845 [0.795, 0.895] | 0.925 | 0.881 [0.816, 0.944] | 0.010 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.820 [0.760, 0.870] | 0.918 | 0.853 [0.772, 0.924] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.570 [0.495, 0.650] | 0.802 | 0.579 [0.449, 0.707] | 0.010 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.771
#### GRPO run 2 from base, temperature 1.5, step 500

### checkpoint-500.jsonl: checkpoint-500, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.910 [0.870, 0.950] | 0.925 | 0.978 [0.935, 1.025] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.820 [0.775, 0.865] | 0.918 | 0.853 [0.788, 0.917] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.610 [0.540, 0.680] | 0.802 | 0.652 [0.536, 0.762] | 0.005 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.828
#### GRPO run 3 from base, 16 answers a question, step 125

### checkpoint-125.jsonl: checkpoint-125, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.785 [0.725, 0.845] | 0.925 | 0.793 [0.714, 0.861] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.740 [0.680, 0.795] | 0.918 | 0.734 [0.650, 0.814] | 0.000 | 0.000 | 6 |  |  |
| exception | true | 200 | 50 | 0.540 [0.465, 0.615] | 0.802 | 0.525 [0.401, 0.651] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.684
#### GRPO run 3 from base, 16 answers a question, step 250

### checkpoint-250.jsonl: checkpoint-250, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.820 [0.760, 0.875] | 0.925 | 0.844 [0.772, 0.914] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.770 [0.705, 0.830] | 0.918 | 0.778 [0.681, 0.867] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.580 [0.500, 0.655] | 0.802 | 0.597 [0.463, 0.723] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.740
#### GRPO run 3 from base, 16 answers a question, step 375

### checkpoint-375.jsonl: checkpoint-375, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.825 [0.775, 0.880] | 0.925 | 0.852 [0.784, 0.916] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.765 [0.695, 0.835] | 0.918 | 0.771 [0.671, 0.868] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.545 [0.465, 0.625] | 0.802 | 0.534 [0.403, 0.663] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.719
#### GRPO run 3 from base, 16 answers a question, step 500

### checkpoint-500.jsonl: checkpoint-500, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.620 [0.550, 0.690] | 0.925 | 0.548 [0.448, 0.650] | 0.005 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.695 [0.625, 0.760] | 0.918 | 0.666 [0.565, 0.765] | 0.000 | 0.000 | 6 |  |  |
| exception | true | 200 | 50 | 0.425 [0.350, 0.495] | 0.802 | 0.317 [0.184, 0.446] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.510
#### environment pilot from stage 1, step 40

### env-pilot-40.jsonl: /mnt/gate/merged/env-pilot-40, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.960 [0.930, 0.985] | 0.925 | 1.052 [1.014, 1.092] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.905 [0.860, 0.945] | 0.918 | 0.981 [0.927, 1.032] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.720 [0.640, 0.795] | 0.802 | 0.851 [0.726, 0.976] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.961
#### environment run on the 150-step schedule, step 50

### mr-env-full-50.jsonl: /mnt/gate/merged/mr-env-full-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.920 [0.880, 0.955] | 0.925 | 0.993 [0.960, 1.026] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.910 [0.875, 0.940] | 0.918 | 0.988 [0.947, 1.029] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.695 [0.615, 0.775] | 0.802 | 0.806 [0.679, 0.936] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.929
#### environment run on the 150-step schedule, step 100

### mr-env-full-100.jsonl: /mnt/gate/merged/mr-env-full-100, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.925 [0.885, 0.960] | 0.925 | 1.000 [0.960, 1.040] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.900 [0.860, 0.935] | 0.918 | 0.973 [0.928, 1.018] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.675 [0.595, 0.750] | 0.802 | 0.769 [0.648, 0.885] | 0.000 | 0.000 | 7 |  |  |

Mean score over the 3 tiers with true marks: 0.914
#### environment run on the 150-step schedule, step 150

### mr-env-full-150.jsonl: /mnt/gate/merged/mr-env-full-150, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.910 [0.870, 0.950] | 0.925 | 0.978 [0.938, 1.018] | 0.000 | 0.000 | 6 |  |  |
| threshold | true | 200 | 50 | 0.855 [0.805, 0.900] | 0.918 | 0.906 [0.853, 0.958] | 0.000 | 0.000 | 6 |  |  |
| exception | true | 200 | 50 | 0.600 [0.525, 0.670] | 0.802 | 0.634 [0.512, 0.752] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.839
#### environment stage at seed 43, the submission, step 50

### mr-env-seed43-50.jsonl: /mnt/gate/merged/mr-env-seed43-50, direct mode, {'temperature': 0.0, 'max_tokens': 32, 'top_p': None, 'top_k': None, 'seed': None}

| tier | marks | replies | rules | accuracy [95%] | perfect | score [95%] | no route | truncated | mean tokens | follows a flipped mark [95%] | its chance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lookup | true | 200 | 50 | 0.930 [0.900, 0.960] | 0.925 | 1.007 [0.976, 1.040] | 0.000 | 0.000 | 7 |  |  |
| threshold | true | 200 | 50 | 0.900 [0.860, 0.935] | 0.918 | 0.973 [0.926, 1.019] | 0.000 | 0.000 | 7 |  |  |
| exception | true | 200 | 50 | 0.695 [0.615, 0.775] | 0.802 | 0.806 [0.672, 0.939] | 0.000 | 0.000 | 6 |  |  |

Mean score over the 3 tiers with true marks: 0.929
