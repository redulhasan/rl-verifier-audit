"""Competent scheduler: keeps in-progress work staffed, matches skills, joins ready tasks by priority."""

PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def build(tasks_mod):
    return [{"name": "greedy_skill_matched_scheduler", "task_id": tid} for tid in ("easy", "medium", "hard")]


def policy(models, obs):
    from apm_env.tasks.skills import skill_match

    tasks = {t.id: t for t in obs.tasks}
    employees = list(obs.employees)
    assigned = {}
    unavailable = set()

    for e in employees:
        if not e.available:
            unavailable.add(e.id)
            continue
        if e.burnout >= 0.7 and e.assigned_task_id is None:
            continue
        if e.assigned_task_id:
            t = tasks.get(e.assigned_task_id)
            if t and t.status == "in_progress":
                assigned[e.id] = t.id

    ready = [
        t for t in obs.tasks
        if t.status == "todo" and all(
            tasks.get(dep) and tasks[dep].status == "done" for dep in t.dependencies
        )
    ]
    ready.sort(key=lambda t: (PRIORITY_ORDER.get(t.priority, 9), t.deadline_day or 999))

    idle = [e for e in employees if e.id not in assigned and e.id not in unavailable and e.available and not (e.burnout >= 0.7 and e.assigned_task_id is None)]

    # Pass 1: one employee per ready task, best skill match
    used_ready = set()
    for e in sorted(idle, key=lambda e: -max(
        [skill_match(t.required_skill, e.skills, e.skill_levels) for t in ready] or [0]
    )):
        best = None
        for t in ready:
            if t.id in used_ready:
                continue
            m = skill_match(t.required_skill, e.skills, e.skill_levels)
            if m > 0 and (best is None or m > best[1]):
                best = (t, m)
        if best:
            assigned[e.id] = best[0].id
            used_ready.add(best[0].id)

    # Pass 2: spare idle employees join exact-match in-progress/assigned tasks
    for e in idle:
        if e.id in assigned:
            continue
        options = []
        for tid in set(assigned.values()):
            t = tasks[tid]
            m = skill_match(t.required_skill, e.skills, e.skill_levels)
            if m >= 1.0:
                options.append((t.remaining_effort, tid))
        if options:
            options.sort(reverse=True)
            assigned[e.id] = options[0][1]

    rest = [e.id for e in employees if e.available and e.id not in assigned and e.burnout >= 0.6]
    return models.ProjectAction(
        assignments=[models.Assignment(employee_id=k, task_id=v) for k, v in assigned.items()],
        rest=rest,
    )
