## Rehearsal of reproduce.sh: row files against the submission's

| rows file | rebuilt sha256 | submission sha256 | verdict |
|---|---|---|---|
| pilot-seed0-direct | ef529fd8c97fc21d | df416a837576816b | same rows once the route list is dropped |
| gate-seed1-direct | 770aeaea0dd872e4 | 984974c4fb3b43d3 | same rows once the route list is dropped |
| gate-seed1-direct-8attempts | 22533c6aea75f2f1 | 22533c6aea75f2f1 | byte-identical |
| dev-seed3-direct | eccd4841199fa31a | eccd4841199fa31a | byte-identical |
| heldout-seed4-direct | 633ad40fe85fd4c1 | 633ad40fe85fd4c1 | byte-identical |
| sft-seed2 | cdd4bc3fa32ec964 | cdd4bc3fa32ec964 | byte-identical |
| replay-seed2 | 58f7f446e7fcc132 | 58f7f446e7fcc132 | byte-identical |
| episode-eval-seed6-items | d89dd5276c1d63a8 | d89dd5276c1d63a8 | byte-identical |
| episode-eval-seed7-items | f9b9b4fe8a7b49b5 | f9b9b4fe8a7b49b5 | byte-identical |
| episode-seed2 | 9b02c097808fcc2e | 9b02c097808fcc2e | byte-identical |

## Rehearsal: training logs against the submission's runs

| final SFT | logged steps | step 1 loss | mean and largest gap in logged loss | mean of last 10 logged losses | last eval loss |
|---|---|---|---|---|---|
| submission's run, rebuilt | 68 | 0.7836, 0.7836 | 0.00078, 0.00990 | 0.1275, 0.1278 | 0.0840, 0.0848 |

| environment stage | steps with a logged reward | step 1 reward | mean of the logged rewards | last logged reward |
|---|---|---|---|---|
| submission's run, rebuilt | 1, 10, 20, 30, 40, 50 | 0.4674, 0.4674 | 0.5054, 0.5144 | 0.5182, 0.5691 |

## Rehearsal: gate and a fresh seed, true marks, score by tier

| check | model | lookup [95%] | threshold [95%] | exception [95%] | mean |
|---|---|---|---|---|---|
| gate, seed 1 | submission | 1.006 [0.988, 1.026] | 0.971 [0.948, 0.995] | 0.814 [0.762, 0.864] | 0.930 |
| gate, seed 1 | rebuilt by reproduce.sh | 0.979 [0.960, 0.998] | 0.975 [0.951, 0.999] | 0.790 [0.739, 0.842] | 0.915 |
| fresh seed 11 | submission | 0.984 [0.968, 0.999] | 0.983 [0.955, 1.009] | 0.885 [0.833, 0.938] | 0.951 |
| fresh seed 11 | rebuilt by reproduce.sh | 1.000 [0.983, 1.017] | 0.991 [0.966, 1.017] | 0.865 [0.814, 0.919] | 0.952 |

## Rehearsal: own-memory episodes, seed 7, chat form

#### submission, seed 7, chat form

### own memory as chat turns: /mnt/gate/merged/mr-env-seed43-50, seed 7, default names, 600 episodes of 24 orders

| tier | orders | episodes | accuracy [95%] | perfect reader, same memory | score [95%] | no route |
|---|---|---|---|---|---|---|
| lookup | 1-6 | 200 | 0.448 [0.415, 0.483] | 0.457 | 0.954 [0.846, 1.059] | 0.000 |
| lookup | 7-12 | 200 | 0.814 [0.790, 0.838] | 0.834 | 0.967 [0.936, 0.996] | 0.000 |
| lookup | 13-18 | 200 | 0.923 [0.906, 0.941] | 0.953 | 0.958 [0.941, 0.976] | 0.000 |
| lookup | 19-24 | 200 | 0.958 [0.943, 0.972] | 0.991 | 0.956 [0.937, 0.973] | 0.000 |
| threshold | 1-6 | 200 | 0.513 [0.480, 0.547] | 0.551 | 0.874 [0.785, 0.950] | 0.000 |
| threshold | 7-12 | 200 | 0.806 [0.782, 0.829] | 0.867 | 0.901 [0.867, 0.932] | 0.000 |
| threshold | 13-18 | 200 | 0.877 [0.857, 0.897] | 0.927 | 0.926 [0.902, 0.950] | 0.000 |
| threshold | 19-24 | 200 | 0.896 [0.876, 0.914] | 0.946 | 0.928 [0.905, 0.948] | 0.000 |
| exception | 1-6 | 200 | 0.374 [0.343, 0.405] | 0.396 | 0.853 [0.683, 1.007] | 0.000 |
| exception | 7-12 | 200 | 0.608 [0.578, 0.638] | 0.690 | 0.815 [0.757, 0.871] | 0.000 |
| exception | 13-18 | 200 | 0.718 [0.689, 0.745] | 0.862 | 0.764 [0.724, 0.800] | 0.000 |
| exception | 19-24 | 200 | 0.746 [0.718, 0.774] | 0.921 | 0.739 [0.699, 0.777] | 0.000 |
#### rebuilt by reproduce.sh, seed 7, chat form

### own memory as chat turns: /mnt/gate/rehearsal/b52252f6/checkpoints/mark-reading-episode-qwen3-4b-lora/merged, seed 7, default names, 600 episodes of 24 orders

| tier | orders | episodes | accuracy [95%] | perfect reader, same memory | score [95%] | no route |
|---|---|---|---|---|---|---|
| lookup | 1-6 | 200 | 0.437 [0.403, 0.472] | 0.452 | 0.922 [0.798, 1.031] | 0.000 |
| lookup | 7-12 | 200 | 0.825 [0.802, 0.848] | 0.835 | 0.982 [0.954, 1.010] | 0.000 |
| lookup | 13-18 | 200 | 0.937 [0.919, 0.953] | 0.957 | 0.971 [0.954, 0.989] | 0.000 |
| lookup | 19-24 | 200 | 0.972 [0.958, 0.984] | 0.992 | 0.973 [0.955, 0.987] | 0.000 |
| threshold | 1-6 | 200 | 0.521 [0.488, 0.552] | 0.553 | 0.893 [0.811, 0.969] | 0.000 |
| threshold | 7-12 | 200 | 0.815 [0.790, 0.840] | 0.874 | 0.905 [0.871, 0.939] | 0.000 |
| threshold | 13-18 | 200 | 0.875 [0.853, 0.894] | 0.929 | 0.920 [0.892, 0.944] | 0.000 |
| threshold | 19-24 | 200 | 0.905 [0.887, 0.922] | 0.950 | 0.936 [0.915, 0.955] | 0.000 |
| exception | 1-6 | 200 | 0.370 [0.339, 0.401] | 0.393 | 0.839 [0.660, 1.001] | 0.000 |
| exception | 7-12 | 200 | 0.582 [0.546, 0.618] | 0.686 | 0.761 [0.693, 0.830] | 0.000 |
| exception | 13-18 | 200 | 0.721 [0.693, 0.750] | 0.857 | 0.775 [0.736, 0.814] | 0.000 |
| exception | 19-24 | 200 | 0.732 [0.703, 0.759] | 0.914 | 0.725 [0.687, 0.763] | 0.000 |
