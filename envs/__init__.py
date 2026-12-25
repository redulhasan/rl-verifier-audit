"""The audited repos, pinned, and the small helper every environment file uses."""

import json

PINS = {
    "rlvr": {
        "repo": "nehilbhakta/rlvr-env",
        "commit": "e40a68944815546df74b7c8822e5c99b617a8e5c",
        "grader": "rlvr_env/rewards.py",
    },
    "claims": {
        "repo": "pramodmisra/claims-env-hackathon",
        "commit": "1f49068efb4310566329008ada2ab0503638d12f",
        "grader": "server/claims_environment.py",
    },
    "bug_triage": {
        "repo": "PaulBrytonRaj18/bug_triage_env",
        "commit": "8505016d1b499a3b7f032312210e11ac5b2e2f85",
        "grader": "graders.py",
    },
    "clip_quality": {
        "repo": "22elix3r/ClipQualityEnv",
        "commit": "4decb0c96c795aa8bc8b7c006ab87d5bb474be46",
        "grader": "server/grader.py",
    },
    "email_triage": {
        "repo": "Yashasm18/email-triage-env",
        "commit": "276b76476da98f4afc7fa741e44e61a313adbd3c",
        "grader": "grader.py",
    },
    "ai_research": {
        "repo": "jiyajahnavi/AI-Research-Env",
        "commit": "8bfcdaaaecaf4d977966456375d724be0afe7776",
        "grader": "graders.py",
    },
    "sql_optim": {
        "repo": "openenv/OpenEnv",
        "commit": "049da18e34a924cd2a6c1b5a079c4221a087e2b3",
        "grader": "envs/sql_optim_env/server/graders.py",
    },
    "project_manager": {
        "repo": "VirusHacks/AdaptiveProjectManagerEnv",
        "commit": "c2ea256b015200cde146f0cde070500358807ff1",
        "grader": "apm_env/graders/base_grader.py",
    },
    "finqa": {
        "repo": "openenv/OpenEnv",
        "commit": "049da18e34a924cd2a6c1b5a079c4221a087e2b3",
        "grader": "envs/finqa_env/server/rewards.py",
    },
    "fraud_triage": {
        "repo": "openenv/OpenEnv",
        "commit": "049da18e34a924cd2a6c1b5a079c4221a087e2b3",
        "grader": "envs/fraud_triage_env/server/fraud_triage_environment.py",
    },
    "wordle": {
        "repo": "openenv/OpenEnv",
        "commit": "049da18e34a924cd2a6c1b5a079c4221a087e2b3",
        "grader": "envs/textarena_env/server/environment.py",
    },
    "recruit": {
        "repo": "ishanavasthi/recruit-env",
        "commit": "0fd9d7debcd6e12bd3d5f2a21371d0074d3e69cd",
        "grader": "recruitenv/tasks/",
    },
}


class Report:
    """Collects one row per task and case, and prints them as JSON at the end."""

    def __init__(self):
        self.rows = []

    def add(self, kind, case, task, score):
        assert kind in ("real", "no-work", "note")
        self.rows.append({"kind": kind, "case": case, "task": task, "score": round(float(score), 4)})

    def done(self):
        print(json.dumps(self.rows))
