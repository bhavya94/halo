# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-hf
- Model: Qwen/Qwen3-4B-Instruct-2507
- Category (optimization tracks): none, this is a post-training track
- Reference row (optimization tracks): none
- Best-use tracks: modal, openrouter
- Team lead: @bhavya94
- Branch of the public fork that holds the final code: work

## What changed and why

We post-trained Qwen/Qwen3-4B-Instruct-2507 with Halo to read past attempts marked right or wrong and name the route of
a new order under a hidden rule, in about 7 tokens and with no reasoning. The base model mostly copies routes it sees
and ignores the marks. The task, its exact perfect reader, the scorer and an own-memory episode environment are new
code in `halo/data/mark_reading/`, `halo/environments/tasks/mark_reading.py` and `halo/entrypoints/`, and the scripts
in `competition/results/` rebuild every table from stored outputs. The first stage is a LoRA SFT on 48,000 synthetic
items answered by the perfect reader, mixed with 7,805 of the base model's own replies to public chat and tool-use
prompts so that the model keeps what it does outside the task. The second is 50 steps of environment GRPO on episodes
whose memory is the model's own earlier answers and their marks.

## Result

On fresh seeds 11, 12 and 13 the mark-reading score, the mean over the lookup, threshold and exception tiers with true
marks, rises from 0.203 for the base model to 0.949 for the submission. The score is
`(accuracy - 0.25) / (perfect reader's accuracy - 0.25)`, so 0 is chance and 1 is the perfect reader. The two means
are 0.203496 and 0.948779 before rounding. Both models are served by vLLM 0.32.0 on one H100,
greedy, at most 32 tokens, with the direct-mode prompt; each seed draws 200 hidden rules a tier and 4 items a rule. The
repeats are the three seeds, and the training seed is 43. The table and the lines under it give every measured point,
from the tables in `competition/results/tables/`; under the table, each pair gives the base model first.

| check | model | true marks, mean score | follows a flipped mark, lookup / threshold / exception | no attempts, accuracy, lookup / threshold / exception |
|---|---|---|---|---|
| fresh seed 11 | base | 0.212 | 0.795 / 0.749 / 0.690 | 0.260 / 0.264 / 0.258 |
| fresh seed 11 | submission | 0.951 | 1.000 / 0.986 / 0.929 | 0.260 / 0.263 / 0.258 |
| fresh seed 12 | base | 0.202 | 0.831 / 0.735 / 0.683 | 0.206 / 0.255 / 0.251 |
| fresh seed 12 | submission | 0.951 | 1.000 / 0.991 / 0.925 | 0.206 / 0.240 / 0.251 |
| fresh seed 13 | base | 0.196 | 0.804 / 0.740 / 0.680 | 0.296 / 0.269 / 0.234 |
| fresh seed 13 | submission | 0.945 | 1.000 / 0.983 / 0.928 | 0.296 / 0.279 / 0.234 |
| gate, seed 1 | base | 0.203 | 0.819 / 0.752 / 0.684 | 0.258 / 0.250 / 0.254 |
| gate, seed 1 | submission | 0.930 | 1.000 / 0.986 / 0.915 | 0.258 / 0.285 / 0.254 |
| gate with 8 attempts, seed 1 | base | 0.145 | 0.848 / 0.647 / 0.745 | 0.229 / 0.251 / 0.228 |
| gate with 8 attempts, seed 1 | submission | 0.940 | 1.000 / 0.967 / 0.917 | 0.229 / 0.281 / 0.228 |
| held-out names, seed 4 | base | 0.241 | 0.825 / 0.740 / 0.684 | 0.264 / 0.241 / 0.244 |
| held-out names, seed 4 | submission | 0.942 | 1.000 / 0.986 / 0.914 | 0.265 / 0.225 / 0.244 |
| held-out job of support tickets, seed 5 | base | 0.257 | 0.824 / 0.737 / 0.666 | 0.251 / 0.263 / 0.259 |
| held-out job of support tickets, seed 5 | submission | 0.872 | 0.996 / 0.985 / 0.853 | 0.269 / 0.254 / 0.270 |

- Own-memory episodes, seed 7, chat form, accuracy on orders 19 to 24, lookup / threshold / exception: 0.364 / 0.270 /
  0.338 for the base, 0.958 / 0.896 / 0.746 for the submission.
- Benchmark items, seed 14, one item a rule, true marks, mean score: 0.204 to 0.952.
- IFEval, prompt-level strict and loose, instruction-level strict and loose: 0.828 to 0.823, 0.858 to 0.860, 0.881 to
  0.874, 0.902 to 0.899.
- BFCL non-live: simple_python 0.955 to 0.958, simple_java 0.630 to 0.640, simple_javascript 0.640 to 0.680, multiple
  0.940 to 0.925, parallel 0.925 to 0.925, parallel_multiple 0.900 to 0.910, irrelevance 0.887 to 0.892; every test
  pooled 0.894 to 0.897.
- MMLU, exam prompt 0.574 to 0.593; MMLU, letter only 0.693 to 0.696; GSM8K, last number 0.887 to 0.889.

## How to reproduce

Training (`run.command`), called twice in Halo's Hopper image as the next paragraph describes:

```bash
OUT=${HALO_DATA_ROOT:?}/mark-reading-reproduce bash competition/reproduce.sh
```

The vLLM launch line for scoring, on the host, for the submission and then for the base model:

```bash
docker run --gpus all --ipc=host -p 8000:8000 vllm/vllm-openai@sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34 rayasthaila/qwen3-4b-mark-reading --host 0.0.0.0 --port 8000 --generation-config vllm --max-model-len 4096
docker run --gpus all --ipc=host -p 8000:8000 vllm/vllm-openai@sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34 Qwen/Qwen3-4B-Instruct-2507 --host 0.0.0.0 --port 8000 --generation-config vllm --max-model-len 4096
```

Scoring the served model (`finetune.eval_command`), in Halo's image, once each for seeds 11, 12 and 13:

```bash
VLLM_SERVER_URL=http://localhost:8000 SEED=11 bash competition/eval.sh
```

A judge changes only `SEED` and the model name in the vLLM line: `eval.sh` asks the server for the model's name and
writes each model's replies to a file of its own under `OUT`.

The training command needs `HALO_DATA_ROOT` on the scratch volume that the vLLM server's container also mounts, at
the same path, as Halo's docs and compose file set it. The first call trains the SFT stage and merges it into the
final SFT model under `OUT`. The vLLM server then starts from that model on the second GPU, by the `docker compose`
line in the header of `competition/reproduce.sh`. The same command with `ROLLOUT_SERVER_URL=http://localhost:8000`
then skips the SFT stage and trains the environment stage for 50 steps at seed 43. The rehearsal in `rehearsal.md` took
145 minutes: the first call on one H100, then the server's start and the second call on two H200s. `run.hardware`
names H200, the GPU of the environment stage. Every eval and the SFT stage ran on H100, the same Hopper chip with
less memory, so the SFT stage is not timed on H200.

The files that started our runs on Modal and HF Jobs are in `competition/launch/`, each as it ran, with a header
that says what it started.

The image of the vLLM line runs `vllm serve`, so vLLM gets the arguments that the check in `serving-image.md` passed
it in the same image on one H100. Run that way, with each model pulled from the Hub, the means over seeds 11 to 13
are 0.202747 for the base and 0.949623 for the submission. No seed's mean moves by more than 0.003 from the Halo
image that served the results.

## What it builds on

- The idea of the task and some of its names come from Abdullahi Dattijo's article
  [I Told an AI Agent That Its Wrong Answers Were Right. One Model Believed Me.](https://towardsdatascience.com/i-told-an-ai-agent-that-its-wrong-answers-were-right-one-model-believed-me/),
  Towards Data Science, 2026-10-31, and its repository
  [abduldattijo/reward-labels-in-context-test](https://github.com/abduldattijo/reward-labels-in-context-test) at
  commit 2b137e01, which states no licence. We reuse the routes Plum, Fig and Lime and the order fields size and
  color; the code is ours.
- The replay rows in the SFT mix are prompts answered by the base model, drawn from
  [MadeAgents/xlam-irrelevance-7.5k](https://huggingface.co/datasets/MadeAgents/xlam-irrelevance-7.5k) under
  CC-BY-4.0, [NousResearch/hermes-function-calling-v1](https://huggingface.co/datasets/NousResearch/hermes-function-calling-v1)
  under Apache-2.0 and [HuggingFaceH4/ultrachat_200k](https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k)
  under MIT.
- The base model is [Qwen/Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507), under
  Apache-2.0.
- We ran these checks and trained on none of them: BFCL through bfcl-eval 2026.3.23, IFEval through
  lm-evaluation-harness 0.4.13, MMLU scored letter-only, and GSM8K.

## Limits

- The model takes every mark as true: shown flipped marks on the gate, it follows them in 1.000, 0.986 and 0.915 of
  answers on the three tiers, against 0.819, 0.752 and 0.684 for the base.
- On single prompts the environment stage adds nothing to the final SFT model: over seeds 11 to 13 the final SFT
  model's mean is 0.951080 and the submission's 0.948779. Its gain is in the episodes.
- On the held-out job, support tickets in wording no training row uses, it scores 0.872 against stage 1's 0.919.
- No eval item repeats a training item, but a hidden rule can: all 200 threshold rules of every eval seed are SFT
  rules, and 18 to 30 of 200 lookup rules. The final SFT model's lookup accuracy is 0.934 on the 256 items whose rule
  is an SFT rule and 0.940 on the other 2144.
- Every eval row of seeds 11 to 13 shares runs of 13 words with the SFT prompts, because every item fills its tier's
  one template with a few names, sizes, colors and weights. None copies an SFT prompt, and no SFT prompt holds more
  than 3 of an eval item's 16 attempt lines (`text-overlap.md`).
- On BFCL multiple it scores 0.925 against the base's 0.940 on 200 tests, a difference of -0.015 [-0.035, +0.000]
  (95% paired bootstrap), at the lower end of the final SFT model's interval, [-0.015, +0.015]. Pooled over all 1390
  non-live BFCL tests the difference is +0.003 [-0.003, +0.009].
- With reasoning on, DeepSeek-V4.1-Flash through OpenRouter scores 0.990 on the benchmark items of seed 14 at 2816
  tokens an answer, against the submission's 0.952 at 7.
- One rebuild by `competition/reproduce.sh` from the same seeds scored a gate mean of 0.915 against the submission's
  0.930, and 0.952 against 0.951 on fresh seed 11, so a rebuilt model can move a table mean by up to 0.015.
- The model was trained and measured on the direct prompt only, and the task is synthetic.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @bhavya94, 2026-12-04
