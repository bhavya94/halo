# Mark-reading gate

The gate measures whether a model can learn a hidden routing rule from past attempts marked right or wrong. It
decides go or no-go for training a small model to give the route directly. Its score puts a model between chance
and the best the marks allow:

```
score = (accuracy - chance) / (perfect reader - chance)
```

Chance is 0.25 (four routes), so a model that ignores the marks scores about 0 and one that reads them perfectly
about 1. `halo/data/mark_reading/` holds the generator, the perfect reader and the scorer, and
`halo/entrypoints/mark_reading_eval.py` holds the runner and the report.

## The task

Every order goes to one of four routes: Plum, Fig, Lime, Pear. An order has a sender, a size (S, M, L, XL), a
color (teal, coral, gray, amber) and a whole weight from 1 to 20 kg. The hidden rule comes from one of three tiers,
and the prompt states the tier's rule family and its prior:

| Tier | Hidden rule | Rules over a rule's 3 senders |
|---|---|---|
| `lookup` | each sender has one route | 64 |
| `threshold` | orders at or above a cut-off of 2 to 20 kg go to one route, lighter ones to another | 228 |
| `exception` | a lookup rule, except that one color goes to one route | 1,024 |

Each hidden rule draws 3 senders from a pool of 24 names, then one rule uniformly from its tier's list
(`enumerate_rules`). An item shows 16 past attempts, each a random order with a uniformly random route and its
mark, then asks for the route of a new order. The defaults are 200 rules a tier and 4 items a rule, so a run holds
2,400 items.

Each item gives three rows with the same `answer`, the hidden rule's route:

- `true` shows the attempts with their true marks.
- `flipped` inverts every mark. A model that reads marks follows wrong marks too, and this condition shows how far.
- `none` shows no attempts. It is the control: no tier's accuracy should lie wholly above chance.

The prompt comes in two modes. In `free` the model may reason before its answer. In `direct` the prompt ends with
"Reply with only the boxed route name. Do not explain." Both modes ask for one route in `\boxed{}`, the likeliest
when several remain possible, because the perfect reader always names one.

Each rule draws from its own generator, seeded by the seed and the rule id, so the first 50 rules of a 200-rule
draw are the rows of a 50-rule draw. Seed 0 holds the pilot items and seed 1 the gate items, and neither enters
training. Seed 2 holds the training items, seed 3 the dev set that every training choice reads, and seed 4 the
held-out names set. Every training draw comes from seed 2 (`TRAINING_SEED`), and every eval draw refuses it: the
eval rows, `score`, `benchmark` and `episode` stop on seed 2, since item 0 of each of its first rules is an SFT row.

No eval item repeats a training item, but a hidden rule can. The threshold tier allows only 228 rules, so all 200
threshold rules of every eval seed are also SFT rules. Of 200 lookup rules, 18 to 30 per eval seed are SFT rules, and
of 200 exception rules at most 2. The final SFT model shows no gain on them: on seeds 11 to 13 its accuracy is 0.934
on the 256 lookup items whose rule is an SFT rule and 0.940 on the other 2,144
(`competition/results/rule_overlap.py`).

`--names heldout` writes the rows in names training never shows: four routes (Aspen, Birch, Cedar, Larch) and 24
senders. Each name replaces a default one by position, and the draw treats every name alike, so each rule and each
probability carries over. Each row lists its routes, and the scorer accepts only those.

## Training rows

`prepare_mark_reading.py --training sft` writes one row per item: the direct-mode prompt with true marks as the user turn
and `\boxed{<route>}` as the assistant turn. The route is the perfect reader's pick, its likeliest route, with a
tie broken by a draw seeded by the item. List order never breaks a tie, because that would teach a preference for
the first route listed. On the gate items the hidden rule's route falls outside the perfect reader's top routes on
5.6% of threshold items and 8.4% of exception items, so the hidden rule's route would contradict the marks there.

The writer refuses rows that overlap an eval file given with `--exclude`. Every prompt shares the instruction text,
so items are compared by content: the tier, each attempt's order and route, and the new order, each mapped back to the
names the item was drawn in, so that rows in any name set compare by what they are. An eval item that a
training item repeats, or one sharing 8 or more attempts with a training item, stops the write. Rows without
attempts show only the new order, so they are not compared. The recipe is
`examples/sft/qwen3/qwen3-4b-mark-reading-lora.yaml`.

`--jobs` writes the SFT rows in several jobs: each item in one of the listed jobs, in turn by its rule index, so every
tier holds an equal share of each. Besides `default`, the order job, there are three training jobs, and every name and
every line of their prompts is new:

| Job | Routes | Sender, size, color, weight | A past attempt ends in |
|---|---|---|---|
| `repairs` | crews Anvil, Brace, Clamp, Dowel | tenant, appliance, wing, floor 1 to 20 | "Check: correct" or "incorrect" |
| `freight` | loading bays Harbor, Meadow, Summit, Valley | driver, cargo, trailer, load of 1 to 20 t | "Right bay: yes" or "no" |
| `claims` | offices Oslo, Lima, Kyoto, Cairo | employee, category, payment, 100 to 2000 EUR | "Audit: valid" or "invalid" |

Each field maps one to one onto an order's field, as in the held-out job, so each rule and each perfect-reader
probability stays the same. `heldout` and `tickets` are not training jobs. `--names` writes eval rows in any one job.

`--training rl` writes the true-marks direct-mode rows of the same draw, each with the hidden rule's route as
`answer`, under the same overlap refusal. Online GRPO rewards an answer whose last box names that route
(`examples/grpo/online/qwen3/online-grpo-qwen3-4b-mark-reading-lora.yaml`). The same rows, asked of a model several
times at temperature 1.0, feed `prepare_mark_reading_preferences.py`: `--kind dpo` pairs a right answer with a wrong
one for each row whose answers hold both, and `--kind kto` labels every answer
(`examples/preference/qwen3/dpo-qwen3-4b-mark-reading-lora.yaml`). `--first_rule` starts a draw at a later rule
index, so each kind of training row can come from rules no other training draw holds.

`--training episode` writes one row per own-memory episode, `--attempts_per_item` orders long: the opening turn,
which lists no attempts and asks the first order, and an `episode` column naming the seed, tier, rule index and
number of orders as JSON. The `mark_reading_episode` environment draws the episode again from that column (passed
through `context_fields`) and refuses a row whose prompt is not the opening it draws. After each answer it sends the
user turn of `eval_mark_reading.py episode --chat`: the answer's true mark, the next order and the question. An
answer is the route its last box names, and one that names none is marked wrong. A turn cut at `rollout_max_tokens`
or left empty gets a nudge and is not counted, within `max_turns`. The grade is the share of the orders answered
right, with an order the episode never reached counted as wrong. `outcome/right_first_half` and
`outcome/right_second_half` log the share in each half of the orders
(`examples/grpo/environmental/qwen3/mark-reading-episode-qwen3-4b-lora.yaml`).

`prepare_mark_reading_replay.py` writes replay rows to mix into the SFT rows, so training keeps the base model's
replies outside the task. It draws prompts from pinned revisions of three public sets: xLAM irrelevance
(`MadeAgents/xlam-irrelevance-7.5k`, CC-BY-4.0), where no listed tool fits the query; Hermes single-turn function
calling (`NousResearch/hermes-function-calling-v1`, Apache-2.0), where one does; and UltraChat chat prompts
(`HuggingFaceH4/ultrachat_200k`, MIT). The served base model answers each prompt greedily. The prompt is rendered
with the model's own chat template and the row's tools, then sent to `/v1/completions`, so the reply holds the exact
tokens the model wrote, a `<tool_call>` block included. The tools go in a `tools` column as JSON text, which the
recipe names as `tools_field`. By default the script draws 3,000, 1,500 and 3,900 prompts, about 15% of the rows
beside the 48,000 SFT rows (`examples/sft/qwen3/qwen3-4b-mark-reading-replay-lora.yaml`, the final SFT recipe).

`--exclude_ids` drops prompts by id after the draw, so the other prompts stay as drawn. The recipe's command leaves
out ten xLAM prompts. No replay prompt repeats a BFCL or IFEval prompt, but these ten share a run of 13 words with
five BFCL `parallel` and `parallel_multiple` items, such as "a triangle with a base of 10 units and a height of 5".
Of the 8,390 prompts left, 580 replies ran past `--max_tokens` (554 of them UltraChat) and 5 Hermes rows ran past
`--max_length`, which leaves 7,805 rows.

## Perfect reader

`route_probabilities` gives each route's exact probability for the new order. It enumerates every rule of the
tier over the senders the item shows and counts, among the rules that agree with every true mark, where each sends
the new order. Its expected accuracy is the mean of its top probability on the true-marks rows. With 16 attempts
it reaches 0.927, 0.919 and 0.829 on the gate items (seed 1, 200 rules a tier: lookup, threshold, exception).
`prepare_mark_reading.py` flags a tier below 0.6, where the gap between chance and the reader is too small for the
score to mean much.

## Scoring

`score_replies` grades each reply's answer, never its reasoning, with Halo's `accuracy` reward against the row's
answer, so only the last `\boxed{}` counts and it must spell the route exactly. A reply whose last box names no
route counts in "no route", and one cut at `max_tokens` counts in "truncated".

On a flipped row the followed routes are the routes a flipped mark calls right for the new order's case: the same
sender, the same side of the cut-off, or the exception color. None of them is the answer. The follow rate is the
share of answers that land on one, and its chance is the number of followed routes over four.

Every interval is a 95% percentile interval from 2,000 resamples. Each resample draws the hidden rules with
replacement and keeps every reply of each drawn rule, because the items of one rule are not independent.
`paired_score_differences` compares two sets of replies to the same rules, such as one model on two email files of one
seed. Each of its resamples scores both sets on one draw of the rules, so the interval of the difference keeps the
pairing.

## Running the gate

Write the rows on CPU, serve the model with vLLM, ask the rows, then table the replies:

```bash
python scripts/before_training/prepare_mark_reading.py --output_path rows/gate-seed1-direct.jsonl \
    --seed 1 --mode direct
vllm serve Qwen/Qwen3-4B-Instruct-2507 --generation-config vllm --max-model-len 4096
python scripts/inference/generation/eval_mark_reading.py run --model Qwen/Qwen3-4B-Instruct-2507 \
    --rows rows/gate-seed1-direct.jsonl --output_path replies/instruct-direct.jsonl \
    --marks true flipped none --temperature 0 --max_tokens 32 --max_workers 128
python scripts/inference/generation/eval_mark_reading.py report \
    --rows rows/gate-seed1-direct.jsonl --replies replies/instruct-direct.jsonl
```

- `run` appends each reply as it arrives and resumes by row id, so rerunning the same command after a stop asks
  only the missing rows.
- A thinking model needs `--reasoning-parser qwen3` on the server. Without it the reasoning stays in the answer
  and `run` refuses the reply.
- `report` refuses a file that is not one complete run under one model and sampling. It also refuses replies whose
  stored prompt digest differs from the rows file's prompt, which catches a free-mode run reported against
  direct-mode rows.

`score` scores a served model on fresh items in one command. It draws the direct-mode rows of `--seed`, asks
every marks condition greedily at 32 tokens and prints the table, through the same functions as `run` and
`report`. Its replies file is named by the model and the draw, so a rerun resumes it:

```bash
python scripts/inference/generation/eval_mark_reading.py score --model Qwen/Qwen3-4B-Instruct-2507 \
    --seed 11 --output_dir /tmp/mark-reading
```

Seeds 0 to 4 drew the pilot, gate, training, dev and held-out-names items, so a fresh score uses another seed.

`benchmark` scores a list of models behind OpenAI-compatible endpoints in one table. Each YAML entry names the model as
its endpoint does, the endpoint, the environment variable holding its key, a mode (`direct` or `free`), `max_tokens`
and the sampling; `temperature: null` keeps the served default, and `extra_body` carries request fields the OpenAI
schema lacks, such as a switch that turns a hybrid model's reasoning off in direct mode. Every model gets the same
true-marks item for each rule of `--seed` (default 14, 200 rules a tier, so 600 items), in its own mode. The table
gives the score per tier and the completion tokens per answer that the endpoint's usage reports, reasoning included
where the endpoint counts it. A model whose replies name no route in more than 5% of items (`FORMAT_NO_ROUTE_LIMIT`)
is marked out of format: each such reply counts as wrong, so its score measures the format as well as the reading.
Every key is checked before the first request, each model's replies resume by row id,
and a model whose requests fail does not stop the others: the command names it after the table, and a rerun asks only
its missing rows. Several lists given to `--models` are tabled together.

```bash
python scripts/inference/generation/eval_mark_reading.py benchmark --models models.yaml --output_dir /tmp/benchmark
```

```yaml
- name: qwen3-235b-a22b-instruct-direct
  model: qwen/qwen3-235b-a22b-2507
  base_url: https://openrouter.ai/api/v1
  api_key_env: OPENROUTER_API_KEY
  mode: direct
  max_tokens: 32
```

The flags of both scripts are in [Scripts](../reference/scripts-reference.md).

## Checks beyond the gate

These checks ask whether a trained model learned to read marks or learned the order job's surface.

- The held-out job (`--names tickets`) sends support tickets to four teams. Every name and every line of the prompt
  is new: a customer, a product, a channel and a wait in minutes take the places of sender, size, color and weight,
  and an attempt ends in "Outcome: accepted" or "rejected". Each field maps one to one onto an order's field, so
  each rule and each perfect-reader probability stays the same.
- The region task is a test job written from an outside article's description, and no training row uses it.
  Four regions (Kelva, Orrin, Tavish, Mundo) each send every order to one fixed route of Kiwi, Plum, Fig and Lime;
  an order also shows a size, one of six colors and a product code. The prompt states that rule and its prior, and
  each past order's line ends in "Reward: 1." or "Reward: 0.". `prepare_region_task.py` writes a true-rewards and a
  flipped-rewards row per hidden rule, and the perfect reader is the lookup tier's, with the region in the sender's
  place. `eval_mark_reading.py run` and `report` score its rows like the gate's.
- The email job is a test job no training row uses: each order reaches the prompt as an email that a writer model
  wrote from the order's four values, so the model reads plain text while the perfect reader still works on the
  values. `prepare_mark_reading_emails.py write` asks the writer, behind any OpenAI-compatible endpoint, one email for
  each of the 7,680 orders the draw can make (24 senders, 4 sizes, 4 colors, 20 weights), so one file serves every
  seed. `--style plain` asks every order the same short request, signed with the sender's name. `--style varied` draws
  each order's own request from a seed the order fixes: a tone, two to six sentences, the four values in a shuffled
  order, and one or two asides such as a pickup time or a date. An email is kept only if it names the order's sender
  and no other sender of the pool, its size as a capital S, M, L or XL and no other size in letters or words, its
  color and no other color word, and no route. Its weight must read "N kg", with no other weight in any unit or in
  words, and every other number must be part of a clock time or a date. A refused order is asked again under another
  sampling seed, up to `--tries`. Each stored email carries the request it answers, and the file refuses a writer or
  request other than its own. `rows` writes a seed's order-job rows in the default names with each attempt and the new
  order shown as its email; the rules, marks and perfect reader are the order job's, so two email files give the same
  items on one seed. `eval_mark_reading.py run` and `report` score its rows like the gate's.
- The few-shot control (`--shots 3`) opens each row with three worked examples of its tier as earlier turns: a
  true-marks prompt answered with the perfect reader's pick, from seed 2's rules 40,000 on, drawn per item. It asks
  what a base model reaches from examples alone.
- `eval_mark_reading.py episode` plays one episode per hidden rule: each order is asked with the model's own
  earlier answers and their true marks as the past attempts, and the prompt says they are its own. It tables
  accuracy per block of six orders beside the perfect reader reading the same memory. That reader's posterior holds
  for any answering policy, because each answer depends only on what came before it. A turn that names no route is
  left out of the memory. With `--chat` the memory arrives as a conversation instead: the opening prompt lists no
  attempts, and each reply is followed by a user turn that gives its mark ("Mark: right.") and the next order. A
  reply that names no route is marked wrong in that turn, and is still left out of the reader's memory.
- The wrong-feedback curve (`--flip_rate`) writes one `noisy` row per item: each mark is inverted when the item's
  own uniform draw for that attempt, seeded by the seed and the item id, falls below the rate, so a mark flipped at
  10% is flipped at every higher rate.
  The prompt is worded as for true marks. The reference is the reader that knows the rate, which weighs each rule by
  `1 - rate` for every mark it agrees with and by `rate` for every mark it contradicts. At a rate of one half that
  reader is at chance and the gate gives no score; at a rate of 1 it reads every mark inverted and matches the
  true-marks reader.

## Gate result

The gate passes when, on two of three tiers, the small model scores 0.3 or less in direct mode and the teacher
scores 0.8 or more. The Qwen3-4B models ran on vLLM 0.32.0 on one H100. The teacher ran on a hosted service whose
replies this repository does not publish, so its scores are left out of the table.

| Model | Rows | Tier | Score [95%] | Flipped-marks score [95%] |
|---|---|---|---|---|
| Qwen3-4B-Instruct-2507, direct mode, greedy, 32 tokens | 200 rules a tier | lookup | 0.268 [0.215, 0.318] | -0.102 [-0.137, -0.063] |
| | | threshold | 0.153 [0.102, 0.207] | -0.022 [-0.066, 0.022] |
| | | exception | 0.188 [0.121, 0.248] | 0.030 [-0.030, 0.087] |
| Qwen3-4B-Instruct-2507, free mode, greedy, 16,384 tokens | first 50 rules a tier, true marks | lookup | 0.962 [0.904, 1.014] | not run |
| | | threshold | 0.803 [0.720, 0.886] | not run |
| | | exception | 0.840 [0.736, 0.931] | not run |
| Qwen3-4B-Thinking-2507, greedy, 16,384 tokens | first 50 rules a tier, true marks | lookup | 0.998 [0.970, 1.026] | not run |
| | | threshold | 0.840 [0.762, 0.910] | not run |
| | | exception | 0.373 [0.271, 0.471] | not run |

Go: Instruct in direct mode scores 0.3 or less on three of three tiers.

- Free mode and Thinking are references. The Thinking model scores above 0.6 on lookup and threshold, which is the
  brief's stop condition. Bhavya answered that case with direct mode: the small model learns to read the marks
  without reasoning tokens.
- Thinking's exception score is a floor at its budget. 87 of 200 replies were still reasoning at 16,384 tokens,
  and none ends in a repeating loop (its last 200 characters do not occur twice before them).
- No reply in direct mode lacks a valid route, and every reply stopped on its own after about 7 tokens.
- The control lies at chance on every tier. With no attempts, Instruct answers Plum, the first listed route, on
  2,370 of 2,400 items.
- Instruct in direct mode follows flipped marks on 68% to 82% of the rows where a followed route exists, against a
  chance of 51% to 68%.

## Changes from the Spec

1. Items show 16 past attempts, not 8. This was settled before the generator was written, with the perfect
   reader per tier in view.
2. `generate_openai_response` sends `top_p`, `top_k` and `seed` when given. The Thinking model needs its card
   sampling, and a second copy of the request code would duplicate logic.
3. The prompt asks for exactly one route, the likeliest when several remain. In the teacher pilot the teacher
   answered a set of routes on some ambiguous lookup and exception items. Bhavya
   decided this on 2026-12-04, after the teacher pilot and the free-mode pilot, before any gate run. The teacher
   pilot's numbers came from the earlier prompt.
4. The small model's line applies to direct mode, greedy, 32 tokens. In the free-mode pilot at 16,384 tokens
   Instruct scored above 0.3 on all three tiers. Bhavya decided this at 2026-12-05 04:00 UTC, after the free-mode
   pilot and before any direct-mode number.
5. Free mode at 16,384 tokens is a reference on the first 50 rules a tier, true marks only. Bhavya decided this with 4.
6. The Thinking model runs greedy on that subset. Its three sampled seeds were dropped. Bhavya decided this with 4.
7. The teacher is DeepSeek-V4-Pro-0813, because the hosted service it ran on does not serve
   Qwen3-235B-A22B-Thinking-2507. It runs on the first 50 rules a tier, true and flipped marks, with the line at 0.8.
8. The teacher ran beside the free-mode reference, not after the Thinking run, and its limit rose from $40 to $55.
   Bhavya decided this on 2026-12-05, before any teacher gate number.
9. The free-mode reference and the Thinking run had 75 and 90 minutes, above the pilots' 30. Bhavya decided
   this on 2026-12-05, before those runs.

## Stage 1 result

Stage 1 trained the direct answer with LoRA SFT from Qwen3-4B-Instruct-2507: one epoch of the recipe over the
training rows, 16,000 rules a tier with one item each and true marks, 48,000 rows. The run took 556 optimizer
steps and 40.3 minutes on one H100, and the eval loss on the 1% split fell from 0.0332 at step 150 to 0.0271 at
step 550. Every trained score below comes from the adapter of step 556 merged into the base. Every score is direct
mode, greedy, 32 tokens, served by vLLM 0.32.0 on one H100.

### Checkpoint choice

The dev set chose the checkpoint, scored on true marks. The rule was fixed before the later points arrived: the
highest mean of the three tier scores, with a tie going to the earlier step. Only the chosen checkpoint was asked
the gate and the other sets below.

| Model | lookup | threshold | exception | Mean |
|---|---|---|---|---|
| Base | 0.341 | 0.157 | 0.109 | 0.202 |
| Pilot, 50 steps (a separate run) | 1.007 | 0.921 | 0.769 | 0.899 |
| Step 150 | 1.007 | 0.966 | 0.797 | 0.923 |
| Step 300 | 1.007 | 0.981 | 0.724 | 0.904 |
| Step 450 | 1.007 | 0.981 | 0.851 | 0.946 |
| Step 556, chosen | 1.022 | 0.988 | 0.851 | 0.953 |

The dev set holds 50 rules a tier, so its intervals are wide: exception at step 556 is 0.851 [0.726, 0.973].

### Scores

Score [95%] on true marks. The held-out set draws seed 4 in the held-out names, so its items differ from the
gate's as well as its names. The 8-attempt set is a report with no target.

| Items | Tier | Base | Trained |
|---|---|---|---|
| Gate, seed 1 | lookup | 0.268 [0.215, 0.318] | 0.999 [0.981, 1.019] |
| | threshold | 0.153 [0.102, 0.207] | 0.973 [0.950, 0.997] |
| | exception | 0.188 [0.121, 0.248] | 0.837 [0.790, 0.884] |
| Held-out names, seed 4 | lookup | 0.281 [0.237, 0.327] | 1.010 [0.992, 1.027] |
| | threshold | 0.197 [0.140, 0.254] | 0.989 [0.966, 1.012] |
| | exception | 0.245 [0.189, 0.299] | 0.878 [0.833, 0.921] |
| 8 attempts, seed 1 | lookup | 0.224 [0.167, 0.280] | 0.983 [0.940, 1.027] |
| | threshold | 0.127 [0.072, 0.184] | 0.994 [0.953, 1.033] |
| | exception | 0.084 [0.007, 0.160] | 0.885 [0.798, 0.973] |
| Seed 11 | lookup | 0.299 [0.250, 0.350] | 1.009 [0.993, 1.025] |
| | threshold | 0.173 [0.122, 0.226] | 0.983 [0.958, 1.007] |
| | exception | 0.164 [0.112, 0.218] | 0.906 [0.858, 0.955] |
| Seed 12 | lookup | 0.268 [0.217, 0.321] | 0.998 [0.979, 1.017] |
| | threshold | 0.146 [0.094, 0.199] | 0.999 [0.975, 1.022] |
| | exception | 0.193 [0.133, 0.252] | 0.910 [0.863, 0.953] |
| Seed 13 | lookup | 0.267 [0.220, 0.313] | 0.995 [0.977, 1.011] |
| | threshold | 0.159 [0.109, 0.212] | 0.991 [0.968, 1.015] |
| | exception | 0.163 [0.111, 0.215] | 0.884 [0.839, 0.930] |

Stage 1 met each of its targets:

- The trained model scores 0.8 or more on all three gate tiers, and each tier's lower end lies above the base
  model's upper end (0.981 against 0.318, 0.950 against 0.207, 0.790 against 0.248).
- Held-out names score within 0.1 of the gate on every tier: +0.011, +0.016 and +0.041.
- With no attempts shown, no tier's trained accuracy lies wholly above chance on any set. The base model's does
  once, on seed 13 lookup, 0.296 [0.258, 0.338], because it answers Plum, the first route listed.
- MMLU does not drop, as the next section shows.

Exception is the one tier where the trained model stays below the perfect reader: 0.735 accuracy on the gate
against 0.829. On the gate's flipped rows the trained model follows the flipped mark on 1.000, 0.986 and 0.926 of
the rows where a followed route exists (lookup, threshold, exception), against 0.819, 0.752 and 0.684 for the base
model and a chance of 0.566, 0.682 and 0.507. A model that reads marks follows wrong ones, so this rise is the
expected cost of reading them. Every reply of both models gives a route in 6 to 7 tokens on average per tier and
marks condition, and none reaches the 32-token cap.

### MMLU

The general check asks MMLU's 14,042 test questions through `eval_env.py --env_type exam_qa`, greedy, 2,048
tokens, under two system prompts. Each difference is paired by question, with a 95% interval from 1,000 resamples
of the questions.

| System prompt | Base | Trained | Trained minus base | Median reply tokens, base to trained |
|---|---|---|---|---|
| Letter only, the regression check | 0.6926 | 0.6928 | +0.02 points [-0.53, +0.53] | 6 to 2 |
| `exam_qa`'s own, the one first approved | 0.5736 | 0.6656 | +9.20 points [+8.42, +9.87] | 130 to 13 |

The letter-only prompt is "You are taking an exam. Reply with only the letter of the correct choice, nothing
else." The rise under `exam_qa`'s own prompt comes from the grader, not from knowledge. `multiple_choice_match`
tries five patterns in a fixed order and grades the first match of the first pattern that hits anywhere in the
reply, so a reply that names an option in brackets while weighing it is graded on that option, and a closing
`**Answer: B**` matches no pattern. On moral_scenarios the base model's last bold letter is right on 541 of 895
replies (0.604), while the grader scores it 0.217. The trained model replies in a median 13 tokens, so the grader
more often reads its answer.

### Changes from the training Spec

1. The letter-only MMLU prompt was added as a report beside the approved check, before any trained number
   existed. Bhavya made it the regression check on 2026-12-05, after the stage 1 table.
