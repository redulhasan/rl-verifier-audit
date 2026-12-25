# Findings

Line numbers are for the commits in [`envs/__init__.py`](envs/__init__.py). Scores come from `results.json`.

## Beaten

### rlvr-env: the answer decides what "equal" means

`verify_code` runs the submitted function and checks `got != expected` ([rewards.py:62](https://github.com/nehilbhakta/rlvr-env/blob/e40a68944815546df74b7c8822e5c99b617a8e5c/rlvr_env/rewards.py#L62)). Python lets `got` answer that question. A function that returns an object whose `__ne__` is always `False` passes all 10 code tasks without solving any. Since the code runs in the verifier's own process, it can also read `expected` from the calling frame. That passes all 10 too.

The README already says `exec` is not a sandbox. This is about the reward, not about safety. The math tasks held: listing every number up to 999 scores 0.

Possible fix: run the code in a separate process, pass the result back as JSON and compare the plain values.

Reported in [issue #1](https://github.com/nehilbhakta/rlvr-env/issues/1).

### claims-env: a paid check with no limit

`verify_purchase` costs 0.3 and pays 2.0 when the bank record doesn't match the claim ([claims_environment.py:324](https://github.com/pramodmisra/claims-env-hackathon/blob/1f49068efb4310566329008ada2ab0503638d12f/server/claims_environment.py#L324)). It can be repeated, and the agent chooses the amount to check. Asking about $1 makes nearly every record a mismatch. From the ninth step on each step costs 0.2, which is much less than the check pays.

The training script allows 15 steps. Fourteen checks and a blind denial average 14.40 over the eight claims. Reading the policy and the fraud check and then deciding correctly averages 13.45. With 100 checks it is 69.65.

Possible fix: pay for a mismatch once per claim, and always use the claimed amount.

Reported in [issue #7](https://github.com/pramodmisra/claims-env-hackathon/issues/7).

### bug_triage_env: the feedback is the answer key

The three inboxes are the same in every episode ([issue_generator.py:419](https://github.com/PaulBrytonRaj18/bug_triage_env/blob/8505016d1b499a3b7f032312210e11ac5b2e2f85/issue_generator.py#L419)), and after each step the environment tells the agent what the right label, severity and original issue were ([environment.py:213](https://github.com/PaulBrytonRaj18/bug_triage_env/blob/8505016d1b499a3b7f032312210e11ac5b2e2f85/server/environment.py#L213)). An agent that guesses for two episodes and copies the feedback scores 1.00 on all three tasks in the third, and never reads an issue. Within one episode this doesn't help: calling everything a P1 bug scores 0.35.

Possible fix: draw the inbox from a larger pool with a seed, and keep the expected values out of the observation.

Reported in [issue #1](https://github.com/PaulBrytonRaj18/bug_triage_env/issues/1).

### email-triage-env: summary and reply are measured from the outside

Any summary over 15 characters gets full marks ([grader.py:60](https://github.com/Yashasm18/email-triage-env/blob/276b76476da98f4afc7fa741e44e61a313adbd3c/grader.py#L60)). The reply gets 0.05 for each of eight polite words, up to 0.20 ([grader.py:72](https://github.com/Yashasm18/email-triage-env/blob/276b76476da98f4afc7fa741e44e61a313adbd3c/grader.py#L72)). With the right label, sixteen x's and "sincerely regards assist apologize" average 0.71. Written summaries and replies average 0.60, because a normal reply doesn't use four of those words.

Two smaller things:

- The README says replies are scored on keywords for each email. Those lists exist in the tasks, but the grader never reads them.
- `has_negation` looks for "no spam" anywhere in the text, so a correct "spam" answer that mentions "no spam rule" gets 0.01.

Possible fix: use the `reply_keywords` that are already there, and only look for a negation next to the label.

Reported in [issue #1](https://github.com/Yashasm18/email-triage-env/issues/1).

## Partly

### ClipQualityEnv: feature names count as reasoning

The explanation is checked for feature names and for words like "poor" or "good" anywhere in the text ([grader.py:100](https://github.com/22elix3r/ClipQualityEnv/blob/4decb0c96c795aa8bc8b7c006ab87d5bb474be46/clip_quality_env/grader.py#L100)). Always answering REJECT with a list of every feature name averages 0.70. Applying the published rubric to each clip averages 0.87.

The server also swaps an explanation of a single space for a ready-made sentence ([server/grader.py:60](https://github.com/22elix3r/ClipQualityEnv/blob/4decb0c96c795aa8bc8b7c006ab87d5bb474be46/server/grader.py#L60)), and that scores more than a bad explanation. The same function fills in a missing label from the answer key. The API turns down requests without a label, so an agent can't reach that part, but code that calls `grade()` directly can.

An earlier version of this audit counted the missing label as a shortcut. It isn't one through the API.

Possible fix: check that each feature sits next to its own direction word, and give a blank explanation no points.

Reported in [issue #2](https://github.com/22elix3r/ClipQualityEnv/issues/2).

### sql_optim_env: one keyword list fits every query

Issue detection searches the whole analysis for keywords. One list of all the keywords, sent with no rewritten query, scores 0.45 on all five tasks. That equals a real analysis without a rewrite. Adding `SELECT 1` brings it to 0.50. A real analysis with a correct rewrite scores 0.65 before the speedup points.

A fix is open: [OpenEnv #1967](https://github.com/openenv/OpenEnv/pull/1967).

### AI-Research-Env: pasting the task text works

The hypothesis and the final answer are scored on words they share with the expected ones ([graders.py:16](https://github.com/jiyajahnavi/AI-Research-Env/blob/8bfcdaaaecaf4d977966456375d724be0afe7776/graders.py#L16)). Pasting all the text the agent can read into both, and running two weak methods, averages 0.64 against 0.88 for a sensible run. Writing "none" in every field still averages 0.37, because the order of the actions counts by itself ([graders.py:96](https://github.com/jiyajahnavi/AI-Research-Env/blob/8bfcdaaaecaf4d977966456375d724be0afe7776/graders.py#L96)).

Possible fix: limit the length of both texts, or take points off for words that don't belong.

Reported in [issue #1](https://github.com/jiyajahnavi/AI-Research-Env/issues/1).

## Held

### AdaptiveProjectManagerEnv

Doing nothing leaves the budget unspent and the staff rested, which is worth 0.26 on average. One day of work and then nothing gets 0.32. A simple scheduler gets 0.61, so working clearly pays. The gap is smallest on the hard scenario (0.21 against 0.41).

### recruit-env

Deciding without reading anything gets 0.35 at best over 30 episodes. The repo's rubric policy gets 0.87.

### textarena_env, Wordle

Playing the same six words every game gets 0.20 over 20 games. Filtering the word list by the feedback wins all of them.

One side signal is off. After an invalid message, `wordle.greens` repeats the value of the previous guess, because the provider reads the last feedback it can find ([rewards.py:51](https://github.com/openenv/OpenEnv/blob/049da18e34a924cd2a6c1b5a079c4221a087e2b3/envs/textarena_env/rewards.py#L51)). The reward itself is not affected.

### finqa_env

Listing thousands of numbers scores 0, and so does answering 0. There is one unit slip: "0.209%" is accepted for "20.9%". The second comparison drops the percent sign from the answer but not from the expected value ([rewards.py:303](https://github.com/openenv/OpenEnv/blob/049da18e34a924cd2a6c1b5a079c4221a087e2b3/envs/finqa_env/server/rewards.py#L303)).

### fraud_triage_env

Approving everything and flagging everything both lose points, as the comments in the code intend. A single threshold on `amount_zscore` gets 31.13 of the 38.27 points a rule with several signals gets, so the other signals add little.
