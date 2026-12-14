#!/bin/bash
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-06 16:41 UTC), with one path
# masked: <scratch> stands for the folder it ran from.
# It started the Modal runs after the submission's environment run, as `after_repeat.sh mr-env-seed43`: the fetch of
# step 50 from the bucket, its merge onto the final SFT model, the checks the pass rule reads, and IFEval and BFCL.
# It cannot run from here as it stands: D names the folder it ran from.
# after_repeat.sh <run>: the environment repeat's step 50 fetched from the bucket, merged onto the final SFT model,
# then the pass-rule checks (seed-7 chat episodes, gate, fresh seeds, dev) and IFEval and BFCL, launched detached.
D="<scratch>"
run=$1; cd $D || exit 1
./watched_run.sh run-$run-fetch.log mark-reading-train 1500 modal_train.py::fetch --run "$run" || exit 1
grep -q "checkpoint-50/adapter_model.safetensors" run-$run-fetch.log || { echo "no step-50 adapter"; exit 1; }
./watched_run.sh run-$run-merge.log mark-reading-general 3600 modal_general.py::merge_env --run "$run" --steps 50 \
  --base-path /outputs/models/sft-replay-final-671 --base-on-volume /mnt/gate/merged/sft-replay-final-671 || exit 1
grep -qE "merge exit 0|already merged" run-$run-merge.log || { echo "merge failed"; tail -20 run-$run-merge.log; exit 1; }
./watched_run.sh run-$run-checks-launch.log mark-reading-train 900 --detach modal_train.py::repeat_checks \
  --label "$run-50" --path "/mnt/gate/merged/$run-50"
./watched_run.sh run-$run-general-launch.log mark-reading-general 900 --detach modal_general.py::run \
  --labels "$run-50=/mnt/gate/merged/$run-50"
grep -h spawned run-$run-checks-launch.log run-$run-general-launch.log
