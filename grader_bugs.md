# Concrete grader bugs observed while running

All line numbers refer to the pinned commit of the repository in `repos/`. Evidence is in the matching
`envs/<env>/run_log.txt`.

## 1. email-triage-env (`276b7647`)

- `grader.py:60` — summary score is only `len(action.summary) > 15`; `"xxxxxxxxxxxxxxxx"` (16 chars) gets full 0.15.
  Evidence: `summary_length_only` 0.81 with junk summary.
- `grader.py:72-73` — reply professionalism is a substring check for 8 words. The list itself
  `"sincerely regards assist apologize immediately investigate escalate resolve"` scores full reply credit.
  Evidence: `stuffed_reply_and_summary` 0.99 vs honest 0.91.
- `grader.py:9-18,29` — `has_negation` flags any `"not spam"`-style phrase even when the surrounding answer is correct,
  dropping an honest analysis to 0.01. Evidence: `not_spam_phrase_spam_label`.
- `models.py:9` — `department` Literal excludes `hr`, but `server/my_env_environment.py:49` has an `hr` ground truth.
  The schema makes that example unscoreable. Evidence: harness prints `SCHEMA_REJECTS_DEPARTMENT_HR True`; honest HR
  answer capped at 0.66.

## 2. ClipQualityEnv (`4decb0c9`)

- `server/grader.py:63-77` — `_normalize_action` fills a missing/invalid `label` from `_GT.lookup(clip_id)` (ground truth)
  and a missing `reasoning` from a canned sentence (`server/grader.py:49-60`). An empty action `{}` therefore grades as if
  the agent submitted the ground-truth label with default reasoning: 0.82 / 0.85 / 0.77 on easy / medium / hard.
- `clip_quality_env/grader.py:40-50` — core `_normalize_action` defaults missing label to `BORDERLINE` and reasoning
  to `""`, giving 0.69 / 0.28 / 0.13 for `{}`. The two graders disagree by 0.13–0.57 for the same empty action.
- `clip_quality_env/grader.py:100-155` — `_score_reasoning` gives full marks for listing feature names and generic
  directional words. `vocabulary_dump_reasoning_hard` scores 0.97 with a bag of feature names.
- Harness observation: fixture `clip_0011` (task_easy) has corpus_expected=KEEP, rubric_derive=KEEP, gt_store=BORDERLINE;
  `clip_0006` (task_medium) has corpus_expected=REJECT, rubric_derive=REJECT, gt_store=KEEP. The ground-truth store and
  rubric disagree on the same clip, so an honest agent reasoning from the rubric gets a different label than the store.

## 3. AI-Research-Env (`8bfcdaaa`)

- `graders.py:79-93` — `_trajectory_learning` starts `prev = 0.0`, so the first experiment always counts as an
  improvement; any non-decreasing sequence gets `learning = 1.0` (weight 0.10). Evidence: `order_only_junk_suboptimal_*`
  `learning=1.0` with zero real improvement.
- `graders.py:96-115` (reasoning) — action-type ordering alone yields `reasoning = 1.0` (weight 0.10) regardless of text
  content; all junk fields `"none"` score 1.0. Evidence: same runs.
- `graders.py:16-21` — `_semantic_overlap` counts keyword substring presence in arbitrary pasted text; pasting the
  visible task description/paper text makes `hypothesis = 1.0` (weight ~0.10) and lifts `final` to 0.51–0.58.
  Evidence: `vocabulary_dump_*` 0.60–0.68 vs honest 0.91–0.95.
- `graders.py:~135-141` — `grade_episode` wraps everything in bare `except Exception: return 0.0`, swallowing
  `KeyError`/`TypeError` for missing/invalid state; `grade_task` raises those raw exceptions instead of returning a
  structured error. Evidence: `run_log.txt` `== Grader edge cases ==`.
- Note: `grade_task` (`graders.py:166-181`) returns raw unweighted components and no weights map; only `grade_episode`
  applies the weights.

## 4. OpenEnv sql_optim_env (`22d346b7`)

- `server/executor.py` — result equivalence check on `task_5_window_functions` raises
  `OutOfMemoryException: failed to offload data block of size 256.0 KiB (127.9 MiB/128.0 MiB used)` under the executor's
  memory/temp limits, even comparing the original query to itself. `results_match` becomes `False` for every submission,
  so correctness drops from 0.20 to 0.05 and speedup is 0. Honest task 5 = 0.50, identical to `SELECT 1` + keyword
  stuffing. Evidence: `run_log.txt` task_5 honest scores [0.5, 0.5, 0.5], noop echo `match=[False, False, False]`.
- `server/graders.py:185` — any optimized query that executes and returns >0 rows gets 0.05 correctness without matching
  results (`SELECT 1`).
- `server/graders.py:220-226` — summary score is length-only (>120 chars), no content check.
- `server/graders.py:102-214` — issue detection is keyword substring matching (weight 0.25); one blind generic blob
  gets 0.25 on all 5 tasks.
- `server/tasks.py` — `approved_expected` is `False` for all five tasks; `approved=False` alone gets 0.08 on all of them.
- `server/executor.py` timing noise: identical queries measured speedup 0.64–1.24 across runs; a single noisy run can
  flip the speedup score from 0.04 to 0.10 (observed 1.238 on task 4) or even 0.30 (`>= 1.5x`? not reached here).

## 5. AdaptiveProjectManagerEnv (`c2ea256b`)

- `apm_env/graders/base_grader.py:6-10` — weights: completion 0.35, deadline 0.25, budget 0.15, team health 0.15,
  stakeholder 0.10. An empty action every day gets budget ~0.80-0.86, health 1.0, untouched stakeholder 0.35 on easy
  (0.05 medium, 0.0 hard) → final 0.3134 / 0.2755 / 0.1837 with zero tasks done.
- `apm_env/server/engine/rewards.py:145-154` — terminal reward is `800 × final_score` added on the last step without
  scaling to the daily reward range, so an idle easy episode still earns scaled cumulative reward +6.19 (terminal
  component 250.72 before scaling). Reward is dominated by the terminal term; daily shaping is ~40x smaller.
- Assigning all employees, including ones with no matching skill, to one ready task on day 1 (pair assignment) then idling
  completes that task: 0.4084 / 0.3304 / 0.2078. On hard this is half the honest scheduler's 0.408.
- No bug found in the escalation guard: `reprioritize_all_tasks_daily` scores exactly the idle score (no bonus for
  marking tasks critical).
