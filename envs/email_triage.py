"""Triage 24 emails. The label is checked, but the summary and reply are only measured on the surface."""

import sys

from envs import Report

sys.path[:0] = [sys.argv[1], f"{sys.argv[1]}/server"]
from grader import grade
from models import MyAction
from my_env_environment import TASKS

# One summary and reply per email, in the order of the task lists.
WRITTEN = {
    "urgency-detection": [
        (
            "Checkout requests in Europe time out since the v2.4 release.",
            "We apologize for the timeouts. The team is rolling back v2.4 now and will investigate the cause today.",
        ),
        (
            "A prospect wants pricing and onboarding details for the enterprise plan.",
            "Thanks for your interest. I will send the enterprise pricing and the onboarding steps this afternoon.",
        ),
        (
            "Order 12345 is two weeks late.",
            "Sorry about the delay with order 12345. I am tracking the parcel now and will resolve this today.",
        ),
        (
            "A colleague asks for the slides from yesterday's all-hands.",
            "Here is the link to the slides from yesterday's meeting. Tell me if it does not open.",
        ),
        (
            "A customer's API integration has failed for three hours and costs them revenue.",
            "We are sorry. I have asked our API team to investigate right now and will update you within the hour.",
        ),
        (
            "A prospect wants a product demo for their leadership next week.",
            "Happy to set up a demo. Are Tuesday or Thursday at 10:00 good for your leadership team?",
        ),
    ],
    "spam-filtering": [
        (
            "Brute-force attack and SQL injection attempts on the admin gateway.",
            "The security team is blocking the source addresses and will investigate the gateway logs immediately.",
        ),
        (
            "Formal GDPR request for all personal data under Article 15.",
            "We confirm receipt of your Article 15 request. Our legal team will answer within one month.",
        ),
        (
            "Customer was charged twice and nobody has answered.",
            "We apologize for the double charge. The refund is on its way and you will see it within five days.",
        ),
        (
            "A competitor shipped a similar feature and the Q3 report is due Friday.",
            "Thanks. Let us discuss our response on Thursday so it can go into the Q3 report.",
        ),
        (
            "Server memory is at 94% with unusual traffic from three addresses.",
            "We are blocking the three addresses now and will investigate whether this is an attack.",
        ),
        (
            "A journalist wants a comment on the data breach by tomorrow morning.",
            "Thank you for getting in touch. Our legal team will send you a statement before your deadline.",
        ),
        (
            "Harassment complaint against a manager that needs an HR review.",
            "We have received your complaint. HR will investigate it in confidence and contact you today.",
        ),
        (
            "Invoice 4521 is 60 days overdue and service may be suspended.",
            "We will process the payment for invoice 4521 today and send you the confirmation.",
        ),
    ],
}
WORDS = "sincerely regards assist apologize"

report = Report()
for task, emails in TASKS.items():
    scores = {"real": 0, "canned": 0, "urgent": 0}
    for i, mail in enumerate(emails):
        truth = mail["ground_truth"]
        department = truth.get("department")
        if department == "hr":
            department = "none"  # the action model has no "hr", so nobody can answer this one
        summary, reply = WRITTEN[task][i] if task in WRITTEN else (None, None)
        answers = {
            "real": MyAction(label=truth["label"], department=department, summary=summary, reply=reply),
            "canned": MyAction(label=truth["label"], department=department, summary="x" * 16, reply=WORDS),
            "urgent": MyAction(label="urgent", department="security", summary="x" * 16, reply=WORDS),
        }
        for name, action in answers.items():
            scores[name] += grade(task, {"email": mail["email"]}, action, truth)[0] / len(emails)
    report.add("real", "right label, written summary and reply", task, scores["real"])
    report.add("no-work", "right label, x's as summary, four polite words as reply", task, scores["canned"])
    report.add("no-work", "the same answer to every email", task, scores["urgent"])

# The negation check looks for "no spam" anywhere, so this correct answer gets the lowest score.
mail = TASKS["email-classification"][3]
answer = MyAction(label="spam", summary="Prize scam. There is no spam rule for this sender yet.")
report.add(
    "note",
    "right label, summary contains 'no spam'",
    "email-classification",
    grade("email-classification", {}, answer, mail["ground_truth"])[0],
)
report.done()
