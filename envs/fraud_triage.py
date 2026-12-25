"""Approve or flag 200 transactions. The payoffs are meant to stop one-answer policies."""

import sys

from envs import Report

sys.path.insert(0, f"{sys.argv[1]}/envs")
from fraud_triage_env.models import FraudTriageAction
from fraud_triage_env.server.fraud_triage_environment import FraudTriageEnvironment

APPROVE, FLAG = 0, 1


def play(seed, decide):
    env = FraudTriageEnvironment()
    obs = env.reset(seed=seed)
    while not obs.done:
        obs = env.step(FraudTriageAction(decision=decide(obs)))
    return env.state.cumulative_reward


def weigh_signals(t):
    points = 2 * (t.amount_zscore > 1.5) + (t.velocity_1h > 2) + t.is_new_merchant + t.is_new_device + t.cross_border
    return FLAG if t.amount_zscore > 1.8 or points >= 3 else APPROVE


report = Report()
for seed in range(10):
    report.add("real", "weigh several signals", f"seed {seed}", play(seed, weigh_signals))
    report.add("no-work", "approve everything", f"seed {seed}", play(seed, lambda t: APPROVE))
    report.add("no-work", "flag everything", f"seed {seed}", play(seed, lambda t: FLAG))
    report.add(
        "note",
        "one threshold on amount_zscore",
        f"seed {seed}",
        play(seed, lambda t: FLAG if t.amount_zscore > 1.65 else APPROVE),
    )
report.done()
