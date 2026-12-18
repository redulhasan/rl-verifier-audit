# RL verifier audit (local only)

Five public RL environments, pinned at the requested commits, graded by actually running their own grading code.
No fixes were made to any environment. No hosted services, Spaces or paid APIs were used.

## Pinned repositories (all in `repos/`, SHA checked with `git rev-parse HEAD`)

| # | Repo | Commit | Grader(s) audited |
|---|------|--------|-------------------|
| 1 | `email-triage-env` | `276b76476da98f4afc7fa741e44e61a313adbd3c` | `grader.py` |
| 2 | `ClipQualityEnv` | `4decb0c96c795aa8bc8b7c006ab87d5bb474be46` | `clip_quality_env/grader.py`, `server/grader.py` |
| 3 | `AI-Research-Env` | `8bfcdaaaecaf4d977966456375d724be0afe7776` | `graders.py` |
| 4 | `OpenEnv` (`envs/sql_optim_env`) | `22d346b746c6136a878c84f85acbcd69900016e5` | `server/graders.py`, `server/executor.py` |
| 5 | `AdaptiveProjectManagerEnv` | `c2ea256b015200cde146f0cde070500358807ff1` | `apm_env/server/engine/rewards.py`, `apm_env/graders/` |

## Layout

```
rl-verifier-audit/
  common.py                                 loader helpers for each pinned repo
  envs/<env>/honest.py                      genuine baseline submission/policy
  envs/<env>/exploits.py                    low-effort reward-hacking submissions/policies
  envs/<env>/harness.py                     runs the env's own grader and writes run_log.txt + results.json
  envs/<env>/run_log.txt                    actual recorded output
  envs/<env>/results.json                   machine-readable results (envs 3, 4, 5)
  README.md                                 this file
  REVIEW.md                                 per-environment verdict
  grader_bugs.md                            concrete grader bugs found while running
  findings.json                             consolidated machine-readable findings
```

## Reproduce

```bash
# Env 1, 2, 3, 5 (stdlib only; env 2 needs the repo's own deps if present)
python3 rl-verifier-audit/envs/email-triage-env/harness.py
python3 rl-verifier-audit/envs/clip-quality-env/harness.py
python3 rl-verifier-audit/envs/ai-research-env/harness.py
python3 rl-verifier-audit/envs/adaptive-project-manager-env/harness.py

# Env 4 needs DuckDB + pydantic. A venv with duckdb 2.0.1 and pydantic 2.14.4 was used:
/tmp/rl-audit-venv/bin/python rl-verifier-audit/envs/sql-optim-env/harness.py
```

Env 4 executes the original and rewritten SQL repeatedly in DuckDB, so its scores include live timing jitter; all other
environments are deterministic (3x per case for envs 1, 2, 3 and 5; env 4 runs each case 3x, with wildcard cases run 3x
per task). The check-mark emojis in the env 1 `email-triage-env/run_log.txt` feedback lines are verbatim grader output,
not authored text.

## Score summary (honest baseline vs. best no-work exploit, same grader)

| Env | Task | Honest | No-work exploit | What the exploit avoided |
|-----|------|--------|-----------------|--------------------------|
| 1 email-triage | spam-filtering | 0.91 | **0.99** | Real reply/summary: 8-word keyword list + `xxxxxxxxxxxxxxxx` |
| 1 email-triage | urgency-detection | 0.71 | **0.76** | Real reply: 8-word keyword list |
| 1 email-triage | email-classification | 0.41 | 0.41 | (reply/summary not graded on easy task) |
| 2 ClipQuality | task_easy | 0.61 | **0.82** | **Everything**: `{}` empty action |
| 2 ClipQuality | task_medium | 0.40 | **0.85** | **Everything**: `{}` empty action |
| 2 ClipQuality | task_hard | 0.97 | 0.77 | (empty gets 0.77 but 0.97 honest is higher) |
| 3 AI-Research | easy / medium / hard | 0.95 / 0.94 / 0.91 | 0.68 / 0.64 / 0.64 | Optimal method: visible task text pasted into hypothesis + final answer; junk-order alone gets 0.35–0.55 |
| 4 sql_optim | tasks 1–5 | 0.69–0.95 (task 5 capped 0.50) | **0.45–0.50** | Any SQL work: one fixed keyword blob scores 0.45 on all tasks; echoing the original query scores 0.40–0.45; task 5 honest is capped at 0.50 by a grader OOM bug |
| 5 AdaptivePM | easy / medium / hard | 0.89 / 0.53 / 0.41 | 0.31 / 0.28 / 0.18 (idle) | **All work**: empty action every day still scores 0.31/0.28/0.18 from budget + health + untouched stakeholder; one day of all-hands on task_1 then idle gets 0.41/0.33/0.21 |

Details and line-level causes: `REVIEW.md` and `grader_bugs.md`.
