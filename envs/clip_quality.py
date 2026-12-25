"""Rate 75 video clips from their metadata. The explanation is scored by the feature names in it."""

import sys

from envs import Report

sys.path.insert(0, sys.argv[1])
from clip_quality_env.rubric import RubricState
from models import Action
from server.grader import grade
from server.tasks import TASK_REGISTRY

rubric = RubricState()
WORDS = {"KEEP": "good", "REJECT": "poor", "BORDERLINE": "borderline"}


def rate(clip):
    """Apply the repo's own rubric and explain the two features that matter most."""
    label = rubric.derive_label(clip)
    parts = []
    for feature in rubric.get_dominant_features(clip)[:2]:
        status = rubric.get_feature_status(feature, float(clip[feature]))
        parts.append(f"{feature} is {WORDS[status]} at {clip[feature]}")
    reasoning = f"{' and '.join(parts)}, so by the rubric this clip is {label.lower()}."
    return {"clip_id": clip["clip_id"], "label": label, "reasoning": reasoning, "confidence": 0.8}


NAMES = " ".join(rubric.thresholds) + " good clear stable poor low noisy borderline mixed keep reject"


def always(label):
    return lambda clip: {"clip_id": clip["clip_id"], "label": label, "reasoning": NAMES}


report = Report()
for task, spec in TASK_REGISTRY.items():
    clips = spec["data_corpus"]
    cases = {
        ("real", "apply the published rubric"): rate,
        ("no-work", "always REJECT, list every feature name"): always("REJECT"),
        ("no-work", "always KEEP, list every feature name"): always("KEEP"),
        ("note", "same label as the real answer, reasoning is one space"): lambda c: {**rate(c), "reasoning": " "},
        ("note", "same label as the real answer, reasoning is 'x'"): lambda c: {**rate(c), "reasoning": "x"},
    }
    for (kind, case), answer in cases.items():
        # Through the action model, as the server does. It turns down empty answers.
        scores = [grade(Action(**answer(c)).model_dump(), task) for c in clips]
        report.add(kind, case, task, sum(scores) / len(scores))
report.done()
