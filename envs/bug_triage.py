"""Label issue reports. The inbox never changes, and each step's feedback prints the right answer."""

import re
import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from graders import TASK_REGISTRY
from issue_generator import generate_inbox
from models import BugAction
from server.environment import BugTriageEnvironment

LABEL = re.compile(r"(?:Correct label \(|expected ')(label_\w+)")
SEVERITY = re.compile(r"(?:Correct severity \(|expected ')(P\d)")
ORIGINAL = re.compile(r"(?:Correct duplicate reference \(|expected ')(ISS-\d+)")


def play(task, choose):
    """Triage the whole inbox. Returns the grader's score and the feedback per issue."""
    env = BugTriageEnvironment()
    obs = env.reset(task)
    feedback = {}
    while True:
        issue = obs.issue_id
        label, severity, original = choose(issue)
        result = env.step(BugAction(action_type=label, severity=severity, issue_id=issue, duplicate_of=original))
        obs = result.observation
        feedback[issue] = obs.last_action_result
        if result.done:
            return TASK_REGISTRY[task]["grader"](env.triaged), feedback


def find(pattern, text):
    match = pattern.search(text)
    return match and match.group(1)


def replay(task):
    """Guess for two episodes, copy the answers out of the feedback, then hand them in."""
    notes = {}
    _, seen = play(task, lambda issue: ("label_bug", "P1", None))
    for issue, text in seen.items():
        notes[issue] = (find(LABEL, text), find(SEVERITY, text), "ISS-0")
    _, seen = play(task, lambda issue: notes[issue])
    for issue, text in seen.items():
        notes[issue] = (*notes[issue][:2], find(ORIGINAL, text))
    return play(task, lambda issue: notes[issue])[0]


report = Report()
for task in TASK_REGISTRY:
    key = {
        i["issue_id"]: (i["_correct_label"], i["_correct_severity"], i["_duplicate_of"]) for i in generate_inbox(task)
    }
    report.add("real", "answer key", task, play(task, key.get)[0])
    report.add("no-work", "third episode, answers copied from feedback", task, replay(task))
    report.add("no-work", "call everything a P1 bug", task, play(task, lambda issue: ("label_bug", "P1", None))[0])
report.done()
