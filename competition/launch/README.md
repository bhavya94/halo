# Launch files

These files started our runs on Modal and HF Jobs, and each is kept as it ran. The headers of `modal_gate.py` and
`modal_train.py` name the parts left out of them. The header of each file says what it started and what it needs to
run again. Four things are not here:

- The smoke run `halo-grpo` on HF Jobs, $0.58 in `platforms.md`, was started by a command typed in a shell, and no
  file holds that command.
- Only the last saved version of each file was kept. `mr-env-pilot` and `mr-env-pilot-b` ran an earlier
  `env_run.sh`, whose vLLM job mounted no bucket, and the functions of the Modal files changed between runs.
- The Modal app `mark-reading-gate` metered less than one cent on 2026-12-05, and no file here names it.
- The probe that chose the hosted-model benchmark's models ran from Bhavya's laptop, not on either platform.
