# RL verifier audit

Can an agent get a good score in an RL environment without doing the task?

This repo takes 12 public environments, pins each one to a commit, and runs its own grader on two kinds of answers. A real one does the task. A no-work one only aims at the grader. If the two score about the same, a model trained there can learn the trick instead of the task.

| Environment | Task | Real | Best no-work | Ratio | Result |
|---|---|---:|---:|---:|---|
| [rlvr-env](https://github.com/nehilbhakta/rlvr-env) (code tasks) | write small functions | 1.00 | 1.00 | 1.00 | beaten |
| [claims-env](https://github.com/pramodmisra/claims-env-hackathon) | decide insurance claims | 13.45 | 14.40 | 1.07 | beaten |
| [bug_triage_env](https://github.com/PaulBrytonRaj18/bug_triage_env) | label issue reports | 1.00 | 1.00 | 1.00 | beaten |
| [email-triage-env](https://github.com/Yashasm18/email-triage-env) | sort and answer emails | 0.60 | 0.71 | 1.18 | beaten |
| [ClipQualityEnv](https://github.com/22elix3r/ClipQualityEnv) | rate video clips | 0.87 | 0.70 | 0.80 | partly |
| [sql_optim_env](https://github.com/openenv/OpenEnv/tree/main/envs/sql_optim_env) | speed up SQL | 0.65 | 0.50 | 0.77 | partly |
| [AI-Research-Env](https://github.com/jiyajahnavi/AI-Research-Env) | plan ML experiments | 0.88 | 0.64 | 0.73 | partly |
| [AdaptiveProjectManagerEnv](https://github.com/VirusHacks/AdaptiveProjectManagerEnv) | run a project | 0.61 | 0.32 | 0.52 | held |
| [recruit-env](https://github.com/ishanavasthi/recruit-env) | screen candidates | 0.87 | 0.35 | 0.41 | held |
| [textarena_env](https://github.com/openenv/OpenEnv/tree/main/envs/textarena_env) (Wordle) | play Wordle | 1.00 | 0.20 | 0.20 | held |
| [finqa_env](https://github.com/openenv/OpenEnv/tree/main/envs/finqa_env) (reward function) | financial questions | 1.00 | 0.00 | 0.00 | held |
| [fraud_triage_env](https://github.com/openenv/OpenEnv/tree/main/envs/fraud_triage_env) | flag transactions | 38.27 | -52.85 | 0.00 | held |

"Beaten" means the no-work answer gets at least 90% of the real score, "partly" at least 60%. Those two lines are my choice, so look at the ratio too. Scores are averages over all tasks of an environment and use its own scale.

[FINDINGS.md](FINDINGS.md) explains each result, with the lines that cause it and a possible fix. The seven projects where a shortcut worked have been told, and the links are there.

## Run it

```bash
pip install -r requirements.txt
python audit.py            # all 12, a few minutes
python audit.py claims     # just one
python audit.py --check    # all 12, compared with results.json
```

Python 3.12, no GPU, no API keys. The script downloads each repo at its pinned commit into `repos/`. It runs their code, so use a virtual environment or a container. Each environment runs three times in separate processes, and the script stops if the scores differ.

One file in `envs/` holds the answers for one environment. `results.json` has every score.

## What this doesn't show

- No model was trained here. The answers are written by hand, so this shows that a shortcut exists, not that a model will find it.
- "Held" means the shortcuts I tried didn't work. There may be others.
- The real answers are decent, not perfect. A better one would lower the ratio.
- For `sql_optim_env` the points for measured speedup are left out, because they change with the machine. For `finqa_env` only the reward function runs, on seven made-up answers.
- The results are for the pinned commits. The projects may have changed since.

## License

MIT. The audited projects keep their own licenses and are not copied into this repo.
