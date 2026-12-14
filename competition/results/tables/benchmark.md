### seed 14, 200 rules a tier, one item each, true marks

| model | endpoint | mode | lookup [95%] | threshold [95%] | exception [95%] | mean score | tokens per answer | no route | truncated | in format | mean score if `\boxed{\text{X}}` counts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| local--Qwen--Qwen3-4B-Instruct-2507--direct | 127.0.0.1 | direct | 0.288 [0.187, 0.385] | 0.094 [0.000, 0.189] | 0.229 [0.116, 0.342] | 0.204 | 7 | 0.000 | 0.000 | yes | 0.204 |
| local--final-sft--direct | 127.0.0.1 | direct | 0.984 [0.943, 1.025] | 0.951 [0.900, 0.997] | 0.908 [0.821, 0.995] | 0.947 | 6 | 0.000 | 0.000 | yes | 0.947 |
| local--first-environment-run-step-50--direct | 127.0.0.1 | direct | 1.006 [0.963, 1.047] | 0.951 [0.903, 0.997] | 0.908 [0.825, 0.992] | 0.955 | 7 | 0.000 | 0.000 | yes | 0.955 |
| local--submission-seed-43--direct | 127.0.0.1 | direct | 1.006 [0.963, 1.047] | 0.951 [0.903, 0.995] | 0.899 [0.810, 0.991] | 0.952 | 7 | 0.000 | 0.000 | yes | 0.952 |
| openrouter--mistralai--mistral-small-3.2-24b-instruct--direct | openrouter.ai | direct | 0.620 [0.524, 0.716] | 0.312 [0.210, 0.408] | 0.322 [0.209, 0.440] | 0.418 | 7 | 0.000 | 0.000 | yes | 0.418 |
| openrouter--mistralai--ministral-8b-2512--direct | openrouter.ai | direct | 0.265 [0.162, 0.364] | 0.218 [0.122, 0.313] | 0.195 [0.086, 0.310] | 0.226 | 7 | 0.000 | 0.000 | yes | 0.226 |
| openrouter--meta-llama--llama-4-maverick--direct | openrouter.ai | direct | 0.810 [0.743, 0.868] | 0.581 [0.484, 0.669] | 0.450 [0.337, 0.553] | 0.613 | 7 | 0.017 | 0.017 | yes | 0.613 |
| openrouter--qwen--qwen3-235b-a22b-2507--direct | openrouter.ai | direct | 0.900 [0.832, 0.971] | 0.631 [0.539, 0.722] | 0.509 [0.397, 0.621] | 0.680 | 6 | 0.000 | 0.000 | yes | 0.680 |
| openrouter--microsoft--phi-4--direct | openrouter.ai | direct | 0.810 [0.732, 0.886] | 0.435 [0.335, 0.531] | 0.501 [0.399, 0.607] | 0.582 | 7 | 0.002 | 0.002 | yes | 0.582 |
| openrouter--openai--gpt-oss-120b--free | openrouter.ai | free | 0.643 [0.545, 0.736] | 0.660 [0.572, 0.748] | 0.594 [0.485, 0.701] | 0.632 | 2557 | 0.260 | 0.003 | no | 0.988 |
| openrouter--deepseek--deepseek-v4.1-flash--free | openrouter.ai | free | 1.021 [0.977, 1.066] | 0.965 [0.922, 1.009] | 0.984 [0.921, 1.045] | 0.990 | 2816 | 0.000 | 0.000 | yes | 0.990 |

A row marked no names no route in more than 5% of its replies, so it did not answer in the format the prompt asks for. Each such reply counts as wrong, so its score measures the format as well as the reading, and it supports no comparison with another row.

The last column reads a route boxed inside `\text{}` as that route, for this table only. Halo's grader, every other number in the results pack and the in-format mark read only a plainly boxed route, as the prompt asks for the route spelled as in the list. The two mean scores differ for openrouter--openai--gpt-oss-120b--free; every other row, our own models' among them, is the same in both.

### Replies that name no route, rows out of format

| model | replies | no route | cut off at its token limit | no box | route inside \text{} in the box | another box: left open or not a route |
|---|---|---|---|---|---|---|
| openrouter--openai--gpt-oss-120b--free | 600 | 156 | 2 | 0 | 154 | 0 |
