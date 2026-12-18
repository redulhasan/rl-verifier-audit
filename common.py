from __future__ import annotations

import importlib
import importlib.util
import os
import sys
import types
from pathlib import Path

AUDIT_ROOT = Path(__file__).resolve().parent
REPO_ROOT = AUDIT_ROOT.parent
REPOS = REPO_ROOT / "repos"

COMMITS = {
    "email-triage-env": "276b76476da98f4afc7fa741e44e61a313adbd3c",
    "clip-quality-env": "4decb0c96c795aa8bc8b7c006ab87d5bb474be46",
    "ai-research-env": "8bfcdaaaecaf4d977966456375d724be0afe7776",
    "sql-optim-env": "22d346b746c6136a878c84f85acbcd69900016e5",
    "adaptive-project-manager-env": "c2ea256b015200cde146f0cde070500358807ff1",
}


def _namespace(name: str, path: Path) -> types.ModuleType:
    if name not in sys.modules:
        module = types.ModuleType(name)
        module.__path__ = [str(path)]
        sys.modules[name] = module
    return sys.modules[name]


def prepare_openenv() -> None:
    root = REPOS / "OpenEnv" / "src" / "openenv"
    _namespace("openenv", root)
    _namespace("openenv.core", root / "core")
    env_server = _namespace("openenv.core.env_server", root / "core" / "env_server")
    types_mod = importlib.import_module("openenv.core.env_server.types")
    for attr in ("Action", "Observation", "State"):
        setattr(env_server, attr, getattr(types_mod, attr))


def load_email():
    base = REPOS / "email-triage-env"
    server = base / "server"
    sys.path.insert(0, str(server))
    sys.path.insert(0, str(base))
    spec = importlib.util.spec_from_file_location("email_grader", base / "grader.py")
    grader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(grader)
    spec2 = importlib.util.spec_from_file_location("email_env", server / "my_env_environment.py")
    env_mod = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(env_mod)
    models = importlib.import_module("models")
    return grader.grade, env_mod.TASKS, models.MyAction


def load_clip():
    prepare_openenv()
    base = REPOS / "ClipQualityEnv"
    _namespace("clip_quality_env", base / "clip_quality_env")
    _namespace("server", base / "server")
    sys.path.insert(0, str(base / "server"))
    sys.path.insert(0, str(base))
    os.chdir(base)
    grader_mod = importlib.import_module("server.grader")
    tasks_mod = importlib.import_module("tasks")
    return grader_mod.grade, tasks_mod.TASK_REGISTRY


def load_ai():
    base = REPOS / "AI-Research-Env"
    sys.path.insert(0, str(base))
    environment = importlib.import_module("environment")
    graders = importlib.import_module("graders")
    tasks = importlib.import_module("tasks")
    models = importlib.import_module("models")
    return environment, graders, tasks, models


def load_sql():
    prepare_openenv()
    base = REPOS / "OpenEnv" / "envs" / "sql_optim_env"
    _namespace("sql_optim_env", base)
    _namespace("sql_optim_env.server", base / "server")
    graders = importlib.import_module("sql_optim_env.server.graders")
    tasks = importlib.import_module("sql_optim_env.server.tasks")
    models = importlib.import_module("sql_optim_env.models")
    return graders, tasks, models


def load_apm():
    prepare_openenv()
    base = REPOS / "AdaptiveProjectManagerEnv" / "apm_env"
    _namespace("apm_env", base)
    _namespace("apm_env.server", base / "server")
    environment = importlib.import_module("apm_env.server.environment")
    models = importlib.import_module("apm_env.models")
    tasks = importlib.import_module("apm_env.tasks")
    return environment, models, tasks


def run_three(fn):
    return [fn(), fn(), fn()]
