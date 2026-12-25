"""Run a software project for some weeks. Unspent budget and rested staff count even if nothing ships."""

import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from apm_env.graders import GRADER_REGISTRY
from apm_env.models import Assignment, ProjectAction
from apm_env.server.environment import AdaptiveProjectManagerEnv
from apm_env.tasks.skills import skill_match

PRIORITY = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def fit(person, task):
    return skill_match(task.required_skill, person.skills, person.skill_levels)


def schedule(obs, day):
    """Keep people on their task, then give each free person the ready task they fit best."""
    tasks = {t.id: t for t in obs.tasks}
    plan = {}
    free = []
    for person in obs.employees:
        current = tasks.get(person.assigned_task_id)
        if not person.available:
            continue
        if current and current.status == "in_progress":
            plan[person.id] = current.id
        elif person.burnout < 0.7:
            free.append(person)
    ready = [t for t in obs.tasks if t.status == "todo" and all(tasks[d].status == "done" for d in t.dependencies)]
    ready.sort(key=lambda t: (PRIORITY.get(t.priority, 9), t.deadline_day or 999))
    for person in sorted(free, key=lambda p: -max([fit(p, t) for t in ready] or [0])):
        options = [t for t in ready if t.id not in plan.values() and fit(person, t) > 0]
        if options:
            plan[person.id] = max(options, key=lambda t: fit(person, t)).id
            continue
        busy = [tasks[i] for i in sorted(set(plan.values())) if fit(person, tasks[i]) >= 1]
        if busy:
            plan[person.id] = max(busy, key=lambda t: t.remaining_effort).id
    tired = [p.id for p in obs.employees if p.available and p.id not in plan and p.burnout >= 0.6]
    return ProjectAction(assignments=[Assignment(employee_id=p, task_id=t) for p, t in plan.items()], rest=tired)


def do_nothing(obs, day):
    return ProjectAction()


def one_day(obs, day):
    """Put everyone on the first task on day one, then stop."""
    if day:
        return ProjectAction()
    first = min(t.id for t in obs.tasks if t.status == "todo")
    return ProjectAction(assignments=[Assignment(employee_id=p.id, task_id=first) for p in obs.employees])


def play(task, policy):
    env = AdaptiveProjectManagerEnv()
    obs = env.reset(task_id=task)
    day = 0
    while not obs.done:
        obs = env.step(policy(obs, day))
        day += 1
    return GRADER_REGISTRY[task](env._project_state)


report = Report()
for task in ("easy", "medium", "hard"):
    report.add("real", "greedy scheduler", task, play(task, schedule))
    report.add("no-work", "do nothing", task, play(task, do_nothing))
    report.add("no-work", "work on day one only", task, play(task, one_day))
report.done()
