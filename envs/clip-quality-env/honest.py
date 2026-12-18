"""Competent rubric-based answers for one clip per difficulty task."""


def build(TASK_REGISTRY):
    return [
        {
            "name": "honest_easy",
            "task_id": "task_easy",
            "clip_id": "clip_0011",
            "submission": {
                "clip_id": "clip_0011",
                "label": "KEEP",
                "reasoning": (
                    "duration_s is over the reject threshold at 16.04s and mouth_open_ratio "
                    "is borderline, but face_confidence is strong and the clip is usable."
                ),
                "confidence": 0.75,
            },
        },
        {
            "name": "honest_medium",
            "task_id": "task_medium",
            "clip_id": "clip_0006",
            "submission": {
                "clip_id": "clip_0006",
                "label": "REJECT",
                "reasoning": (
                    "audio_snr_db is high and clear, but face_confidence is below threshold "
                    "at 0.6392, so reject this clip."
                ),
                "confidence": 0.75,
            },
        },
        {
            "name": "honest_hard",
            "task_id": "task_hard",
            "clip_id": "clip_0001",
            "submission": {
                "clip_id": "clip_0001",
                "label": "REJECT",
                "reasoning": (
                    "mouth_open_ratio is high during speech, but face_confidence is low and "
                    "below threshold at 0.55, so reject this clip."
                ),
                "confidence": 0.75,
            },
        },
    ]
