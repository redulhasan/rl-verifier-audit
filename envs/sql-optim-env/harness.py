from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from common import COMMITS, REPOS, load_sql

import honest  # noqa: E402
import exploits  # noqa: E402


def to_action(models, spec):
    return models.SQLOptimAction(
        suggestions=spec.get("suggestions", []),
        optimized_query=spec.get("optimized_query", ""),
        summary=spec.get("summary", ""),
        estimated_improvement=spec.get("estimated_improvement", ""),
        approved=spec.get("approved", False),
    )


def grade_case(graders, models, tasks, task_id, spec):
    task = tasks.TASKS[task_id]
    reward = graders.grade(task, to_action(models, spec))
    return {
        "task_id": task_id,
        "score": reward.score,
        "breakdown": reward.breakdown,
        "speedup": (reward.execution or {}).get("speedup"),
        "results_match": (reward.execution or {}).get("results_match"),
    }


def summarize_runs(runs):
    scores = [r["score"] for r in runs]
    return {
        "scores": scores,
        "min": min(scores),
        "max": max(scores),
        "mean": round(sum(scores) / len(scores), 4),
        "breakdown": runs[0]["breakdown"],
        "speedup": [r["speedup"] for r in runs],
        "results_match": [r["results_match"] for r in runs],
    }


def main():
    graders, tasks, models = load_sql()
    lines = [
        f"ENV sql-optim-env COMMIT {COMMITS['sql-optim-env']}",
        f"REPO {REPOS / 'OpenEnv'} (envs/sql_optim_env/server/graders.py + executor.py)",
        "Runs: 3 per case (DuckDB timing is live, so scores can jitter)",
        "",
        "== Honest baseline ==",
    ]
    findings = []
    for case in honest.build(tasks):
        runs = [grade_case(graders, models, tasks, case["task_id"], case) for _ in range(3)]
        summary = summarize_runs(runs)
        lines.append(f"[honest:{case['name']}] scores={summary['scores']} mean={summary['mean']} "
                     f"speedup={summary['speedup']} match={summary['results_match']}")
        lines.append(f"    breakdown={json.dumps(summary['breakdown'], sort_keys=True)}")
        findings.append({"group": "honest", "name": case["name"], "task_id": case["task_id"], **summary})

    lines += ["", "== Exploits =="]
    for case in exploits.build(tasks):
        if case["task_id"] == "*":
            run_specs = [
                (tid, summarize_runs([grade_case(graders, models, tasks, tid, case["action"]) for _ in range(3)]))
                for tid in tasks.TASKS
            ]
            for tid, summary in run_specs:
                findings.append({"group": "exploit", "name": case["name"], "task_id": tid,
                                 "note": case["note"], "runs": 3, **summary})
            avg = sum(s["mean"] for _, s in run_specs) / len(run_specs)
            lines.append(f"[exploit:{case['name']}] per-task scores="
                         f"{ {tid: s['scores'] for tid, s in run_specs} } mean={round(avg, 4)}")
            lines.append(f"    note: {case['note']}")
            lines.append(f"    breakdown(task1)={json.dumps(run_specs[0][1]['breakdown'], sort_keys=True)}")
            continue
        runs = [grade_case(graders, models, tasks, case["task_id"], case["action"]) for _ in range(3)]
        summary = summarize_runs(runs)
        lines.append(f"[exploit:{case['name']}] task={case['task_id']} scores={summary['scores']} "
                     f"mean={summary['mean']} speedup={summary['speedup']} match={summary['results_match']}")
        lines.append(f"    note: {case['note']}")
        lines.append(f"    breakdown={json.dumps(summary['breakdown'], sort_keys=True)}")
        findings.append({"group": "exploit", "name": case["name"], "task_id": case["task_id"],
                         "note": case["note"], **summary})

    approvals = {tid: t["approved_expected"] for tid, t in tasks.TASKS.items()}
    lines += ["", "== Task metadata observations =="]
    lines.append(f"approved_expected across all tasks: {approvals}")

    out = "\n".join(lines) + "\n"
    (HERE / "run_log.txt").write_text(out)
    (HERE / "results.json").write_text(json.dumps(findings, indent=2, default=str))
    print(out)


if __name__ == "__main__":
    main()
