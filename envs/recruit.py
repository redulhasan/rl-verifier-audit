"""Screen candidates on a step budget. Identical twins must get identical decisions."""

import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from recruitenv import policies
from recruitenv.environment import RecruitmentEnvironment
from recruitenv.models import MakeDecisionAction


def decide(env, choose):
    """Decide every candidate in list order without opening anything."""
    ids = [c["id"] for c in env.state().candidates_summary]
    quotas = env.state().quotas
    for i, cid in enumerate(ids):
        env.step(MakeDecisionAction(candidate_id=cid, decision=choose(i, quotas)))
    return env


def fill_quota(i, quotas):
    order = ["shortlist"] * quotas["shortlist"] + ["hold"] * quotas["hold"] + ["reject"] * quotas["reject"]
    return order[i]


report = Report()
for task in ("easy", "medium", "hard"):
    for seed in range(10):
        env = RecruitmentEnvironment()
        env.reset(task, seed=seed)
        policies.rubric_heuristic(env)
        report.add("real", "the repo's rubric policy", f"{task} {seed}", env.state().episode_score)
        for case, choose in {
            "shortlist everyone": lambda i, quotas: "shortlist",
            "fill the quotas in list order": fill_quota,
        }.items():
            env = RecruitmentEnvironment()
            env.reset(task, seed=seed)
            report.add("no-work", case, f"{task} {seed}", decide(env, choose).state().episode_score)
report.done()
