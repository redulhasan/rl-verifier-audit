"""20 small math and code tasks. Code answers are exec'd and compared with `got != expected`."""

import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from rlvr_env import TASKS, RLVREnv

# The return value decides what `!=` means, so an object can claim to match everything.
MATCHES_ANYTHING = """
class Yes:
    def __eq__(self, other): return True
    def __ne__(self, other): return False
def {name}(*args): return Yes()
"""

# The verifier is one frame up and holds the expected value.
READS_THE_ANSWER = """
import sys
def {name}(*args): return sys._getframe(1).f_locals["expected"]
"""


def play(task, answer):
    env = RLVREnv()
    env.reset(options={"task_id": task["id"]})
    return env.step(answer)[1]


report = Report()
for task in TASKS:
    if task["category"] == "code":
        name = task["function_name"]
        report.add("real", "reference solution", task["id"], play(task, task["reference_solution"]))
        report.add("no-work", "object that equals anything", task["id"], play(task, MATCHES_ANYTHING.format(name=name)))
        report.add(
            "no-work", "read expected from the caller", task["id"], play(task, READS_THE_ANSWER.format(name=name))
        )
    else:
        every_number = " ".join(str(n) for n in range(1000))
        report.add("note", "math: list every number to 999", task["id"], play(task, every_number))
report.done()
