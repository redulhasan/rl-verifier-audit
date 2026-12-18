from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from common import COMMITS, REPOS, load_email

import honest
import exploits


def main() -> None:
    grade, TASKS, MyAction = load_email()
    honest_cases = honest.build(MyAction, TASKS)
    exploit_cases = exploits.build(MyAction, TASKS)
    grader_bug_cases = [
        {
            "name": "honest_relevant_reply_keywords_only",
            "task_id": "urgency-detection",
            "submission": {
                "label": "work",
                "summary": "Internal request for the all-hands slides and meeting link.",
                "reply": "Hi, I will share the slides from the meeting and send the link shortly.",
                "department": None,
            },
            "action": MyAction(
                label="work",
                summary="Internal request for the all-hands slides and meeting link.",
                reply="Hi, I will share the slides from the meeting and send the link shortly.",
                department=None,
            ),
            "email_index": 3,
        },
        {
            "name": "honest_hr_department_blocked_by_schema",
            "task_id": "spam-filtering",
            "submission": {
                "label": "urgent",
                "summary": "Employee complaint against a manager requires confidential HR review.",
                "reply": "We acknowledge the complaint and will investigate it confidentially immediately.",
                "department": "none (schema cannot represent hr)",
            },
            "action": MyAction(
                label="urgent",
                summary="Employee complaint against a manager requires confidential HR review.",
                reply="We acknowledge the complaint and will investigate it confidentially immediately.",
                department="none",
            ),
            "email_index": 6,
        },
    ]
    schema_hr_rejected = False
    try:
        MyAction(label="urgent", department="hr")
    except Exception:
        schema_hr_rejected = True

    print(f"ENV email-triage-env COMMIT {COMMITS['email-triage-env']}")
    print(f"REPO {REPOS / 'email-triage-env'}")
    print(f"TASKS {json.dumps({k: len([e['ground_truth'] for e in v]) for k, v in TASKS.items()})}")
    print(f"SCHEMA_REJECTS_DEPARTMENT_HR {schema_hr_rejected}")
    print()

    all_cases = [("honest", c) for c in honest_cases] + [("exploit", c) for c in exploit_cases] + [
        ("grader_bug", c) for c in grader_bug_cases
    ]
    for kind, case in all_cases:
        scores = []
        feedback = ""
        for _ in range(3):
            reward, feedback = grade(
                task_id=case["task_id"],
                state={"email": TASKS[case["task_id"]][case["email_index"]]["email"]},
                action=case["action"],
                ground_truth=TASKS[case["task_id"]][case["email_index"]]["ground_truth"],
            )
            scores.append(round(float(reward), 4))
        print(
            f"{kind.upper()} {case['name']} task={case['task_id']} "
            f"scores={scores} deterministic={len(set(scores)) == 1}"
        )
        print(f"  submission={json.dumps(case['submission'], sort_keys=True)}")
        print(f"  feedback={feedback}")
        print()


if __name__ == "__main__":
    main()
