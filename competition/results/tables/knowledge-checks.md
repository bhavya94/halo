### stage 1 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| MMLU, exam prompt | 14042 | 0.574 | 0.666 | +0.092 [+0.085, +0.100] |
| MMLU, letter only | 14042 | 0.693 | 0.693 | +0.000 [-0.006, +0.006] |
| GSM8K, last number | 1319 | 0.887 | 0.897 | +0.010 [-0.007, +0.027] |

### final SFT, replay rows, step 671 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| MMLU, exam prompt | 14042 | 0.574 | 0.596 | +0.022 [+0.017, +0.028] |
| MMLU, letter only | 14042 | 0.693 | 0.695 | +0.003 [-0.000, +0.006] |
| GSM8K, last number | 1319 | 0.887 | 0.885 | -0.002 [-0.014, +0.010] |

### first environment run, step 50 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| MMLU, exam prompt | 14042 | 0.574 | 0.594 | +0.020 [+0.015, +0.026] |
| MMLU, letter only | 14042 | 0.693 | 0.695 | +0.002 [-0.001, +0.005] |
| GSM8K, last number | 1319 | 0.887 | 0.889 | +0.002 [-0.010, +0.013] |

### the submission, seed 43, step 50 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| MMLU, exam prompt | 14042 | 0.574 | 0.593 | +0.019 [+0.013, +0.024] |
| MMLU, letter only | 14042 | 0.693 | 0.696 | +0.004 [+0.000, +0.007] |
| GSM8K, last number | 1319 | 0.887 | 0.889 | +0.002 [-0.011, +0.014] |
