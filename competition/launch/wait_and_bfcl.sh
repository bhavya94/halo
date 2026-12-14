#!/bin/bash
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-06 02:07 UTC), with one path
# masked: <scratch> stands for the folder it ran from.
# It started the BFCL irrelevance and simple JavaScript checks of general-checks.md at steps 300 and 450 of the two
# tool-use candidates, sft-seed2-lr2e-5 and sft-seed2-replay, once both runs held that step's checkpoint.
# It cannot run from here as it stands: D names the folder it ran from.
# wait_and_bfcl.sh <step>: once both runs hold checkpoint-<step>, run BFCL irrelevance and simple_javascript on each,
# one detached Modal run per checkpoint (a detached run keeps only its last spawned function alive).
D="<scratch>"; step=$1
has() { $D/withenv.sh ~/.local/bin/modal volume ls mark-reading-gate checkpoints/$1/checkpoint-$step 2>/dev/null | grep -q trainer_state.json; }
end=$(( $(date +%s) + 3*3600 ))
until has sft-seed2-lr2e-5 && has sft-seed2-replay; do
  [ $(date +%s) -lt $end ] || { echo "checkpoint-$step not in both runs after 3 h"; exit 1; }
  sleep 120
done
cd $D
for pair in "sft-lr2e-5-step$step=/mnt/gate/checkpoints/sft-seed2-lr2e-5/checkpoint-$step" \
            "sft-replay-step$step=/mnt/gate/checkpoints/sft-seed2-replay/checkpoint-$step"; do
  label=${pair%%=*}
  caffeinate -i ./watched_run.sh run-bfcl-$label.log mark-reading-general 600 --detach modal_general.py::run \
    --labels "$pair" --checks bfcl --categories irrelevance,simple_javascript
  grep -E "spawned" run-bfcl-$label.log
done
