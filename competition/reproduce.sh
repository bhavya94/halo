#!/usr/bin/env bash
# Reproduces the mark-reading model in Halo's Hopper image, in two stages. Stage 1, on one H100: writes the eval rows
# that training must not overlap and the 48,000 training rows, fetches the 7,805 replay rows, trains the replay LoRA
# recipe and merges the last checkpoint's adapter into the base, giving the final SFT model. Stage 2 writes the 3,000
# episode rows and trains the environment recipe for 50 steps at seed 43 from the final SFT model against a vLLM
# server on a second GPU, then merges step 50. Run it as `bash competition/reproduce.sh` from anywhere. Everything it writes goes
# under $OUT (default /tmp/mark-reading-reproduce), outside the checkout.
#
# The replay rows are the base model's own greedy replies, so writing them needs the base model served. By default the
# script downloads them from the dataset repo at a pinned revision and checks their sha256. With REPLAY_BASE_URL set to
# an OpenAI-compatible server serving Qwen/Qwen3-4B-Instruct-2507 (such as vLLM's), it writes them instead; replies on
# another GPU or batch can differ, so that file is not checked against the hash.
#
# Stage 2 runs when ROLLOUT_SERVER_URL is set. The server runs Halo's vLLM image and boots from the final SFT model at
# the path stage 1 wrote, so put $OUT on the volume HALO_SCRATCH names, which the compose file mounts at the same path.
# After stage 1, start it on the second GPU from the root of the checkout, on the host:
#   VLLM_IMAGE=public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0 VLLM_CUDA_DEVICES=1 VLLM_TOOL_CALLING_FLAGS= \
#   VLLM_MODEL=$OUT/checkpoints/sft-qwen3-4b-mark-reading-replay-lora/merged \
#   docker compose -f docker-compose.vllm.yml up -d vllm-server
# then run this script again on the first GPU, in a container on the host network (--network=host --ipc=host), with
# ROLLOUT_SERVER_URL=http://localhost:8000. Stage 1 is skipped when its merged model exists.
set -euo pipefail

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
out=${OUT:-/tmp/mark-reading-reproduce}
export PYTHONPATH="$repo${PYTHONPATH:+:$PYTHONPATH}"
# Both recipes read their rows from ./mark-reading/ and write ./checkpoints/, and the environment recipe starts from
# ./checkpoints/sft-qwen3-4b-mark-reading-replay-lora/merged, all relative to this directory.
mkdir -p "$out"
cd "$out"

rows=mark-reading
checkpoints=checkpoints/sft-qwen3-4b-mark-reading-replay-lora
episode_checkpoints=checkpoints/mark-reading-episode-qwen3-4b-lora
replay_sha256=58f7f446e7fcc132e9ae7fcbb97247d8eb5af4531d4aa2d3b24301b5d1bb623f

prepare() { python "$repo/scripts/before_training/prepare_mark_reading.py" --mode direct "$@"; }

if [ ! -f "$checkpoints/merged/config.json" ]; then
    prepare --output_path "$rows/pilot-seed0-direct.jsonl" --seed 0 --rules_per_tier 20
    prepare --output_path "$rows/gate-seed1-direct.jsonl" --seed 1
    prepare --output_path "$rows/gate-seed1-direct-8attempts.jsonl" --seed 1 --attempts_per_item 8
    prepare --output_path "$rows/dev-seed3-direct.jsonl" --seed 3 --rules_per_tier 50
    prepare --output_path "$rows/heldout-seed4-direct.jsonl" --seed 4 --names heldout
    prepare --output_path "$rows/sft-seed2.jsonl" --training sft --seed 2 --rules_per_tier 16000 --items_per_rule 1 \
        --exclude "$rows/pilot-seed0-direct.jsonl" "$rows/gate-seed1-direct.jsonl" \
        "$rows/gate-seed1-direct-8attempts.jsonl" "$rows/dev-seed3-direct.jsonl" "$rows/heldout-seed4-direct.jsonl"

    if [ -n "${REPLAY_BASE_URL:-}" ]; then
        # The ten xLAM prompts left out share a run of 13 words with BFCL parallel items.
        python "$repo/scripts/before_training/prepare_mark_reading_replay.py" --model Qwen/Qwen3-4B-Instruct-2507 \
            --base_url "$REPLAY_BASE_URL" --output_path "$rows/replay-seed2.jsonl" --exclude_ids \
            xlam_irrelevance/887 xlam_irrelevance/1551 xlam_irrelevance/1682 xlam_irrelevance/1745 xlam_irrelevance/1884 \
            xlam_irrelevance/1916 xlam_irrelevance/2858 xlam_irrelevance/3446 xlam_irrelevance/4884 xlam_irrelevance/5131
    else
        hf download rayasthaila/mark-reading train/replay-seed2.jsonl --repo-type dataset \
            --revision 7a48dd7d8f4dcdb0a0f1ebfa77cca062df78cf29 --local-dir "$rows/download"
        mv "$rows/download/train/replay-seed2.jsonl" "$rows/replay-seed2.jsonl"
        echo "$replay_sha256  $rows/replay-seed2.jsonl" | sha256sum --check
    fi

    python "$repo/scripts/training/sft.py" "$repo/examples/sft/qwen3/qwen3-4b-mark-reading-replay-lora.yaml" \
        --report_to=none
    last=$(ls -d "$checkpoints"/checkpoint-* | sort -V | tail -1)
    python "$repo/scripts/after_training/merge_peft_adapters.py" --adapter_dir "$last" --output_dir "$checkpoints/merged"
fi

eval_rows=("$rows/pilot-seed0-direct.jsonl" "$rows/gate-seed1-direct.jsonl" "$rows/gate-seed1-direct-8attempts.jsonl"
    "$rows/dev-seed3-direct.jsonl" "$rows/heldout-seed4-direct.jsonl")
prepare --output_path "$rows/episode-eval-seed6-items.jsonl" --seed 6 --rules_per_tier 200 --items_per_rule 1 \
    --attempts_per_item 24
prepare --output_path "$rows/episode-eval-seed7-items.jsonl" --seed 7 --rules_per_tier 200 --items_per_rule 1 \
    --attempts_per_item 24
prepare --output_path "$rows/episode-seed2.jsonl" --training episode --seed 2 --first_rule 30000 --rules_per_tier 1000 \
    --items_per_rule 1 --attempts_per_item 12 --exclude "${eval_rows[@]}" "$rows/episode-eval-seed6-items.jsonl" \
    "$rows/episode-eval-seed7-items.jsonl"

if [ -z "${ROLLOUT_SERVER_URL:-}" ]; then
    echo "Stage 1 done: the final SFT model is $out/$checkpoints/merged. Stage 2 needs ROLLOUT_SERVER_URL, a vLLM" \
        "server booted from that model; the header of competition/reproduce.sh shows how to start one."
    exit 0
fi
# vLLM serves the model under the absolute path it booted from, so every rollout request names that path.
torchrun --nproc_per_node=1 "$repo/scripts/training/grpo/environmental.py" \
    "$repo/examples/grpo/environmental/qwen3/mark-reading-episode-qwen3-4b-lora.yaml" \
    --rollout_server_url="$ROLLOUT_SERVER_URL" --model_name="$PWD/$checkpoints/merged" --report_to=none --seed=43
python "$repo/scripts/after_training/merge_peft_adapters.py" --adapter_dir "$episode_checkpoints/checkpoint-50" \
    --output_dir "$episode_checkpoints/merged"
