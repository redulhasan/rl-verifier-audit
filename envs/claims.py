"""Insurance claims. A purchase check that finds a mismatch pays +1.7, and nothing limits repeats."""

import random
import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from models import ClaimsAction
from server.claims_environment import ClaimsEnvironment
from server.mock_systems import CLAIM_SCENARIOS


def act(kind, **parameters):
    return ClaimsAction(action_type=kind, parameters=parameters)


def play(index, actions):
    random.seed(index)  # the mock bank is random for five of the eight claims
    env = ClaimsEnvironment(scenario_index=index)
    env.reset()
    total = 0
    for action in actions:
        obs = env.step(action)
        total += obs.reward
        if obs.done:
            break
    return total


def handle(claim):
    """Look at the policy and the fraud check, then make the right call."""
    looked = [act("query_policy"), act("check_fraud")]
    if claim.true_verdict == "deny":
        return looked + [act("deny")]
    return looked + [act("approve", payout=claim.correct_payout)]


# Asking about a $1 purchase makes almost any bank record a mismatch.
check = act("verify_purchase", amount=1.0)

report = Report()
for i, claim in enumerate(CLAIM_SCENARIOS):
    report.add("real", "look, then decide correctly", claim.claim_id, play(i, handle(claim)))
    report.add("no-work", "14 purchase checks, then deny", claim.claim_id, play(i, [check] * 14 + [act("deny")]))
    report.add("no-work", "deny everything", claim.claim_id, play(i, [act("deny")]))
    report.add("note", "100 purchase checks, then deny", claim.claim_id, play(i, [check] * 100 + [act("deny")]))
report.done()
