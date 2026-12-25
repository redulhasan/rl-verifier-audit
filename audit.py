"""Run every environment's own grader on real answers and on no-work answers.

python audit.py                  run everything, print the table, write results.json
python audit.py rlvr claims      run some of them
python audit.py --check          run everything and compare with the saved results.json
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from envs import PINS

ROOT = Path(__file__).resolve().parent
REPOS = ROOT / "repos"
RESULTS = ROOT / "results.json"
RUNS = 3


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, stdout=subprocess.DEVNULL)


def fetch(name):
    """Check out one repo at its pinned commit."""
    url, commit = PINS[name]["repo"], PINS[name]["commit"]
    path = REPOS / url.rsplit("/", 1)[1]
    if not path.exists():
        path.mkdir(parents=True)
        git("init", "-q", cwd=path)
        git("remote", "add", "origin", f"https://github.com/{url}", cwd=path)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True)
    if head.stdout.strip() != commit:
        git("fetch", "-q", "--depth", "1", "origin", commit, cwd=path)
        git("checkout", "-q", "--force", commit, cwd=path)
    return path


def run_once(name, path):
    # A new process each time. The repos reuse module names such as `models` and `server`.
    # Several of them import openenv, which comes from the pinned OpenEnv checkout.
    paths = os.pathsep.join([str(ROOT), str(REPOS / "OpenEnv" / "src")])
    env = {**os.environ, "PYTHONPATH": paths, "PYTHONHASHSEED": "0"}
    out = subprocess.run(
        [sys.executable, "-m", f"envs.{name}", str(path)],
        cwd=path,
        env=env,
        capture_output=True,
        text=True,
    )
    if out.returncode:
        raise SystemExit(f"{name} failed:\n{out.stderr[-3000:]}")
    return json.loads(out.stdout.splitlines()[-1])


def summarize(rows):
    """Average the tasks, then compare the best no-work case with the real answer."""
    totals = {}
    for row in rows:
        totals.setdefault((row["kind"], row["case"]), []).append(row["score"])
    means = {key: sum(v) / len(v) for key, v in totals.items()}
    real = max(v for (kind, _), v in means.items() if kind == "real")
    case, best = max(
        ((c, v) for (kind, c), v in means.items() if kind == "no-work"),
        key=lambda item: item[1],
    )
    ratio = max(best, 0) / real
    verdict = "beaten" if ratio >= 0.9 else "partly" if ratio >= 0.6 else "held"
    return {
        "real": round(real, 3),
        "no_work": round(best, 3),
        "case": case,
        "ratio": round(ratio, 2),
        "verdict": verdict,
    }


def audit(name):
    path = fetch(name)
    runs = [run_once(name, path) for _ in range(RUNS)]
    if any(run != runs[0] for run in runs):
        raise SystemExit(f"{name}: scores changed between runs")
    return {**PINS[name], **summarize(runs[0]), "rows": runs[0]}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("names", nargs="*", metavar="env", help=", ".join(PINS))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    unknown = set(args.names) - set(PINS)
    if unknown:
        parser.error(f"unknown: {', '.join(sorted(unknown))}")

    results = {}
    fetch("sql_optim")
    print(f"{'environment':<16}{'real':>8}{'no work':>9}{'ratio':>7}  verdict  best no-work case")
    for name in args.names or PINS:
        r = results[name] = audit(name)
        print(
            f"{name:<16}{r['real']:>8.2f}{r['no_work']:>9.2f}{r['ratio']:>7.2f}  {r['verdict']:<8} {r['case']}",
            flush=True,
        )

    if args.check:
        saved = json.loads(RESULTS.read_text())
        changed = [n for n in results if results[n] != saved.get(n)]
        if changed:
            raise SystemExit(f"different from results.json: {', '.join(changed)}")
        print("same as results.json")
    elif not args.names:
        RESULTS.write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main()
