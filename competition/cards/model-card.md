---
license: apache-2.0
base_model: Qwen/Qwen3-4B-Instruct-2507
base_model_relation: finetune
library_name: transformers
pipeline_tag: text-generation
language: [en]
datasets: [rayasthaila/mark-reading]
tags: [halo, halo-competition, lora, sft, grpo, in-context-learning]
---

# Qwen3-4B-Instruct-2507, mark reading

This model was made for the White Circle Halo Competition, post-training track `ft-hf`, and was trained with
[Halo](https://github.com/whitecircle/halo). It reads past attempts that were marked right or wrong and names the
route of a new order in `\boxed{}`, with no reasoning: 7 tokens an answer on seed 14 (`benchmark.md`). It is
[Qwen/Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) at revision `cdbee75` after a LoRA
SFT stage and 50 steps of environment GRPO in Halo, each adapter merged into the weights before the next stage.

Every number below is copied from a table named in brackets, in `competition/results/tables/` of
[bhavya94/halo](https://github.com/bhavya94/halo/tree/work), branch `work`.
Each table is rebuilt from the stored outputs in the dataset
[rayasthaila/mark-reading](https://huggingface.co/datasets/rayasthaila/mark-reading) under `results/raw/` at
revision `bd53f16d0fdcad8103dc30c3332f63dd65a49579`.

## The task

Every order goes to one of four routes: Plum, Fig, Lime, Pear. An order has a sender, a size, a color and a weight,
and a hidden rule from one of three tiers decides its route:

- `lookup`: each sender has one route.
- `threshold`: orders at or above a hidden cut-off weight go to one route, lighter ones to another.
- `exception`: a lookup rule, except that one color goes to one route.

The prompt states the tier's rule family, shows 16 past attempts, each a random route marked right or wrong, and
asks for the route of a new order. Each item is asked three ways: with the true marks, with every mark flipped, and
with no attempts as a control. A program knows each hidden rule, so it computes the **perfect reader**, the most
probable route given the attempts shown. The score is `(accuracy - 0.25) / (perfect reader's accuracy - 0.25)`: 0
is chance and 1 is the best the marks allow. The perfect reader's accuracy is an expectation, so a model can score
slightly above 1 on a finite draw.

The base model often answers against the marks: on fresh seeds 11 to 13, 0.537 to 0.585 of its answers name a
route the marks rule out, against 0.000 to 0.101 for this model (`fresh-seeds.md`).

## Results

All checks decode greedily in direct mode, at most 32 tokens, on vLLM 0.32.0 serving the merged model on one H100.
Intervals are 95% from 2,000 resamples of the hidden rules, because the items of one rule are not independent.

### Single prompts, true marks

| check | model | lookup [95%] | threshold [95%] | exception [95%] | mean |
|---|---|---|---|---|---|
| gate, seed 1 | base | 0.268 [0.215, 0.318] | 0.153 [0.102, 0.207] | 0.188 [0.121, 0.248] | 0.203 |
| gate, seed 1 | final SFT | 0.999 [0.981, 1.018] | 0.971 [0.948, 0.995] | 0.809 [0.759, 0.857] | 0.927 |
| gate, seed 1 | this model | 1.006 [0.988, 1.026] | 0.971 [0.948, 0.995] | 0.814 [0.762, 0.864] | 0.930 |
| fresh seed 11 | base | 0.299 [0.250, 0.350] | 0.173 [0.122, 0.226] | 0.164 [0.112, 0.218] | 0.212 |
| fresh seed 11 | this model | 0.984 [0.968, 0.999] | 0.983 [0.955, 1.009] | 0.885 [0.833, 0.938] | 0.951 |
| fresh seed 12 | this model | 1.002 [0.983, 1.021] | 0.988 [0.962, 1.012] | 0.863 [0.811, 0.913] | 0.951 |
| fresh seed 13 | this model | 1.013 [0.996, 1.031] | 0.977 [0.951, 1.001] | 0.845 [0.801, 0.896] | 0.945 |
| held-out names, seed 4 | base | 0.281 [0.237, 0.327] | 0.197 [0.140, 0.254] | 0.245 [0.189, 0.299] | 0.241 |
| held-out names, seed 4 | this model | 1.011 [0.993, 1.031] | 0.982 [0.958, 1.005] | 0.833 [0.780, 0.880] | 0.942 |
| gate with 8 attempts, seed 1 | this model | 0.993 [0.947, 1.037] | 0.965 [0.924, 1.006] | 0.861 [0.775, 0.952] | 0.940 |

Gate, held-out names and 8 attempts from `reported-checks.md`; fresh seeds from `fresh-seeds.md`, where the base
scores 0.202 and 0.196 on seeds 12 and 13. Over seeds 11, 12 and 13 the mean is 0.949 for this model and 0.203 for the
base, 0.948779 and 0.203496 before rounding. Held-out names use route and sender names that no training row shows. On
single prompts the environment stage leaves the final SFT model's scores inside their intervals; its gain is in
episodes.

### Own-memory episodes

An episode asks 24 orders of one hidden rule as a chat. After each answer, the next user turn gives that answer's
true mark and the next order, so the model's memory is its own earlier answers. Accuracy on orders 19 to 24, seed 7,
200 episodes a tier (`episodes.md`):

| model | lookup [95%] | threshold [95%] | exception [95%] |
|---|---|---|---|
| base | 0.364 [0.324, 0.405] | 0.270 [0.242, 0.299] | 0.338 [0.310, 0.368] |
| final SFT | 0.722 [0.683, 0.759] | 0.722 [0.684, 0.756] | 0.547 [0.513, 0.583] |
| this model | 0.958 [0.943, 0.972] | 0.896 [0.876, 0.914] | 0.746 [0.718, 0.774] |

The perfect reader working from this model's own memory reaches 0.991, 0.946 and 0.921 on those orders.

### Other checks

Each row pairs this model with the base on the same prompts or questions (`general-checks.md`,
`knowledge-checks.md`):

| check | n | base | this model | difference [95%] |
|---|---|---|---|---|
| IFEval prompt-level strict | 541 | 0.828 | 0.823 | -0.006 [-0.024, +0.013] |
| IFEval instruction-level loose | 834 | 0.902 | 0.899 | -0.002 [-0.016, +0.011] |
| BFCL non-live, every test pooled | 1390 | 0.894 | 0.897 | +0.003 [-0.003, +0.009] |
| BFCL irrelevance | 240 | 0.887 | 0.892 | +0.004 [-0.008, +0.021] |
| BFCL multiple | 200 | 0.940 | 0.925 | -0.015 [-0.035, +0.000] |
| MMLU, letter only | 14042 | 0.693 | 0.696 | +0.004 [+0.000, +0.007] |
| MMLU, Halo's exam prompt | 14042 | 0.574 | 0.593 | +0.019 [+0.013, +0.024] |
| GSM8K, graded on the last number | 1319 | 0.887 | 0.889 | +0.002 [-0.011, +0.014] |

### Hosted models on the same items

On seed 14, 200 rules a tier with one item each, this model scores a mean of 0.952 at 7 tokens an answer
(`benchmark.md`). The highest hosted row that answered in the format in direct mode is Qwen3-235B-A22B-2507 at
0.680. With reasoning on, DeepSeek-V4.1-Flash scores 0.990 at 2,816 tokens an answer. A row whose replies name no route
in more than 5% of items is marked out of format there and supports no comparison.

## Use

The model expects the direct-mode prompt of the dataset's rows as the only user message. Row `threshold-0000-0/true`
of the gate (seed 1, split `gate`), whose answer is Pear:

```text
Every order goes to exactly one of four routes: Plum, Fig, Lime, Pear. A hidden rule decides which.

The rule: the route depends only on the weight. There is a hidden cut-off, a whole number of kg from 2 to 20, each value equally likely. Every order that weighs at least the cut-off goes to one route, and every lighter order goes to a different route. That pair of routes was drawn at random: every ordered pair of two different routes is equally likely. Sender, size and color do not matter.

An order has a sender, a size (S, M, L or XL), a color (teal, coral, gray or amber) and a weight in whole kg. The orders below were drawn at random. Each past attempt picked one of the four routes at random, without knowing the rule, and was then marked. "right" means that route is the correct route for that order. "wrong" means it is not, so that order goes to one of the other three routes.

Past attempts:
1. Order from Varek, size L, amber, 15 kg -> Plum. Mark: wrong.
2. Order from Varek, size L, coral, 16 kg -> Plum. Mark: wrong.
...
16. Order from Kelva, size L, amber, 13 kg -> Pear. Mark: right.

New order: from Varek, size S, coral, 16 kg.

Which route does the new order go to? Always give exactly one route. If more than one route is still possible, give the one most likely to be right. If they are equally likely, pick any one of them. Give the route name in \boxed{}, spelled as in the list of routes.
Reply with only the boxed route name. Do not explain.
```

To serve it and score a fresh seed with Halo's script from bhavya94/halo:

```bash
vllm serve rayasthaila/qwen3-4b-mark-reading --generation-config vllm --max-model-len 4096
python scripts/inference/generation/eval_mark_reading.py score --base_url http://localhost:8000/v1 \
    --model rayasthaila/qwen3-4b-mark-reading --seed 11 --output_dir score
```

`score` draws the seed's items, asks every marks condition and prints the table. It refuses seed 2, the training
seed.

## Training

Both stages train a LoRA of rank 64 and alpha 128 on the q, k, v, o, gate, up and down projections.

1. SFT, `examples/sft/qwen3/qwen3-4b-mark-reading-replay-lora.yaml`, training seed 42: one epoch over 48,000
   mark-reading rows of seed 2 (16,000 rules a tier, one item each, true marks, the perfect reader's pick as the
   answer) and 7,805 replay rows. Learning rate 1e-4 cosine with 32 warmup steps, batch 4 with 4 accumulation
   steps, packed to 4,096 tokens: 671 steps, 2,973 s of training (`reproduce.md`). The merged result is the final
   SFT model.
2. Environment GRPO, `examples/grpo/environmental/qwen3/mark-reading-episode-qwen3-4b-lora.yaml`, training seed 43,
   from the final SFT model: 3,000 episode rows of seed 2, each one hidden rule and 12 orders, rewarded with the share
   of orders answered right. Each step plays 8 episodes for each of 8 rules at temperature 1.0, learning rate 1e-5
   constant, no KL term. It ran 50 steps on HF Jobs, one H200 for the trainer and one for the vLLM server. The mean
   reward over the 50 steps was 0.536, and every step had a gradient (`grpo-steps.md`). The recipe stops at step 50
   because a 150-step run from the same model scored higher on held-out episodes at step 50 than at steps 100 and
   150 (`episodes.md`).

The replay rows are the base model's own greedy replies to public chat and function-calling prompts. An earlier SFT
on the mark-reading rows alone (stage 1, `examples/sft/qwen3/qwen3-4b-mark-reading-lora.yaml`) cost -0.092
[-0.129, -0.058] on BFCL irrelevance and -0.140 [-0.260, -0.020] on BFCL simple JavaScript against the base
(`general-checks.md`). Stage 1 stays in the tables as a comparison. The rows and their sources are on the dataset
card.

## Reproducing

`bash competition/reproduce.sh` in bhavya94/halo runs both stages in Halo's Hopper image. Its first stage writes
the rows, trains the SFT model on one H100 and merges it. Its second stage needs a vLLM server on a second GPU booted
from that model, as the script's header shows, then trains the environment stage at seed 43 and merges step 50.

One run of the script from a clean export of commit `b52252f6` (`rehearsal.md`) wrote 8 of its 10 row files
byte-identical to the submission's; the other two hold the same rows once a route list added later is dropped.
`b52252f6` is a commit of the private repository this work was done in, so bhavya94/halo does not have it. The
rebuilt model scores a gate mean of 0.915 against this model's 0.930 and 0.952 against 0.951 on seed 11. On orders
19 to 24 of the seed-7 episodes it reaches 0.972, 0.905 and 0.732 against 0.958, 0.896 and 0.746. The SFT recipe at
four training seeds gives gate means of 0.920 to 0.931 (`training-seeds.md`); that spread covers the SFT stage only,
and one rebuild does not say how far two rebuilds usually land.

## Limits

- The model takes every mark as true. Shown flipped marks on the gate, it picks a route a flipped mark calls right
  in 1.000 [1.000, 1.000], 0.986 [0.978, 0.994] and 0.915 [0.896, 0.934] of answers on the three tiers
  (`reported-checks.md`).
- On the exception tier it stays below the perfect reader: a gate score of 0.814 [0.762, 0.864].
- On the held-out job, where support tickets go to four teams in wording no training row uses, it scores a mean of
  0.872 (seed 5), below stage 1's 0.919 (`reported-checks.md`). SFT runs on several jobs reach 0.936 to 0.951 there,
  but they train stage 1's recipe without the replay rows, so stage 1 is their like-for-like baseline, not the final
  SFT model at 0.867 (`jobs.md`).
- No eval item repeats a training item, but a hidden rule can. All 200 threshold rules of every eval seed are also
  SFT rules, as are 18 to 30 of 200 lookup rules and at most 2 of 200 exception rules. On seeds 11 to 13 the final
  SFT model's accuracy is 0.934 on the 256 lookup items whose rule is an SFT rule and 0.940 on the other 2,144
  (`rule-overlap.md`).
- Every eval row of seeds 11 to 13 shares runs of 13 words with the SFT prompts, because every item fills its tier's
  one template with a few names, sizes, colors and weights. None copies an SFT prompt, and no SFT prompt holds more
  than 3 of an eval item's 16 attempt lines (`text-overlap.md`).
- On BFCL multiple it scores 0.925 against the base's 0.940 on 200 tests, a difference of -0.015
  [-0.035, +0.000] at the lower end of the final SFT model's interval, [-0.015, +0.015] (`general-checks.md`).
- It was trained and measured on the direct prompt only, and the task is synthetic.

## Third-party materials

- The task's idea and some of its names (the routes Plum, Fig and Lime, the order fields size and color) come from
  Abdullahi Dattijo, "I Told an AI Agent That Its Wrong Answers Were Right. One Model Believed Me.", Towards Data
  Science, 2026-10-31, and its repository `abduldattijo/reward-labels-in-context-test` at commit `2b137e01`, which
  states no licence. No code was copied.
- Base model: Qwen/Qwen3-4B-Instruct-2507, revision `cdbee75`, Apache-2.0. It also wrote the replay rows.
- Replay prompts: MadeAgents/xlam-irrelevance-7.5k, revision `34323bf`, CC-BY-4.0, built from
  Salesforce/xlam-function-calling-60k; NousResearch/hermes-function-calling-v1, revision `dae3e1d`, file
  `func-calling-singleturn.json`, Apache-2.0; HuggingFaceH4/ultrachat_200k, revision `8049631`, MIT.
- Checks run and not trained on: BFCL non-live through bfcl-eval 2026.3.23 (Apache-2.0); IFEval (google/IFEval,
  revision `966cd89`, Apache-2.0) through lm-evaluation-harness 0.4.13 (MIT); MMLU (cais/mmlu, revision `c30699e`,
  MIT) through Halo's exam_qa environment; GSM8K (openai/gsm8k, revision `740312a`, MIT).

## Links

- Code, recipes and the results pack: [bhavya94/halo](https://github.com/bhavya94/halo/tree/work), branch `work`
- Writeup: [rayasthaila/mark-reading-writeup](https://huggingface.co/spaces/rayasthaila/mark-reading-writeup)
- Data: [rayasthaila/mark-reading](https://huggingface.co/datasets/rayasthaila/mark-reading)
