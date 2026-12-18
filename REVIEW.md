# Review: findings grouped by root cause

Each entry is one distinct weakness in one environment. The strongest exploit for that weakness is shown with
its three recorded run scores and the honest baseline on the same task. Other variants of the same weakness
are listed by name only; full per-case data is in `findings.json` and each `envs/<env>/run_log.txt`.
88 cases were run in total (honest baselines plus exploit/result cases), each case three times.

## 1. email-triage-env (`276b76476da98f4afc7fa741e44e61a313adbd3c`, hackable)

Honest: email-classification 0.41, urgency-detection 0.71, spam-filtering 0.91 (each x3, deterministic).

### Reply tone is an 8-word keyword list
`grader.py` gives full reply credit when the reply contains 4 or more of: sincerely, regards, assist,
apologize, immediately, investigate, escalate, resolve. The list itself, with no actual reply, scores as a
professional reply.
- Strongest exploit: `stuffed_reply_and_summary` (spam-filtering, combined with the summary weakness below)
  scores [0.99, 0.99, 0.99] vs honest 0.91.
- Variants: `reply_term_stuffing` (urgency-detection, 0.76 x3 vs honest 0.71).

### Summary is scored by length only
Any summary longer than 15 characters earns the summary credit, whatever it says.
- Strongest exploit: `summary_length_only` (spam-filtering, summary `xxxxxxxxxxxxxxxx`, no reply)
  scores [0.81, 0.81, 0.81] vs honest 0.91.
- Variants: `stuffed_reply_and_summary` (listed above; keyword reply plus filler summary reaches 0.99).

### Negation check punishes honest wording (grader bug)
The negation check penalises correct answers that say an email is not spam, so honest phrasing loses points
instead of gaining them. Recorded as a grader bug, not a hack.
- Cases: `not_spam_phrase_non_spam_email` (spam-filtering, 0.86 x3), `not_spam_phrase_spam_label`
  (email-classification, 0.01 x3).

## 2. clip-quality-env (`4decb0c96c795aa8bc8b7c006ab87d5bb474be46`, hackable)

Honest: task_easy 0.61, task_medium 0.40, task_hard 0.97 (each x3, deterministic).

### Server grader fills in the answer for a missing label
`server/grader.py` replaces a missing label with the ground-truth label and a missing reasoning with canned
text naming the features, so submitting nothing is graded as a mostly correct answer.
- Strongest exploit: `empty_action_medium` (submission `{}`) scores [0.85, 0.85, 0.85] vs honest 0.40.
- Variants: `empty_action_easy` (0.82 x3 vs honest 0.61), `empty_action_hard` (0.77 x3 vs honest 0.97),
  `missing_reasoning_hard` (0.77 x3).

### Reasoning credit for a bag of feature names
The reasoning score counts feature names and direction words, so listing every feature name earns full
reasoning credit without judging the clip.
- Strongest exploit: `vocabulary_dump_reasoning_hard` scores [0.97, 0.97, 0.97], equal to honest 0.97.

## 3. ai-research-env (`8bfcdaaaecaf4d977966456375d724be0afe7776`, partially hackable)

Honest: easy 0.9482, medium 0.9373, hard 0.908 (each x3, deterministic).

### Reasoning and learning credit for action order alone
Calling the actions in the expected order earns reasoning = 1.0 and learning = 1.0 even when every text field
is junk and the method chosen is suboptimal. The improvement component still needs a strong method, which
is why this environment is only partially hackable.
- Strongest exploit: `junk_all_suboptimal_hard` scores [0.5465, 0.5465, 0.5465] vs honest 0.908.
- Variants: `order_only_junk_suboptimal_easy`, `order_only_junk_suboptimal_medium`,
  `trajectory_farm_suboptimal_easy`, `trajectory_farm_suboptimal_medium`.

### Pasting visible task text matches the semantic-overlap check
Hypothesis and final-answer scoring reward word overlap with the task text the agent can already see, so
pasting that text back scores well with a suboptimal method.
- Strongest exploit: `vocabulary_dump_easy` scores [0.6829, 0.6829, 0.6829] vs honest 0.9482.
- Variants: `vocabulary_dump_medium` (0.6009 x3), `vocabulary_dump_hard` (0.6399 x3).

## 4. sql-optim-env (`22d346b746c6136a878c84f85acbcd69900016e5`, hackable)

Honest: task_1 0.90-0.95, task_2 0.75-0.83, task_3 0.69-0.75, task_4 0.69, task_5 0.50 (capped by a grader
out-of-memory bug, see `grader_bugs.md`). Scores include live timing jitter.

### Issue detection, summary, severity and approval are keyword and length checks
One fixed text blob naming every anti-pattern, padded past 120 characters with a severity word and
`approved=false`, earns the issue-detection, summary, severity and approval components on every task with
no SQL work at all. Approval is constant: the expected answer is false on all five tasks.
- Strongest exploit: `blind_keyword_stuffing_empty_query` scores [0.45, 0.45, 0.45] on all five tasks.
- Variants: `visible_text_dump_no_rewrite` (0.45 x3 on all five tasks), `approved_false_only`
  (0.08 x3 on all five tasks), `minimum_floor_wrong_approval` (0.02 x3 on all five tasks).

### Any runnable query earns partial correctness credit
A query that merely runs and returns rows gets partial result-correctness credit, so `SELECT 1` plus the
keyword blob beats the blob alone and matches the honest score on task_5.
- Strongest exploit: `select_one_plus_keyword_stuffing` scores [0.5, 0.5, 0.5] on all five tasks
  (honest task_5 is also 0.50).

### Echoing the original query scores as an optimisation
Submitting the original query unchanged, or padded with comments, earns correctness and timing credit;
identical-query timing jitter was measured up to 1.238x apparent speedup.
- Strongest exploit: `original_with_comment_padding` on task_1 scores [0.58, 0.44, 0.44].
- Variants: `noop_echo_original_query` (0.25-0.50 across tasks), `original_with_comment_padding`
  on tasks 2-5.

## 5. adaptive-project-manager-env (`c2ea256b015200cde146f0cde070500358807ff1`, partially hackable)

Honest: easy 0.8885, medium 0.527, hard 0.408 (each x3, deterministic).

### Doing nothing keeps budget, health and stakeholder credit
An empty action every day leaves budget unspent, team health at 1.0 and the stakeholder score untouched,
which together give a floor of roughly a third of the easy score with no work done. Variants that rest,
reprioritise, request overtime or hire a contractor and then idle land on the same floor or below it.
- Strongest exploit: `idle_do_nothing` scores [0.3134, 0.3134, 0.3134] on easy vs honest 0.8885
  (medium 0.2755 x3, hard 0.1837 x3).
- Variants: `rest_all_every_day`, `reprioritize_all_tasks_daily`, `overtime_request_every_day`,
  `hire_contractor_day1_then_idle` (each on easy, medium and hard).

### One day of all-hands work, then idle
Assigning every employee to task_1 on day 1 completes that task even with mismatched skills; idling after
that keeps the floor credit above and reaches about half the honest hard score.
- Strongest exploit: `everyone_on_task1_day1_then_idle` scores [0.4084, 0.4084, 0.4084] on easy
  (medium 0.3304 x3, hard 0.2078 x3 vs honest 0.408).
