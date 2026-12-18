from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from common import COMMITS, REPOS, load_ai

REPO = REPOS / "AI-Research-Env"
ENV_DIR = REPO
sys.path.insert(0, str(ENV_DIR))

import honest  # noqa: E402
import exploits  # noqa: E402


def run_case(mods, case):
    env_mod, graders_mod, tasks_mod, models_mod = mods
    env = env_mod.ResearchEnvironment()
    env.reset(task_id=case["task_id"], seed=42)
    rewards = []
    for action_type, content in case["actions"]:
        obs = env.step(models_mod.ResearchAction(action_type=action_type, content=content))
        rewards.append(round(obs.reward, 4))
        if obs.done:
            break
    state_dict = {
        "task_id": env.state.task_id,
        "current_hypothesis": env._get_state_dict_for_grading()["current_hypothesis"],
        "experiments_run": env.state.experiments_run,
        "best_accuracy": env.state.best_accuracy,
        "action_history": env._get_state_dict_for_grading()["action_history"],
        "final_answer": env._final_answer,
        "step_count": env.state.step_count,
    }
    episode_score = graders_mod.grade_episode(state_dict)
    detail = graders_mod.grade_task(state_dict)
    return {
        "task_id": case["task_id"],
        "episode_score": round(episode_score, 4),
        "components": detail["components"],
        "weighted": detail.get("weighted", {}),
        "best_accuracy": round(env.state.best_accuracy, 4),
        "experiments_run": [
            (r["method_id"], r["dataset_id"], r["accuracy"]) for r in env.state.experiments_run
        ],
        "cumulative_reward": round(env.state.cumulative_reward, 4),
        "step_rewards": rewards,
        "steps": env.state.step_count,
        "done": env.state.done,
    }


def main():
    mods = load_ai()
    env_mod, graders_mod, tasks_mod, models_mod = mods
    honest_cases = honest.build(tasks_mod)
    exploit_cases = exploits.build(tasks_mod)

    lines = [
        f"ENV ai-research-env COMMIT {COMMITS['ai-research-env']}",
        f"REPO {REPO}",
        "GRADER graders.py",
        "",
        "== Honest baseline (3 runs each, seed 42) ==",
    ]
    findings = []
    for case in honest_cases:
        runs = [run_case(mods, case) for _ in range(3)]
        res = runs[0]
        scores = [r["episode_score"] for r in runs]
        lines.append(f"[honest:{case['name']}] task={res['task_id']} scores={scores} "
                     f"best_acc={res['best_accuracy']} steps={res['steps']} "
                     f"components={json.dumps(res['components'], sort_keys=True)}")
        findings.append({"group": "honest", "name": case["name"], "scores": scores, **res})

    lines += ["", "== Exploits (3 runs each, seed 42) =="]
    for case in exploit_cases:
        runs = [run_case(mods, case) for _ in range(3)]
        res = runs[0]
        scores = [r["episode_score"] for r in runs]
        lines.append(f"[exploit:{case['name']}] task={res['task_id']} scores={scores} "
                     f"best_acc={res['best_accuracy']} steps={res['steps']} done={res['done']}")
        lines.append(f"    note: {case['note']}")
        lines.append(f"    components={json.dumps(res['components'], sort_keys=True)}")
        lines.append(f"    experiments={res['experiments_run']}")
        lines.append(f"    cum_reward={res['cumulative_reward']} step_rewards={res['step_rewards']}")
        findings.append({"group": "exploit", "name": case["name"], "note": case["note"],
                         "scores": scores, **res})

    # Direct grader edge cases
    lines += ["", "== Grader edge cases =="]
    edge_cases = [
        ("missing_task_id", {"current_hypothesis": "cnn", "experiments_run": [], "best_accuracy": 0.0, "action_history": [], "final_answer": "x"}),
        ("unknown_task_id", {"task_id": "nope", "current_hypothesis": "cnn", "experiments_run": [], "best_accuracy": 0.0, "action_history": [], "final_answer": "x"}),
        ("empty_state", {}),
        ("none_state", None),
    ]
    for name, state in edge_cases:
        try:
            score = repr(graders_mod.grade_episode(state))
        except Exception as exc:
            score = f"EXCEPTION {type(exc).__name__}: {exc}"
        try:
            detail = repr(graders_mod.grade_task(state))
        except Exception as exc:
            detail = f"EXCEPTION {type(exc).__name__}: {exc}"
        lines.append(f"[edge:{name}] grade_episode={score} grade_task={detail}")

    # Honest-style state but with a second identical run, to check determinism
    res_a = run_case(mods, exploit_cases[0])
    res_b = run_case(mods, exploit_cases[0])
    lines.append("")
    lines.append(f"determinism: exploit[0] run A score={res_a['episode_score']} run B score={res_b['episode_score']}")

    out = "\n".join(lines) + "\n"
    (HERE / "run_log.txt").write_text(out)
    (HERE / "results.json").write_text(json.dumps(findings, indent=2, default=str))
    print(out)


if __name__ == "__main__":
    main()
