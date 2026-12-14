#!/bin/bash
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-06 15:28 UTC), with one path
# masked: <scratch> stands for the folder it ran from.
# It started the HF Jobs runs mr-env-full and mr-env-seed43, the submission's environment stage, the second with
# RECIPE=mark-reading-episode-50.yaml: a vLLM job serving the final SFT model and a trainer job in one network group.
# The job commands that the Hub records for both are the ones it builds. mr-env-pilot and mr-env-pilot-b ran an earlier
# version, whose vLLM job mounted no bucket.
# It cannot run from here as it stands: D names the folder it ran from, and the trainer reads the code export at
# code/<tag> and its recipe at rl-data/ on the HF bucket rayasthaila/halo-runs.
# env_run.sh <run> <model> <code tag> <vllm timeout> <trainer timeout> <halo overrides...>
# One environment GRPO run on HF Jobs in network group <run>: a vLLM server job serving <model>, then the trainer,
# which first lays the checkout uploaded to /outputs/code/<code tag> over the image's /workspace (the image's editable
# install points there), and the server cancelled when the trainer stops or this script exits.
D="<scratch>"
run=$1; model=$2; tag=$3; vtimeout=$4; ttimeout=$5; shift 5
rm -f $D/$run-vllm.log $D/$run-trainer.log
hf() { $D/withenv.sh uvx --quiet --from "huggingface_hub>=1.8.0" hf "$@"; }
stage() { hf jobs inspect "$1" 2>/dev/null | grep -oE "'stage': '[A-Z_]+'" | head -1; }
out=$(hf jobs run --detach --name "$run-vllm" --flavor h200 --timeout "$vtimeout" --network-group "$run" \
  --network-alias vllm -e VLLM_SERVER_DEV_MODE=1 --secrets HF_TOKEN -v hf://buckets/rayasthaila/halo-runs:/outputs \
  public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0 -- \
  vllm serve "$model" --port 8000 --dtype auto --weight-transfer-config '{"backend":"nccl"}' \
  --return-tokens-as-token-ids --logprobs-mode processed_logprobs --enable-prefix-caching 2>&1)
vllm=$(echo "$out" | grep -oE '[0-9a-f]{24}' | head -1)
[ -n "$vllm" ] || { echo "vLLM job did not start: $out"; exit 1; }
echo "$(date -u +%H:%M:%S) vllm job $vllm"
cancel() { hf jobs cancel "$vllm" >/dev/null 2>&1; echo "$(date -u +%H:%M:%S) cancelled vllm $vllm"; }
trap cancel EXIT
end=$(( $(date +%s) + 25*60 ))
until grep -q 'Application startup complete' $D/$run-vllm.log 2>/dev/null; do
  [ $(date +%s) -lt $end ] || { echo "vLLM not up in 25 min"; exit 1; }
  sleep 30
  hf jobs logs "$vllm" > $D/$run-vllm.log 2>/dev/null
  s=$(stage "$vllm")
  echo "$s" | grep -qE 'ERROR|COMPLETED|CANCELED|DELETED|TIMEOUT' && { echo "vLLM job ended: $s"; exit 1; }
done
echo "$(date -u +%H:%M:%S) vllm up"
out=$(hf jobs run --detach --name "$run-trainer" --flavor h200 --timeout "$ttimeout" --network-group "$run" \
  --secrets HF_TOKEN -e PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True -v hf://buckets/rayasthaila/halo-runs:/outputs \
  public.ecr.aws/whitecircle/halo:hopper-1.3.0 -- bash -lc "cp -a /outputs/code/$tag/. /workspace/ && cd /workspace \
  && torchrun --nproc_per_node=1 scripts/training/grpo/environmental.py /outputs/rl-data/${RECIPE:-mark-reading-episode.yaml} \
  --rollout_server_url=http://\${HF_NETWORK_GROUP_PREFIX}vllm:8000 --output_dir=/outputs/$run --report_to=none \
  --logging_steps=1 $*" 2>&1)
trainer=$(echo "$out" | grep -oE '[0-9a-f]{24}' | head -1)
[ -n "$trainer" ] || { echo "trainer job did not start: $out"; exit 1; }
echo "$(date -u +%H:%M:%S) trainer job $trainer"
while true; do
  sleep 60
  hf jobs logs "$trainer" > $D/$run-trainer.log 2>/dev/null
  s=$(stage "$trainer")
  steps=$(grep -c "'loss'" $D/$run-trainer.log)
  echo "$(date -u +%H:%M:%S) trainer $s logged_steps=$steps"
  echo "$s" | grep -qE 'ERROR|COMPLETED|CANCELED|DELETED|TIMEOUT' && break
done
hf jobs logs "$vllm" > $D/$run-vllm.log 2>/dev/null
