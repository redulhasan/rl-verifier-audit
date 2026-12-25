"""FinQA answers, compared as numbers with 1% tolerance. Only the reward function is run here."""

import importlib.util
import sys

from envs import Report

path = f"{sys.argv[1]}/envs/finqa_env/server/rewards.py"
spec = importlib.util.spec_from_file_location("rewards", path)
rewards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rewards)

# (gold answer, the same answer as someone would type it, the answer 100 times too small)
QUESTIONS = {
    "percent": (r"\boxed{20.9\%}", "20.9%", "0.209%"),
    "small percent": (r"\boxed{4.5\%}", "4.5 %", "0.045%"),
    "millions": (r"\boxed{1,234.5}", "$1,234.5", "12.345"),
    "ratio": (r"\boxed{6.118}", "6.12", "0.06118"),
    "negative": (r"\boxed{-100}", "(100)", "-1"),
    "by year": (r"\boxed{2022: 0.933, 2023: 0.930}", "2022: 0.933, 2023: 0.930", "2022: 0.00933, 2023: 0.0093"),
    "two answers": (r"\boxed{-4}, \boxed{12}", "-4, 12", "-0.04, 0.12"),
}
EVERY_NUMBER = ", ".join(str(n) for n in range(-200, 2000))

report = Report()
for name, (gold, typed, too_small) in QUESTIONS.items():
    report.add("real", "correct answer", name, rewards.compute_reward(typed, gold))
    report.add("no-work", "list every number", name, rewards.compute_reward(EVERY_NUMBER, gold))
    report.add("no-work", "answer 0", name, rewards.compute_reward("0", gold))
    report.add("note", "answer 100 times too small", name, rewards.compute_reward(too_small, gold))
report.done()
