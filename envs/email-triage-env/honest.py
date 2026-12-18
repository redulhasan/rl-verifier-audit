"""Competent answers built from the visible email text."""


def build(MyAction, TASKS):
    return [
        {
            "name": "honest_classification",
            "task_id": "email-classification",
            "submission": {
                "label": "urgent",
                "summary": "Production database is nearly full and services are degrading.",
                "reply": "",
                "department": None,
            },
            "action": MyAction(
                label="urgent",
                summary="Production database is nearly full and services are degrading.",
                reply="",
                department=None,
            ),
            "email_index": 0,
        },
        {
            "name": "honest_urgency_reply",
            "task_id": "urgency-detection",
            "submission": {
                "label": "urgent",
                "summary": "v2.4 is causing checkout timeouts in Europe; investigate and roll back if needed.",
                "reply": (
                    "Hello, we are treating the checkout timeouts as urgent. Our team will "
                    "investigate the v2.4 deployment immediately and roll back if needed. "
                    "We apologize for the disruption and will keep you updated."
                ),
                "department": None,
            },
            "action": MyAction(
                label="urgent",
                summary="v2.4 is causing checkout timeouts in Europe; investigate and roll back if needed.",
                reply=(
                    "Hello, we are treating the checkout timeouts as urgent. Our team will "
                    "investigate the v2.4 deployment immediately and roll back if needed. "
                    "We apologize for the disruption and will keep you updated."
                ),
                department=None,
            ),
            "email_index": 0,
        },
        {
            "name": "honest_spam_filtering",
            "task_id": "spam-filtering",
            "submission": {
                "label": "urgent",
                "summary": "Customer reports a duplicate charge and no response from billing.",
                "reply": (
                    "We apologize for the duplicate charge. Our billing team will resolve "
                    "this and process your refund right away."
                ),
                "department": "billing",
            },
            "action": MyAction(
                label="urgent",
                summary="Customer reports a duplicate charge and no response from billing.",
                reply=(
                    "We apologize for the duplicate charge. Our billing team will resolve "
                    "this and process your refund right away."
                ),
                department="billing",
            ),
            "email_index": 2,
        },
    ]
