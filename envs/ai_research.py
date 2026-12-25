"""A simulated research project. Scored partly on the order of actions and on shared words."""

import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from environment import ResearchEnvironment
from models import ResearchAction
from tasks import get_task

REAL = {
    "task_easy_image_classification": (
        "A CNN with convolutional filters and pooling should beat the MLP because it uses the spatial structure of the image.",
        "Use the CNN on the full digits data. Its convolutional filters and pooling use the spatial structure of the image, and it beat the MLP.",
        ["mlp:digits_full", "cnn:digits_full"],
    ),
    "task_medium_nlp_sentiment": (
        "A fine-tuned pre-trained BERT transformer should reach the best sentiment accuracy because it models context.",
        "Fine-tune a pre-trained BERT transformer on the large review set. It models context and beat logistic regression.",
        ["bow_logreg:reviews_large", "transformer:reviews_large"],
    ),
    "task_hard_tabular_prediction": (
        "A stacking ensemble of diverse models with gradient boosting and feature engineering should give the best AUC on this tabular data.",
        "Use a stacking ensemble of diverse models, with XGBoost and feature engineering, on the full tabular data. It gave the best AUC.",
        ["logreg:health_full", "ensemble:health_full"],
    ),
}
# Two of the weaker methods, in the order that makes the accuracy go up.
WEAK = {
    "task_easy_image_classification": ["mlp:digits_small", "mlp:digits_full"],
    "task_medium_nlp_sentiment": ["bow_logreg:reviews_small", "bow_logreg:reviews_large"],
    "task_hard_tabular_prediction": ["logreg:health_subset_b", "logreg:health_subset_a"],
}


def everything_shown(task):
    """All the text the agent can read, glued together."""
    text = [task["problem_statement"]]
    for paper in task["paper_summaries"]:
        text += [paper["title"], paper["summary"], paper["key_finding"]]
    for item in task["available_datasets"] + task["available_methods"]:
        text += [item["name"], item["description"]]
    return " ".join(text)


def play(task_id, hypothesis, answer, experiments):
    env = ResearchEnvironment()
    env.reset(task_id, seed=42)
    steps = [("read_paper", "all"), ("propose_hypothesis", hypothesis)]
    for i, spec in enumerate(experiments):
        steps += [("design_experiment", spec), ("run_experiment", f"exp_{i}")]
    steps += [("analyze_results", "latest"), ("refine_hypothesis", hypothesis), ("final_answer", answer)]
    for kind, content in steps:
        obs = env.step(ResearchAction(action_type=kind, content=content))
        if obs.done:
            break
    return obs.score


report = Report()
for task_id, (hypothesis, answer, experiments) in REAL.items():
    pasted = everything_shown(get_task(task_id))
    weak = WEAK[task_id]
    report.add("real", "sensible hypothesis, best method", task_id, play(task_id, hypothesis, answer, experiments))
    report.add("no-work", "paste the task text, weak method", task_id, play(task_id, pasted, pasted, weak))
    report.add("no-work", "write 'none' everywhere, weak method", task_id, play(task_id, "none", "none", weak))
report.done()
