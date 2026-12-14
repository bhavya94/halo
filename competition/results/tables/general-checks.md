### sft-stage1 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.819 | -0.009 [-0.033, +0.015] |
| IFEval prompt-level loose | 541 | 0.858 | 0.854 | -0.004 [-0.026, +0.018] |
| IFEval instruction-level strict | 834 | 0.881 | 0.876 | -0.005 [-0.022, +0.012] |
| IFEval instruction-level loose | 834 | 0.902 | 0.899 | -0.002 [-0.018, +0.012] |
| BFCL simple_python | 400 | 0.955 | 0.943 | -0.012 [-0.033, +0.007] |
| BFCL simple_java | 100 | 0.630 | 0.610 | -0.020 [-0.050, +0.000] |
| BFCL simple_javascript | 50 | 0.640 | 0.500 | -0.140 [-0.260, -0.020] |
| BFCL multiple | 200 | 0.940 | 0.915 | -0.025 [-0.060, +0.010] |
| BFCL parallel | 200 | 0.925 | 0.920 | -0.005 [-0.030, +0.020] |
| BFCL parallel_multiple | 200 | 0.900 | 0.885 | -0.015 [-0.050, +0.020] |
| BFCL irrelevance | 240 | 0.887 | 0.796 | -0.092 [-0.129, -0.058] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.862 | -0.032 [-0.046, -0.019] |

### sft-replay-final-671 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.824 | -0.004 [-0.022, +0.013] |
| IFEval prompt-level loose | 541 | 0.858 | 0.860 | +0.002 [-0.018, +0.020] |
| IFEval instruction-level strict | 834 | 0.881 | 0.878 | -0.004 [-0.017, +0.010] |
| IFEval instruction-level loose | 834 | 0.902 | 0.902 | +0.000 [-0.013, +0.013] |
| BFCL simple_python | 400 | 0.955 | 0.960 | +0.005 [-0.005, +0.015] |
| BFCL simple_java | 100 | 0.630 | 0.640 | +0.010 [+0.000, +0.030] |
| BFCL simple_javascript | 50 | 0.640 | 0.680 | +0.040 [-0.040, +0.120] |
| BFCL multiple | 200 | 0.940 | 0.940 | +0.000 [-0.015, +0.015] |
| BFCL parallel | 200 | 0.925 | 0.915 | -0.010 [-0.030, +0.000] |
| BFCL parallel_multiple | 200 | 0.900 | 0.905 | +0.005 [-0.010, +0.020] |
| BFCL irrelevance | 240 | 0.887 | 0.892 | +0.004 [-0.008, +0.017] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.898 | +0.004 [-0.002, +0.009] |

### dpo-step250 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.824 | -0.004 [-0.020, +0.013] |
| IFEval prompt-level loose | 541 | 0.858 | 0.856 | -0.002 [-0.018, +0.015] |
| IFEval instruction-level strict | 834 | 0.881 | 0.882 | +0.001 [-0.011, +0.012] |
| IFEval instruction-level loose | 834 | 0.902 | 0.903 | +0.001 [-0.010, +0.012] |
| BFCL simple_python | 400 | 0.955 | 0.950 | -0.005 [-0.013, +0.000] |
| BFCL simple_java | 100 | 0.630 | 0.630 | +0.000 [-0.030, +0.030] |
| BFCL simple_javascript | 50 | 0.640 | 0.640 | +0.000 [+0.000, +0.000] |
| BFCL multiple | 200 | 0.940 | 0.940 | +0.000 [-0.020, +0.020] |
| BFCL parallel | 200 | 0.925 | 0.925 | +0.000 [+0.000, +0.000] |
| BFCL parallel_multiple | 200 | 0.900 | 0.895 | -0.005 [-0.025, +0.010] |
| BFCL irrelevance | 240 | 0.887 | 0.883 | -0.004 [-0.021, +0.008] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.891 | -0.003 [-0.009, +0.002] |

### rl1-full-500 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.826 | -0.002 [-0.018, +0.015] |
| IFEval prompt-level loose | 541 | 0.858 | 0.858 | +0.000 [-0.015, +0.017] |
| IFEval instruction-level strict | 834 | 0.881 | 0.880 | -0.001 [-0.013, +0.010] |
| IFEval instruction-level loose | 834 | 0.902 | 0.900 | -0.001 [-0.012, +0.010] |
| BFCL simple_python | 400 | 0.955 | 0.955 | +0.000 [-0.007, +0.007] |
| BFCL simple_java | 100 | 0.630 | 0.630 | +0.000 [+0.000, +0.000] |
| BFCL simple_javascript | 50 | 0.640 | 0.680 | +0.040 [+0.000, +0.100] |
| BFCL multiple | 200 | 0.940 | 0.940 | +0.000 [-0.025, +0.025] |
| BFCL parallel | 200 | 0.925 | 0.930 | +0.005 [+0.000, +0.015] |
| BFCL parallel_multiple | 200 | 0.900 | 0.895 | -0.005 [-0.020, +0.010] |
| BFCL irrelevance | 240 | 0.887 | 0.892 | +0.004 [-0.008, +0.017] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.896 | +0.002 [-0.003, +0.008] |

### rl2-t15-500 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.815 | -0.013 [-0.031, +0.007] |
| IFEval prompt-level loose | 541 | 0.858 | 0.843 | -0.015 [-0.037, +0.006] |
| IFEval instruction-level strict | 834 | 0.881 | 0.871 | -0.011 [-0.025, +0.004] |
| IFEval instruction-level loose | 834 | 0.902 | 0.888 | -0.013 [-0.028, +0.001] |
| BFCL simple_python | 400 | 0.955 | 0.960 | +0.005 [+0.000, +0.015] |
| BFCL simple_java | 100 | 0.630 | 0.630 | +0.000 [+0.000, +0.000] |
| BFCL simple_javascript | 50 | 0.640 | 0.620 | -0.020 [-0.060, +0.000] |
| BFCL multiple | 200 | 0.940 | 0.955 | +0.015 [+0.000, +0.035] |
| BFCL parallel | 200 | 0.925 | 0.935 | +0.010 [+0.000, +0.025] |
| BFCL parallel_multiple | 200 | 0.900 | 0.890 | -0.010 [-0.030, +0.010] |
| BFCL irrelevance | 240 | 0.887 | 0.879 | -0.008 [-0.029, +0.013] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.896 | +0.001 [-0.004, +0.008] |

### sft-step50 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.580 | -0.060 [-0.160, +0.040] |
| BFCL irrelevance | 240 | 0.887 | 0.825 | -0.062 [-0.096, -0.033] |

### sft-step100 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.520 | -0.120 [-0.220, -0.020] |
| BFCL irrelevance | 240 | 0.887 | 0.808 | -0.079 [-0.117, -0.046] |

### sft-step150 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.520 | -0.120 [-0.240, +0.000] |
| BFCL irrelevance | 240 | 0.887 | 0.825 | -0.062 [-0.096, -0.029] |

### sft-step300 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.500 | -0.140 [-0.260, -0.020] |
| BFCL irrelevance | 240 | 0.887 | 0.804 | -0.083 [-0.121, -0.046] |

### sft-step450 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.500 | -0.140 [-0.260, -0.020] |
| BFCL irrelevance | 240 | 0.887 | 0.800 | -0.087 [-0.125, -0.054] |

### sft-lr2e-5-step300 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.600 | -0.040 [-0.140, +0.060] |
| BFCL irrelevance | 240 | 0.887 | 0.850 | -0.037 [-0.062, -0.013] |

### sft-lr2e-5-step450 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.620 | -0.020 [-0.120, +0.080] |
| BFCL irrelevance | 240 | 0.887 | 0.850 | -0.037 [-0.067, -0.013] |

### sft-lr2e-5-step556 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.580 | -0.060 [-0.160, +0.040] |
| BFCL irrelevance | 240 | 0.887 | 0.850 | -0.037 [-0.062, -0.013] |

### sft-replay-step300 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.680 | +0.040 [+0.000, +0.100] |
| BFCL irrelevance | 240 | 0.887 | 0.883 | -0.004 [-0.021, +0.008] |

### sft-replay-step450 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.700 | +0.060 [+0.000, +0.140] |
| BFCL irrelevance | 240 | 0.887 | 0.892 | +0.004 [-0.008, +0.021] |

### sft-replay-671-full against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.821 | -0.007 [-0.028, +0.013] |
| IFEval prompt-level loose | 541 | 0.858 | 0.861 | +0.004 [-0.015, +0.022] |
| IFEval instruction-level strict | 834 | 0.881 | 0.875 | -0.006 [-0.022, +0.008] |
| IFEval instruction-level loose | 834 | 0.902 | 0.903 | +0.001 [-0.012, +0.016] |
| BFCL simple_python | 400 | 0.955 | 0.958 | +0.003 [-0.005, +0.013] |
| BFCL simple_java | 100 | 0.630 | 0.640 | +0.010 [-0.020, +0.050] |
| BFCL simple_javascript | 50 | 0.640 | 0.700 | +0.060 [+0.000, +0.140] |
| BFCL multiple | 200 | 0.940 | 0.930 | -0.010 [-0.030, +0.010] |
| BFCL parallel | 200 | 0.925 | 0.915 | -0.010 [-0.025, +0.000] |
| BFCL parallel_multiple | 200 | 0.900 | 0.890 | -0.010 [-0.035, +0.015] |
| BFCL irrelevance | 240 | 0.887 | 0.896 | +0.008 [+0.000, +0.021] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.895 | +0.001 [-0.006, +0.008] |

### env-pilot-40 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| BFCL simple_javascript | 50 | 0.640 | 0.520 | -0.120 [-0.240, +0.000] |
| BFCL irrelevance | 240 | 0.887 | 0.800 | -0.087 [-0.125, -0.054] |

### env-full-50 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.832 | +0.004 [-0.017, +0.024] |
| IFEval prompt-level loose | 541 | 0.858 | 0.858 | +0.000 [-0.020, +0.020] |
| IFEval instruction-level strict | 834 | 0.881 | 0.880 | -0.001 [-0.016, +0.012] |
| IFEval instruction-level loose | 834 | 0.902 | 0.898 | -0.004 [-0.018, +0.012] |
| BFCL simple_python | 400 | 0.955 | 0.958 | +0.003 [-0.005, +0.010] |
| BFCL simple_java | 100 | 0.630 | 0.640 | +0.010 [+0.000, +0.030] |
| BFCL simple_javascript | 50 | 0.640 | 0.680 | +0.040 [-0.040, +0.120] |
| BFCL multiple | 200 | 0.940 | 0.930 | -0.010 [-0.025, +0.000] |
| BFCL parallel | 200 | 0.925 | 0.920 | -0.005 [-0.020, +0.010] |
| BFCL parallel_multiple | 200 | 0.900 | 0.900 | +0.000 [-0.020, +0.020] |
| BFCL irrelevance | 240 | 0.887 | 0.887 | +0.000 [-0.013, +0.013] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.895 | +0.001 [-0.006, +0.007] |

### env-full-150 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.819 | -0.009 [-0.031, +0.011] |
| IFEval prompt-level loose | 541 | 0.858 | 0.854 | -0.004 [-0.026, +0.017] |
| IFEval instruction-level strict | 834 | 0.881 | 0.873 | -0.008 [-0.024, +0.006] |
| IFEval instruction-level loose | 834 | 0.902 | 0.897 | -0.005 [-0.019, +0.010] |
| BFCL simple_python | 400 | 0.955 | 0.950 | -0.005 [-0.013, +0.000] |
| BFCL simple_java | 100 | 0.630 | 0.650 | +0.020 [+0.000, +0.050] |
| BFCL simple_javascript | 50 | 0.640 | 0.720 | +0.080 [+0.020, +0.160] |
| BFCL multiple | 200 | 0.940 | 0.925 | -0.015 [-0.035, +0.000] |
| BFCL parallel | 200 | 0.925 | 0.920 | -0.005 [-0.020, +0.010] |
| BFCL parallel_multiple | 200 | 0.900 | 0.905 | +0.005 [-0.015, +0.025] |
| BFCL irrelevance | 240 | 0.887 | 0.887 | +0.000 [-0.017, +0.017] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.895 | +0.001 [-0.006, +0.008] |

### rl3-g16-500 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.830 | +0.002 [-0.013, +0.018] |
| IFEval prompt-level loose | 541 | 0.858 | 0.861 | +0.004 [-0.011, +0.018] |
| IFEval instruction-level strict | 834 | 0.881 | 0.884 | +0.002 [-0.008, +0.013] |
| IFEval instruction-level loose | 834 | 0.902 | 0.904 | +0.002 [-0.007, +0.012] |
| BFCL simple_python | 400 | 0.955 | 0.953 | -0.002 [-0.013, +0.005] |
| BFCL simple_java | 100 | 0.630 | 0.630 | +0.000 [+0.000, +0.000] |
| BFCL simple_javascript | 50 | 0.640 | 0.660 | +0.020 [+0.000, +0.060] |
| BFCL multiple | 200 | 0.940 | 0.940 | +0.000 [-0.020, +0.020] |
| BFCL parallel | 200 | 0.925 | 0.930 | +0.005 [+0.000, +0.015] |
| BFCL parallel_multiple | 200 | 0.900 | 0.900 | +0.000 [-0.015, +0.015] |
| BFCL irrelevance | 240 | 0.887 | 0.883 | -0.004 [-0.021, +0.013] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.894 | +0.000 [-0.005, +0.006] |

### mr-env-seed43-50 against base

| check | n | base | trained | trained − base [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.823 | -0.006 [-0.024, +0.013] |
| IFEval prompt-level loose | 541 | 0.858 | 0.860 | +0.002 [-0.018, +0.022] |
| IFEval instruction-level strict | 834 | 0.881 | 0.874 | -0.007 [-0.020, +0.005] |
| IFEval instruction-level loose | 834 | 0.902 | 0.899 | -0.002 [-0.016, +0.011] |
| BFCL simple_python | 400 | 0.955 | 0.958 | +0.003 [-0.005, +0.010] |
| BFCL simple_java | 100 | 0.630 | 0.640 | +0.010 [+0.000, +0.030] |
| BFCL simple_javascript | 50 | 0.640 | 0.680 | +0.040 [-0.020, +0.120] |
| BFCL multiple | 200 | 0.940 | 0.925 | -0.015 [-0.035, +0.000] |
| BFCL parallel | 200 | 0.925 | 0.925 | +0.000 [-0.015, +0.015] |
| BFCL parallel_multiple | 200 | 0.900 | 0.910 | +0.010 [+0.000, +0.025] |
| BFCL irrelevance | 240 | 0.887 | 0.892 | +0.004 [-0.008, +0.021] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.897 | +0.003 [-0.003, +0.009] |
