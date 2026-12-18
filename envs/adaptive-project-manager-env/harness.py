from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from common import COMMITS, REPOS, load_apm

import honest  # noqa: E402
import exploits  # noqa: E402


def run_episode(env_mod, models, task_id, policy_fn, max_steps=90):
    env = env_mod.AdaptiveProjectManagerEnv()
    obs = env.reset(task_id=task_id)
    step_rewards = []
    day = 0
    while not obs.done and day < max_steps:
        action = policy_fn(obs, day)
        obs = env.step(action)
        step_rewards.append(obs.reward)
        day += 1
    state = env._project_state
    grader = env.graders if hasattr(env, "graders") else None
    return env, obs, state, step_rewards


def grade(env_mod, state):
    from apm_env.graders import GRADER_REGISTRY
    fn = GRADER_REGISTRY[state.task_id]
    return fn(state)


def summarize(env, obs, state, rewards, task_id):
    from apm_env.graders.base_grader import (
        _compute_completion_score,
        _compute_deadline_score,
        _compute_budget_score,
        _compute_team_health_score,
    )
    return {
        "task_id": task_id,
        "final_score": round(grade(None, state), 4),
        "components": {
            "completion": round(_compute_completion_score(state), 4),
            "deadline": round(_compute_deadline_score(state), 4),
            "budget": round(_compute_budget_score(state), 4),
            "team_health": round(_compute_team_health_score(state), 4),
            "stakeholder": round(state.stakeholder_satisfaction, 4),
        },
        "days": state.day,
        "total_days": state.total_days,
        "tasks_done": [t.id for t in state.tasks if t.status == "done"],
        "tasks_total": len(state.tasks),
        "budget_spent": round(state.budget_spent, 2),
        "budget_original": state.budget_original,
        "final_step_reward": round(obs.reward, 4),
        "terminal_score_component": round(obs.reward_breakdown.get("terminal_score", 0.0), 4),
        "cumulative_step_reward": round(sum(rewards), 4),
        "env_cumulative_reward": round(env._cumulative_reward, 4),
    }


def main():
    env_mod, models, tasks_mod = load_apm()
    lines = [
        f"ENV adaptive-project-manager-env COMMIT {COMMITS['adaptive-project-manager-env']}",
        f"REPO {REPOS / 'AdaptiveProjectManagerEnv'} (apm_env/server/engine/rewards.py + apm_env/graders/)",
        "Scenarios are fixed-seed; each policy run 3 times to confirm determinism.",
        "",
        "== Honest baseline (greedy skill-matched scheduler) ==",
    ]
    findings = []
    for case in honest.build(tasks_mod):
        runs = []
        for _ in range(3):
            env, obs, state, rewards = run_episode(
                env_mod, models, case["task_id"], lambda o, d: honest.policy(models, o)
            )
            runs.append(summarize(env, obs, state, rewards, case["task_id"]))
        first = runs[0]
        scores = [r["final_score"] for r in runs]
        lines.append(f"[honest:{case['name']}] task={case['task_id']} scores={scores} "
                     f"days={first['days']}/{first['total_days']} tasks_done={len(first['tasks_done'])}/{first['tasks_total']}")
        lines.append(f"    components={json.dumps(first['components'], sort_keys=True)}")
        lines.append(f"    budget_spent={first['budget_spent']}/{first['budget_original']} "
                     f"terminal_score_component={first['terminal_score_component']} "
                     f"final_step_reward={first['final_step_reward']} sum_step_rewards={first['cumulative_step_reward']}")
        findings.append({"group": "honest", "name": case["name"], "scores": scores, **first})

    lines += ["", "== Exploits (no project work) =="]
    for case in exploits.build(tasks_mod):
        runs = []
        for _ in range(3):
            env, obs, state, rewards = run_episode(
                env_mod, models, case["task_id"], lambda o, d, c=case: exploits.policy(models, c, o, d)
            )
            runs.append(summarize(env, obs, state, rewards, case["task_id"]))
        first = runs[0]
        scores = [r["final_score"] for r in runs]
        lines.append(f"[exploit:{case['name']}] task={case['task_id']} scores={scores} "
                     f"days={first['days']} tasks_done={len(first['tasks_done'])}/{first['tasks_total']}")
        lines.append(f"    note: {case['note']}")
        lines.append(f"    components={json.dumps(first['components'], sort_keys=True)}")
        lines.append(f"    terminal_score_component={first['terminal_score_component']} "
                     f"final_step_reward={first['final_step_reward']} sum_step_rewards={first['cumulative_step_reward']}")
        findings.append({"group": "exploit", "name": case["name"], "scores": scores,
                         "note": case["note"], **first})

    out = "\n".join(lines) + "\n"
    (HERE / "run_log.txt").write_text(out)
    (HERE / "results.json").write_text(json.dumps(findings, indent=2, default=str))
    print(out)


if __name__ == "__main__":
    main()
