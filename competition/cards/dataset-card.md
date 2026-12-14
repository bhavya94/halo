---
license: [apache-2.0, cc-by-4.0, mit]
language: [en]
task_categories: [text-generation]
tags: [synthetic, halo, halo-competition, in-context-learning, function-calling]
pretty_name: Mark reading
size_categories: [10K<n<100K]
configs:
- config_name: sft
  data_files: train/sft-seed2.jsonl
- config_name: replay
  data_files: train/replay-seed2.jsonl
- config_name: episode
  data_files: train/episode-seed2.jsonl
- config_name: eval
  data_files:
  - split: gate
    path: eval/gate-seed1-direct.jsonl
  - split: dev
    path: eval/dev-seed3-direct.jsonl
  - split: heldout_names
    path: eval/heldout-seed4-direct.jsonl
  - split: gate_8_attempts
    path: eval/gate-seed1-direct-8attempts.jsonl
  - split: pilot
    path: eval/pilot-seed0-direct.jsonl
---

# Mark reading

This dataset was made for the White Circle Halo Competition, post-training track `ft-hf`. It holds the rows that
trained [rayasthaila/qwen3-4b-mark-reading](https://huggingface.co/rayasthaila/qwen3-4b-mark-reading) from
Qwen/Qwen3-4B-Instruct-2507 with [Halo](https://github.com/whitecircle/halo), the eval rows that scored it, and under
`results/raw/` the stored outputs behind every table of its results pack. The code that writes each file is in
[bhavya94/halo](https://github.com/bhavya94/halo/tree/work), branch `work`: `halo/data/mark_reading/`, the scripts
under `scripts/before_training/`, and `competition/reproduce.sh`, which writes the training and eval rows and trains
the model.

## The task

Each item asks for the route of a new order, given past attempts marked right or wrong under a hidden routing rule.
Every order goes to one of four routes: Plum, Fig, Lime, Pear. An order has a sender, a size (S, M, L, XL), a color
(teal, coral, gray, amber) and a whole weight from 1 to 20 kg. The hidden rule comes from one of three tiers, and the
prompt states the tier's rule family and its prior:

- `lookup`: each sender has one route.
- `threshold`: orders at or above a hidden cut-off of 2 to 20 kg go to one route, lighter ones to another.
- `exception`: a lookup rule, except that one color goes to one route.

Each past attempt picked a route at random and was then marked. A program draws each hidden rule, so it knows every
right answer and computes the **perfect reader**: each route's exact probability given the marks shown, and the most
probable route. A model's score is `(accuracy - 0.25) / (perfect reader's accuracy - 0.25)`, so 0 is chance and 1
is the best the marks allow. Only the last `\boxed{}` of a reply counts, and it must spell a route exactly.

## Files

| file | seed | what it holds |
|---|---|---|
| `train/sft-seed2.jsonl` | 2 | 48,000 rows, 16,000 rules a tier with one item each and true marks: the direct-mode prompt as the user turn and the perfect reader's pick in `\boxed{}` as the assistant turn, a tie broken by a draw seeded by the item |
| `train/replay-seed2.jsonl` | 2 | 7,805 public chat and function-calling prompts answered by the base model, mixed into the SFT rows (see the section on replay rows) |
| `train/episode-seed2.jsonl` | 2 | 3,000 rows, 1,000 rules a tier from rule 30,000: the opening turn of a 12-order episode and an `episode` column the `mark_reading_episode` environment draws the episode from |
| `eval/gate-seed1-direct.jsonl` | 1 | the gate: 200 rules a tier, 4 items a rule, each item in three marks conditions |
| `eval/dev-seed3-direct.jsonl` | 3 | 50 rules a tier, 4 items a rule; every training choice read this set |
| `eval/heldout-seed4-direct.jsonl` | 4 | as the gate, in route and sender names no training row shows (Aspen, Birch, Cedar, Larch) |
| `eval/gate-seed1-direct-8attempts.jsonl` | 1 | the gate's rules with 8 past attempts in place of 16 |
| `eval/pilot-seed0-direct.jsonl` | 0 | 20 rules a tier, used for pilots only |
| `results/raw/` | | every stored output the results pack reads: replies, episodes, general checks, trainer states, training logs, billing exports and dashboard readings |

Each eval item gives three rows. `true` shows the attempts with their true marks, `flipped` inverts every mark, and
`none` shows no attempts, as a control. Each row carries `answer`, the hidden rule's route, and `perfect`, the perfect
reader's probability for each route. Every training draw comes from seed 2, and every eval command in Halo refuses
seed 2.

The SFT model trains on `train/sft-seed2.jsonl` and `train/replay-seed2.jsonl` with
`examples/sft/qwen3/qwen3-4b-mark-reading-replay-lora.yaml`. The environment stage then trains on
`train/episode-seed2.jsonl` with `examples/grpo/environmental/qwen3/mark-reading-episode-qwen3-4b-lora.yaml`: each
episode is one hidden rule and 12 orders, and after each answer the environment sends the answer's true mark and the
next order. Its reward is the share of orders answered right.

## Replay rows

`train/replay-seed2.jsonl` keeps the trained model's replies outside the task close to the base model's. Against
the base, an SFT on the mark-reading rows alone scored -0.092 [-0.129, -0.058] on BFCL irrelevance and -0.140
[-0.260, -0.020] on BFCL simple JavaScript. The same recipe with these rows mixed in scores +0.004 [-0.008, +0.017]
and +0.040 [-0.040, +0.120] (`general-checks.md`, 95% paired bootstrap).

Each row is a prompt from one of three public sets, answered once, greedily, by `Qwen/Qwen3-4B-Instruct-2507`
(revision `cdbee75`) served by vLLM. The prompt is rendered with the base model's chat template and the row's tools,
so the reply holds the exact tokens the model wrote. Each row holds `id` (source and row index), `source`, `messages`
(the user turn and the base model's reply) and `tools` (the tool schemas as JSON text, null for chat). Written by
`scripts/before_training/prepare_mark_reading_replay.py` with the command in the SFT recipe (`replay-rows.md`):

| source | revision | licence | rows | kept replies calling a tool |
|---|---|---|---|---|
| [MadeAgents/xlam-irrelevance-7.5k](https://huggingface.co/datasets/MadeAgents/xlam-irrelevance-7.5k), built from Salesforce/xlam-function-calling-60k | `34323bf` | CC-BY-4.0 | 2,972 | 117 |
| [NousResearch/hermes-function-calling-v1](https://huggingface.co/datasets/NousResearch/hermes-function-calling-v1), `func-calling-singleturn.json` | `dae3e1d` | Apache-2.0 | 1,487 | 1,486 |
| [HuggingFaceH4/ultrachat_200k](https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k) | `8049631` | MIT | 3,346 | 0 |

The xLAM irrelevance rows keep their CC-BY-4.0 licence and its attribution. The script left ten xLAM prompts out
by id because they share a run of 13 words with five BFCL `parallel` and `parallel_multiple` items. No kept prompt
repeats a BFCL or IFEval prompt or shares such a run with one (`overlap.md`). Of the prompts left, replies that ran
past 2,048 tokens (554 of them UltraChat) and 5 Hermes rows past 4,096 tokens were dropped. The file's sha256 is
`58f7f446e7fcc132e9ae7fcbb97247d8eb5af4531d4aa2d3b24301b5d1bb623f`, and `competition/reproduce.sh` downloads it at
revision `7a48dd7d8f4dcdb0a0f1ebfa77cca062df78cf29` of this repo and checks that hash.

## Overlap between training and eval

Every prompt shares the same instruction text, so the overlap check compares item content: the tier, each attempt's
order and route, and the new order. The training rows were written with every eval file above as an exclusion. The
writer stops on an eval item that a training item repeats, or on one that shares 8 or more attempts with a training
item. A plain text match reads high all the same: every eval row of seeds 11 to 13 shares runs of 13 words with the
SFT prompts, while none copies one and no SFT prompt holds more than 3 of an eval item's 16 attempt lines
(`text-overlap.md`).

A hidden rule can repeat even though no item does. The threshold tier allows 228 rules, so all 200 threshold rules
of every eval seed are also SFT rules. So are 18 to 30 of 200 lookup rules and at most 2 of 200 exception rules. The
SFT model scores no better on the shared rules: on seeds 11 to 13 its accuracy is 0.934 on the 256 lookup items whose
rule is an SFT rule and 0.940 on the other 2,144 (`rule-overlap.md`).

## Stored outputs

`results/raw/` at revision `bd53f16d0fdcad8103dc30c3332f63dd65a49579` holds the outputs as the evals wrote them.
Replies to fresh seeds, the dev set and the gate are under `score/` and `replies/`, own-memory episodes under
`episodes/`, and IFEval, BFCL, MMLU and GSM8K outputs under `general/`. `upstream/` holds the replies that
`competition/eval.sh` got from upstream vLLM's image. The rest are the hosted-model benchmark, the latency run,
trainer states, and the Modal and HF Jobs billing exports, beside the OpenRouter totals read on its usage dashboard.
`logs/` holds the training logs and the replay summaries that `reproduce.md` and `replay-rows.md` read, and the first
replay rows, the 7,815 rows before the ten xLAM prompts were left out. `competition/results/README.md` in
bhavya94/halo lists the command that wrote each output and the script that rebuilds each table from it. Every table
those scripts write was rebuilt from that revision alone and matched the committed table.

`results/raw/benchmark/` holds text that other models wrote: the replies of hosted models on OpenRouter to seed 14's
items.

On fresh seeds 11, 12 and 13 the model trained on these rows scores a mean of 0.949 over the three tiers, against
0.203 for the base model (`fresh-seeds.md`). Its other results are on its card,
[rayasthaila/qwen3-4b-mark-reading](https://huggingface.co/rayasthaila/qwen3-4b-mark-reading).

## Rebuilding the files

```bash
# in Halo's Hopper image, from the root of bhavya94/halo, branch work
bash competition/reproduce.sh
```

The script writes the eval rows, the SFT rows and the episode rows under `$OUT` (default
`/tmp/mark-reading-reproduce`) and downloads the replay rows, then trains. One run from a clean export of commit
`b52252f6` wrote 8 of its 10 row files byte-identical to the stored ones, all three training files among them. The
other two hold the same rows once a route list added later is dropped (`rehearsal.md`). `b52252f6` is a commit of
the private repository this work was done in, so bhavya94/halo does not have it.

## Sources and licences

- The task's idea and some of its names (the routes Plum, Fig and Lime, the order fields size and color) come from
  Abdullahi Dattijo, "I Told an AI Agent That Its Wrong Answers Were Right. One Model Believed Me.", Towards Data
  Science, 2026-10-31, and its repository `abduldattijo/reward-labels-in-context-test` at commit `2b137e01`, which
  states no licence. No code or data was copied.
- The mark-reading rows are generated by Halo's code, under Apache-2.0.
- The replay rows hold the base model's replies (Qwen/Qwen3-4B-Instruct-2507, Apache-2.0) to prompts from the three
  sets above, each under its own licence: CC-BY-4.0, Apache-2.0 and MIT.
- The checks under `results/raw/general/` ran BFCL non-live through bfcl-eval 2026.3.23 (Apache-2.0), IFEval
  (google/IFEval, revision `966cd89`, Apache-2.0) through lm-evaluation-harness 0.4.13 (MIT), MMLU (cais/mmlu,
  revision `c30699e`, MIT) and GSM8K (openai/gsm8k, revision `740312a`, MIT). No model trained on them.

The table below lists the hosted models in `results/raw/benchmark/`, with the service that ran each and the licence
its model card states. Each licence is the `license` field of the card's metadata on the Hub, read on 2026-12-07 at
the address given. Where the service names the model differently, the address is the Hub repo of the same release:
each OpenRouter name maps to the repo that OpenRouter's model catalog gives as its `hugging_face_id`. The table gives
the licence of each model's weights; it does not settle what each service's terms allow for the replies.

| model, as the service names it | service | licence | read at |
|---|---|---|---|
| `mistralai/mistral-small-3.2-24b-instruct` | OpenRouter | apache-2.0 | https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506 |
| `mistralai/ministral-8b-2512` | OpenRouter | apache-2.0 | https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512 |
| `meta-llama/llama-4-maverick` | OpenRouter | other: llama4 | https://huggingface.co/meta-llama/Llama-4-Maverick-17B-128E-Instruct |
| `qwen/qwen3-235b-a22b-2507` | OpenRouter | apache-2.0 | https://huggingface.co/Qwen/Qwen3-235B-A22B-Instruct-2507 |
| `microsoft/phi-4` | OpenRouter | mit | https://huggingface.co/microsoft/phi-4 |
| `openai/gpt-oss-120b` | OpenRouter | apache-2.0 | https://huggingface.co/openai/gpt-oss-120b |
| `deepseek/deepseek-v4.1-flash` | OpenRouter | mit | https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash |

## Links

- Code, recipes and the results pack: [bhavya94/halo](https://github.com/bhavya94/halo/tree/work), branch `work`
- Writeup: [rayasthaila/mark-reading-writeup](https://huggingface.co/spaces/rayasthaila/mark-reading-writeup)
- Model: [rayasthaila/qwen3-4b-mark-reading](https://huggingface.co/rayasthaila/qwen3-4b-mark-reading)
