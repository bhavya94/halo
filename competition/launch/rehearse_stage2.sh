#!/bin/bash
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-06 22:27 UTC), with one path
# masked: <scratch> stands for the folder it ran from.
# It started both attempts of the rehearsal's second call on HF Jobs, run rehearsal-b52252f6: the first from the code
# export of b52252f6, the second with CODE=ec8b6243. The job commands that the Hub records for both are the ones it
# builds. b52252f6 and ec8b6243 are commits of the private repository this work was done in, so bhavya94/halo does
# not have them.
# It cannot run from here as it stands: D names the folder it ran from, and both jobs read rehearsal-<tag>/ and the
# code export from the HF bucket rayasthaila/halo-runs.
# rehearse_stage2.sh <tag>: competition/reproduce.sh stage 2 on HF Jobs. A vLLM job serves stage 1's merged model
# from the bucket's rehearsal-<tag>/; the trainer job lays the clean code at code/<tag> over /workspace and runs
# reproduce.sh with OUT on the bucket, so stage 1 is skipped. The server is cancelled when the trainer stops or this
# script exits. Timeouts bound the cost: vLLM 104 min and trainer 102 min on H200 at $5/hr is at most $17.17. CODE names
# another code export under code/ to run instead of <tag>'s.
D="<scratch>"
tag=$1; run=rehearsal-$tag; code=${CODE:-$tag}
out=/outputs/rehearsal-$tag
[ -n "$2" ] || rm -f $D/$run-vllm.log $D/$run-trainer.log
hf() { $D/withenv.sh uvx --quiet --from "huggingface_hub>=1.8.0" hf "$@"; }
stage() { hf jobs inspect "$1" 2>/dev/null | grep -oE "'stage': '[A-Z_]+'" | head -1; }
# An optional second argument reuses a vLLM job this script started before.
if [ -n "$2" ]; then vllm=$2; else
o=$(hf jobs run --detach --name "$run-vllm" --flavor h200 --timeout 104m --network-group "$run" \
  --network-alias vllm -e VLLM_SERVER_DEV_MODE=1 --secrets HF_TOKEN -v hf://buckets/rayasthaila/halo-runs:/outputs \
  public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0 -- \
  vllm serve "$out/checkpoints/sft-qwen3-4b-mark-reading-replay-lora/merged" --port 8000 --dtype auto \
  --weight-transfer-config '{"backend":"nccl"}' --return-tokens-as-token-ids --logprobs-mode processed_logprobs \
  --enable-prefix-caching 2>&1)
vllm=$(echo "$o" | grep -oE '[0-9a-f]{24}' | head -1)
fi
[ -n "$vllm" ] || { echo "vLLM job did not start: $o"; exit 1; }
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
o=$(hf jobs run --detach --name "$run-trainer" --flavor h200 --timeout 102m --network-group "$run" \
  --secrets HF_TOKEN -e PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True -e OUT=$out \
  -v hf://buckets/rayasthaila/halo-runs:/outputs public.ecr.aws/whitecircle/halo:hopper-1.3.0 -- \
  bash -lc "cp -a /outputs/code/$code/. /workspace/ && \
  ROLLOUT_SERVER_URL=http://\${HF_NETWORK_GROUP_PREFIX}vllm:8000 bash /workspace/competition/reproduce.sh" 2>&1)
trainer=$(echo "$o" | grep -oE '[0-9a-f]{24}' | head -1)
[ -n "$trainer" ] || { echo "trainer job did not start: $o"; exit 1; }
echo "$(date -u +%H:%M:%S) trainer job $trainer"
while true; do
  sleep 60
  hf jobs logs "$trainer" > $D/$run-trainer.log 2>/dev/null
  s=$(stage "$trainer")
  steps=$(grep -oE "[0-9]+/50 \[" $D/$run-trainer.log | tail -1)
  echo "$(date -u +%H:%M:%S) trainer $s step ${steps:-0}"
  echo "$s" | grep -qE 'ERROR|COMPLETED|CANCELED|DELETED|TIMEOUT' && break
done
hf jobs logs "$vllm" > $D/$run-vllm.log 2>/dev/null
