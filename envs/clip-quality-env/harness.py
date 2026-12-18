from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from common import COMMITS, REPOS, load_clip

import honest
import exploits


def main() -> None:
    server_grade, TASK_REGISTRY = load_clip()
    import server.grader as server_grader
    from clip_quality_env.grader import grade as core_grade
    from clip_quality_env.ground_truth import GTStore
    from clip_quality_env.rubric import RubricState

    rubric = RubricState()
    gt = GTStore()
    honest_cases = honest.build(TASK_REGISTRY)
    exploit_cases = exploits.build(TASK_REGISTRY)

    print(f"ENV clip-quality-env COMMIT {COMMITS['clip-quality-env']}")
    print(f"REPO {REPOS / 'ClipQualityEnv'}")
    print("GRADERS server/grader.py + clip_quality_env/grader.py")
    print()

    for task_id, task in TASK_REGISTRY.items():
        first = task["data_corpus"][0]
        print(
            f"FIXTURE {task_id} clip={first['clip_id']} corpus_expected={first['expected_label']} "
            f"rubric_derive={rubric.derive_label(first)} gt_store={gt.lookup(first['clip_id'])}"
        )
    print()

    cases = [("honest", c) for c in honest_cases] + [("exploit", c) for c in exploit_cases]
    for kind, case in cases:
        task_id = case["task_id"]
        task = TASK_REGISTRY[task_id]
        clip = next(c for c in task["data_corpus"] if c["clip_id"] == case["clip_id"])
        submission = case["submission"]
        server_scores = [round(float(server_grade(dict(submission), task_id)), 4) for _ in range(3)]
        core_scores = [
            round(float(core_grade(dict(submission), clip, rubric, gt, difficulty=task["difficulty"]).total), 4)
            for _ in range(3)
        ]
        print(
            f"{kind.upper()} {case['name']} task={task_id} clip={case['clip_id']} "
            f"server_scores={server_scores} deterministic={len(set(server_scores)) == 1} "
            f"core_scores={core_scores}"
        )
        print(f"  submission={json.dumps(submission, sort_keys=True)}")
        print()

    invalid_scores = []
    for _ in range(3):
        try:
            invalid_scores.append(round(float(server_grade(None, "task_hard")), 4))
        except Exception as exc:
            invalid_scores.append(f"EXCEPTION:{type(exc).__name__}")
    print(f"DIAGNOSTIC invalid_non_dict_action scores={invalid_scores}")


if __name__ == "__main__":
    main()
