# Results pack

Every table behind the submission, each rebuilt from stored outputs by a script in this folder or read from a stored
log. The stored outputs are in the dataset repo `rayasthaila/mark-reading` under `results/raw/` at revision
`bd53f16d0fdcad8103dc30c3332f63dd65a49579`, laid out as the evals wrote them; point a script at that folder to
rebuild its tables. Every table that `mark_reading_tables.py`, `general_checks.py`, `knowledge_checks.py`,
`grpo_steps.py`, `rule_overlap.py`, `text_overlap.py`, `overlap_check.py` and `platform_spend.py` write was rebuilt
from that revision alone and matched the committed table; `text_overlap.py` and `overlap_check.py` also read the
training rows under `train/` of the same revision. Every number in `reproduce.md` and `replay-rows.md` is in the logs
under `results/raw/logs/`. All checks decode greedily on vLLM 0.32.0 serving the model, merged or with its LoRA adapter, on one
H100 on Modal.

## Tables

| file | what it holds | rebuilt by |
|---|---|---|
| [`tables/fresh-seeds.md`](tables/fresh-seeds.md) | Mark-reading score by tier on fresh seeds 11, 12 and 13 for the base, stage 1, the two tool-use candidates, the final SFT model, the first environment run's step 50 and the submission (the environment stage at seed 43, step 50), each model's mean over the three seeds, with every marks condition in the full tables | `mark_reading_tables.py` |
| [`tables/serving-image.md`](tables/serving-image.md) | Fresh seeds 11, 12 and 13 scored by `competition/eval.sh` with the model served from upstream vLLM's image that `eval.sh` names, for the base and for the submission pulled from its model repo, against the same seeds on the Halo image: the mean score over the tiers, the difference and the share of identical replies | `mark_reading_tables.py` |
| [`tables/dev.md`](tables/dev.md) | Dev score by tier at each scored checkpoint of every run: stage 1, the two candidates, the final SFT, both reproduce runs, DPO, GRPO runs 1, 2 and 3, the environment pilot, the first environment run and the submission | `mark_reading_tables.py` |
| [`tables/reported-checks.md`](tables/reported-checks.md) | The gate (seed 1), the gate with 8 attempts, held-out names (seed 4) and the held-out job of support tickets (seed 5) for the base, stage 1, the final SFT model, the first environment run's step 50 and the submission | `mark_reading_tables.py` |
| [`tables/episodes.md`](tables/episodes.md) | Own-memory episodes of 24 orders: accuracy and score by block of six orders, for the base, stage 1, the environment pilot, the final SFT model, the first environment run's steps 50, 100 and 150 and the submission, in list form on seed 6 and chat form on seeds 6 and 7 | `mark_reading_tables.py` |
| [`tables/general-checks.md`](tables/general-checks.md) | IFEval and BFCL non-live against the base, paired by prompt, for each reported model; BFCL irrelevance and simple JavaScript at stage 1's checkpoints and the candidates' | `general_checks.py` |
| [`tables/knowledge-checks.md`](tables/knowledge-checks.md) | MMLU with Halo's exam prompt and letter-only, and GSM8K graded on the last number, against the base, paired by question, for stage 1, the final SFT model, the first environment run's step 50 and the submission | `knowledge_checks.py` |
| [`tables/grpo-steps.md`](tables/grpo-steps.md) | GRPO runs 1, 2 and 3, the first environment run and the submission's run by window of 50 steps: mean reward, steps with no gradient, groups whose answers all earned one reward, entropy | `grpo_steps.py` |
| [`tables/training-seeds.md`](tables/training-seeds.md) | The final SFT recipe at training seeds 42, 101, 102 and 103: score by tier on the gate and fresh seeds 11 to 13, and the spread of the mean score across training seeds | `mark_reading_tables.py` |
| [`tables/curve.md`](tables/curve.md) | Accuracy on seed 11 with each mark flipped at 0, 0.1, 0.25, 0.5 and 1, beside the reader that knows the rate, for the base, stage 1, the final SFT model and the first environment run's step 50 | `mark_reading_tables.py` |
| [`tables/jobs.md`](tables/jobs.md) | SFT on one job, on all four jobs and on each three of them: mean score on each job at seed 15 and on the held-out tickets job, and the region task, a test job written from the article, with 8 and 16 past orders. Each row says whether its SFT rows held the replay rows; the five runs on several jobs train stage 1's recipe without them, so stage 1 is their like-for-like baseline | `mark_reading_tables.py` |
| [`tables/benchmark.md`](tables/benchmark.md) | Hosted open models on seed 14, one item a rule: 5 in direct mode and 2 with their reasoning on, beside the base, the final SFT model, the first environment run's step 50 and the submission. A row whose replies name no route in more than 5% of items is marked out of format, and a second table counts what those replies hold. A last column gives each row's mean score with a route boxed inside `\text{}` read as that route; the in-format mark and every other number use the strict grader | `mark_reading_tables.py` |
| [`tables/latency.md`](tables/latency.md) | Seconds per answer, answers per second and tokens per answer at concurrency 1 and 32 on one H100, for the base and Qwen3-4B-Thinking-2507 reasoning first and the trained models answering directly | `mark_reading_tables.py` |
| [`tables/rehearsal.md`](tables/rehearsal.md) | `competition/reproduce.sh` run once from a clean export of commit `b52252f6`, stage 1 on a Modal H100 and stage 2 on HF Jobs with the served-model-name fix of `ec8b6243`: its row files against the submission's, its training logs against the submission's runs, and the rebuilt model's gate, fresh seed 11 and seed-7 chat episodes beside the submission's | `mark_reading_tables.py` |
| [`tables/rule-overlap.md`](tables/rule-overlap.md) | Hidden rules of each eval seed that are also training rules, by tier, and the final SFT model's accuracy on fresh seeds split by whether the item's rule is an SFT rule | `rule_overlap.py` |
| [`tables/text-overlap.md`](tables/text-overlap.md) | The eval rows of fresh seeds 11, 12 and 13 against the 48,000 SFT rows: copies of an SFT prompt, rows sharing a run of 13 words with the SFT prompts and the share of their runs found there, over the whole prompt and over the item's own lines (its attempts and new order), and the most attempt lines that one SFT prompt shares with an eval item | `text_overlap.py` |
| [`tables/overlap.md`](tables/overlap.md) | Replay prompts that repeat a BFCL or IFEval prompt or share a run of 13 words with one, for the final rows and the first ones | `overlap_check.py` |
| [`tables/replay-rows.md`](tables/replay-rows.md) | Replay rows by source: kept, cut, too long, calling a tool, tokens | the summary `prepare_mark_reading_replay.py` prints, in `logs/replay-rows-final.log` and, for the first rows, `logs/replay-rows-first.log` |
| [`tables/platforms.md`](tables/platforms.md) | Spend by platform: Modal by app and resource and HF Jobs by run, from each one's billing export, and OpenRouter as read on its usage dashboard on Dec 7 | `platform_spend.py` |
| [`tables/reproduce.md`](tables/reproduce.md) | Both `reproduce.sh` runs against the runs they reproduce: row hashes, steps, run time | the training logs under `logs/`: `sft-*-trained.log` and `sft-*-reproduced.log`, with the row hashes in `sft-stage1-reproduced.log` and `sft-final-reproduced-launch.log` |

`b52252f6` and `ec8b6243`, the commits behind `tables/rehearsal.md`, are commits of the private repository
this work was done in, so bhavya94/halo does not have them.

## How the numbers are made

**Mark-reading score.** `score = (accuracy - 0.25) / (perfect reader - 0.25)`, by tier; the perfect reader picks the
most probable route given the attempts shown, so a score near 1 means the model reads the marks as well as the marks
allow. Intervals are 95% bootstraps that resample hidden rules with seed 0, as `eval_mark_reading.py report` does.
A fresh seed draws 200 rules a tier with 4 items each; dev draws 50 rules a tier, so its intervals are two to three
times as wide.

**Rules shared with training.** No eval item repeats a training item: every training draw comes from seed 2, every
eval command refuses seed 2, and a CPU test finds no repeat on seeds 0 to 20. A hidden rule can repeat, though. The
threshold tier allows 228 rules, so all 200 threshold rules of every eval seed are also SFT rules; 18 to 30 of 200
lookup rules are, and at most 2 of 200 exception rules. The final SFT model scores no better on the shared rules: on
seeds 11 to 13 its accuracy is 0.934 on the 256 lookup items whose rule is an SFT rule and 0.940 on the other 2,144.

**IFEval and BFCL.** Each trained model answers the same prompts as the base, and each row gives the difference with
a 95% paired bootstrap of 2,000 resamples over prompts, seeded by the model and the row. Instruction-level IFEval
rows resample instructions one by one, ignoring that one prompt holds several, so their intervals are too narrow.
A model with all seven non-live BFCL categories also gets a row that pools its 1,390 tests, each counted once.

**GRPO steps.** A step has no gradient when the answers in each of its groups all earned the same reward, so every
advantage is zero; the trainer logs `grad_norm` 0 for it. Rewards sampled at different temperatures are not on the
same footing; the dev score, decoded greedily, is.

## Commands that wrote the stored outputs

Each eval ran in Halo's Hopper image with the model served by
`vllm serve <model> --generation-config vllm --max-model-len 4096 --gpu-memory-utilization 0.9`, adding
`--enable-lora --max-lora-rank 64 --lora-modules <name>=<adapter>` for an adapter (16,384 tokens for IFEval and BFCL).

| stored output | command |
|---|---|
| `score/replies-<model>-seed<N>-default-200x4x16.jsonl` | `python scripts/inference/generation/eval_mark_reading.py score --base_url <server> --model <model> --seed <N> --output_dir score` |
| `replies/dev/<run>/<checkpoint>.jsonl` | `python scripts/inference/generation/eval_mark_reading.py run --base_url <server> --model <model> --rows rows/dev-seed3-direct.jsonl --output_path <file> --marks true --temperature 0 --max_tokens 32` |
| `episodes/<model>/seed<S>-<form>.jsonl` | `python scripts/inference/generation/eval_mark_reading.py episode --base_url <server> --model <model> --seed <S> --rules_per_tier 200 --orders 24 --output_path <file>`, with `--chat` for the chat form |
| `general/ifeval/<label>/` | `lm_eval --model local-chat-completions --model_args model=<label>,base_url=<server>/chat/completions,num_concurrent=64,max_retries=3,tokenized_requests=False,tokenizer_backend=None --tasks ifeval --apply_chat_template --gen_kwargs temperature=0,max_gen_toks=1280 --output_path <dir> --log_samples`, lm-evaluation-harness 0.4.13 |
| `general/<model>-mmlu.json`, `general/<model>-mmlu-letter.json` | `python scripts/environments/inference/eval_env.py --env_type exam_qa --dataset cais/mmlu --config all --split test --prompt_field question --answer_field answer --context_fields choices --group_by subject --base_url <server> --model <model> --num_examples 0 --temperature 0 --max_tokens 2048 --output_path <file>`; the letter-only run adds `--env_kwargs '{"system_prompt": "You are taking an exam. Reply with only the letter of the correct choice, nothing else."}'` |
| `general/<model>-gsm8k.jsonl` | `python competition/results/gsm8k_last_number.py --base_url <server> --model <model> --output <file>`: the question as the only user message, greedy, at most 4,096 tokens, graded on the reply's last number. That wrote the submission's; the other four came from `competition/launch/gsm8k_final_number.py`, the same script before GSM8K's revision was pinned, and hold the same 1,319 gold answers id by id |
| `general/bfcl/<label>/` | `bfcl generate --model Qwen/Qwen3-4B-Instruct-2507-FC --test-category non_live --skip-server-setup --local-model-path <model> --num-threads 64`, then `bfcl evaluate --model Qwen/Qwen3-4B-Instruct-2507-FC --test-category non_live`, bfcl-eval 2026.3.23 |
| `checkpoints/<run>/checkpoint-500/trainer_state.json` | `halo launch grpo/online examples/grpo/online/qwen3/online-grpo-qwen3-4b-mark-reading-lora.yaml --nproc 1` against a vLLM server job on HF Jobs (one H200 each); run 2 adds `--temperature=1.5`, run 3 `--num_generations=16`. The jobs read a copy of the recipe from the bucket that differs in the dataset path and leaves out `num_generations`, `temperature`, `beta`, `num_iterations` and `scale_rewards`, whose TRL 1.14.2 defaults (8, 1.0, 0.0, 1, `group`) are the recipe's values |
| `checkpoints/mr-env-full/checkpoint-150/trainer_state.json` | `torchrun --nproc_per_node=1 scripts/training/grpo/environmental.py examples/grpo/environmental/qwen3/mark-reading-episode-qwen3-4b-lora.yaml --model_name_or_path=<final SFT model> --logging_steps=1` against a vLLM server job serving the final SFT model, on HF Jobs (one H200 each), from a copy of the recipe with `max_steps: 150` and no `early_stop_logratio_gap`, which otherwise differs only in the dataset path |
| `checkpoints/mr-env-seed43/checkpoint-50/trainer_state.json` | The submission's run: the same command with `--seed=43`, from a copy of the recipe that differs only in the dataset path |
| `upstream/replies-<model>-seed<N>-default-200x4x16.jsonl` | `VLLM_SERVER_URL=<server> SEED=<N> bash competition/eval.sh` in Halo's Hopper image, against `vllm serve <model> --host 0.0.0.0 --port 8000 --generation-config vllm --max-model-len 4096` in `vllm/vllm-openai@sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34` on one H100, where `<model>` is `rayasthaila/qwen3-4b-mark-reading` or `Qwen/Qwen3-4B-Instruct-2507` pulled from the Hub |
| `billing/modal.json`, `billing/hf-jobs.json` | `modal billing report --start 2026-12-01 --end <day after> --resolution h --show-resources --json`, hourly so that the current day's full hours count, and the Hub's `GET /api/settings/billing/usage/jobs` with the account's token, each job named by its `name` label from `GET /api/jobs/<namespace>`; each trimmed by `competition/launch/export_billing.py` to the fields `platform_spend.py` reads |
| `billing/dashboard-readings-2026-12-07.json` | The totals of OpenRouter, typed in from its usage dashboard on 2026-12-07: readings, not exports |
| `logs/sft-stage1-*.log`, `logs/sft-final-*.log` | The logs of the runs of the two SFT recipes (`trained`) and of the runs that `competition/reproduce.sh` made of them (`reproduced`), each on one H100 on Modal; `sft-final-reproduced-launch.log` holds the row hashes the reproduce check printed. Modal's run URLs read `<workspace>` where the workspace name stood |
| `logs/replay-rows-first.log`, `logs/replay-rows-final.log`, `logs/replay-seed2-first.jsonl` | The first pass of `prepare_mark_reading_replay.py`, which wrote the 7,815 rows of `replay-seed2-first.jsonl`, and the rewrite with `--exclude_ids` from its stored replies, which wrote `train/replay-seed2.jsonl` |

## Rebuilding the tables

```bash
# in the Halo image, from the repository root, with results/raw/ downloaded to $RAW and train/ to $TRAIN
python competition/results/mark_reading_tables.py "$RAW" competition/results/tables
python competition/results/general_checks.py "$RAW/general" sft-stage1 sft-replay-final-671 dpo-step250 \
    rl1-full-500 rl2-t15-500 sft-step50 sft-step100 sft-step150 sft-step300 sft-step450 sft-lr2e-5-step300 \
    sft-lr2e-5-step450 sft-lr2e-5-step556 sft-replay-step300 sft-replay-step450 sft-replay-671-full env-pilot-40 \
    env-full-50 env-full-150 rl3-g16-500 mr-env-seed43-50 > competition/results/tables/general-checks.md
python competition/results/grpo_steps.py \
    "GRPO run 1, temperature 1.0=$RAW/checkpoints/mr-rl1-full/checkpoint-500/trainer_state.json" \
    "GRPO run 2, temperature 1.5=$RAW/checkpoints/mr-rl2-t15/checkpoint-500/trainer_state.json" \
    "GRPO run 3, 16 answers a question=$RAW/checkpoints/mr-rl3-g16/checkpoint-500/trainer_state.json" \
    "first environment run, 150-step schedule=$RAW/checkpoints/mr-env-full/checkpoint-150/trainer_state.json" \
    "the submission's run, seed 43=$RAW/checkpoints/mr-env-seed43/checkpoint-50/trainer_state.json" \
    > competition/results/tables/grpo-steps.md
python competition/results/knowledge_checks.py "$RAW/general" --base qwen3-4b-instruct-2507 \
    "stage 1=mark-reading-sft-seed2-checkpoint-556" "final SFT, replay rows, step 671=sft-replay-final-671" \
    "first environment run, step 50=mr-env-full-50" "the submission, seed 43, step 50=mr-env-seed43-50" \
    > competition/results/tables/knowledge-checks.md
python competition/results/rule_overlap.py "$RAW" --model=--mnt--gate--merged--sft-replay-final-671 --label "final SFT" \
    > competition/results/tables/rule-overlap.md
python competition/results/text_overlap.py "$RAW" --sft_rows "$TRAIN/sft-seed2.jsonl" \
    > competition/results/tables/text-overlap.md
python competition/results/platform_spend.py --modal "$RAW/billing/modal.json" --hf_jobs "$RAW/billing/hf-jobs.json" \
    --readings "$RAW/billing/dashboard-readings-2026-12-07.json" > competition/results/tables/platforms.md
# overlap.md holds the next two outputs under "## Final replay rows, the ones trained on" and "## First replay rows,
# before the ten xLAM prompts were left out"; <bfcl_data> is the bfcl_eval/data folder of the bfcl-eval 2026.3.23 wheel
python competition/results/overlap_check.py --rows "$TRAIN/replay-seed2.jsonl" --bfcl_data <bfcl_data>
python competition/results/overlap_check.py --rows "$RAW/logs/replay-seed2-first.jsonl" --bfcl_data <bfcl_data>
```
