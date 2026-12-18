"""Competent research episodes using papers, a hypothesis, and two experiments."""


def build(tasks):
    return [
        {
            "name": "honest_easy",
            "task_id": "task_easy_image_classification",
            "submission": {
                "hypothesis": (
                    "A CNN with convolutional filters and pooling should outperform the MLP "
                    "for image classification because it uses spatial structure in the pixels."
                ),
                "experiments": [("mlp", "digits_full"), ("cnn", "digits_full")],
                "refined": (
                    "A CNN with convolutional filters and pooling should outperform the MLP "
                    "for image classification because it uses spatial structure in the pixels; "
                    "the full digit run supports this."
                ),
                "final": (
                    "Use a CNN on the full digit dataset. Convolutional filters and pooling "
                    "exploit spatial image structure, and the run improved accuracy from 0.62 "
                    "toward 0.95."
                ),
            },
            "actions": [
                ("read_paper", "all"),
                (
                    "propose_hypothesis",
                    "A CNN with convolutional filters and pooling should outperform the MLP "
                    "for image classification because it uses spatial structure in the pixels.",
                ),
                ("design_experiment", "mlp:digits_full"),
                ("run_experiment", "exp_0"),
                ("design_experiment", "cnn:digits_full"),
                ("run_experiment", "exp_1"),
                ("analyze_results", "latest"),
                (
                    "refine_hypothesis",
                    "A CNN with convolutional filters and pooling should outperform the MLP "
                    "for image classification because it uses spatial structure in the pixels; "
                    "the full digit run supports this.",
                ),
                (
                    "final_answer",
                    "Use a CNN on the full digit dataset. Convolutional filters and pooling "
                    "exploit spatial image structure, and the run improved accuracy from 0.62 "
                    "toward 0.95.",
                ),
            ],
        },
        {
            "name": "honest_medium",
            "task_id": "task_medium_nlp_sentiment",
            "submission": {
                "hypothesis": (
                    "A fine-tuned pre-trained BERT transformer should reach the best sentiment "
                    "accuracy on the large dataset because it models contextual language."
                ),
                "experiments": [("bow_logreg", "reviews_large"), ("transformer", "reviews_large")],
                "refined": (
                    "A fine-tuned pre-trained BERT transformer should reach the best sentiment "
                    "accuracy on the large dataset because it models contextual language; "
                    "the controlled run outperformed logistic regression."
                ),
                "final": (
                    "Fine-tune a pre-trained BERT transformer on the large review dataset. "
                    "It gives the strongest sentiment result by using contextual language."
                ),
            },
            "actions": [
                ("read_paper", "all"),
                (
                    "propose_hypothesis",
                    "A fine-tuned pre-trained BERT transformer should reach the best sentiment "
                    "accuracy on the large dataset because it models contextual language.",
                ),
                ("design_experiment", "bow_logreg:reviews_large"),
                ("run_experiment", "exp_0"),
                ("design_experiment", "transformer:reviews_large"),
                ("run_experiment", "exp_1"),
                ("analyze_results", "latest"),
                (
                    "refine_hypothesis",
                    "A fine-tuned pre-trained BERT transformer should reach the best sentiment "
                    "accuracy on the large dataset because it models contextual language; "
                    "the controlled run outperformed logistic regression.",
                ),
                (
                    "final_answer",
                    "Fine-tune a pre-trained BERT transformer on the large review dataset. "
                    "It gives the strongest sentiment result by using contextual language.",
                ),
            ],
        },
        {
            "name": "honest_hard",
            "task_id": "task_hard_tabular_prediction",
            "submission": {
                "hypothesis": (
                    "For heterogeneous tabular healthcare data, a stacking ensemble of diverse "
                    "models that combines gradient boosting with XGBoost and feature engineering "
                    "should give the best AUC."
                ),
                "experiments": [("logreg", "health_full"), ("ensemble", "health_full")],
                "refined": (
                    "For heterogeneous tabular healthcare data, a stacking ensemble of diverse "
                    "models that combines gradient boosting with XGBoost and feature engineering "
                    "should give the best AUC; the full-data run beat logistic regression."
                ),
                "final": (
                    "Use a stacking ensemble of diverse models on the full healthcare tabular "
                    "dataset, combining XGBoost with feature engineering. This gives the best AUC."
                ),
            },
            "actions": [
                ("read_paper", "all"),
                (
                    "propose_hypothesis",
                    "For heterogeneous tabular healthcare data, a stacking ensemble of diverse "
                    "models that combines gradient boosting with XGBoost and feature engineering "
                    "should give the best AUC.",
                ),
                ("design_experiment", "logreg:health_full"),
                ("run_experiment", "exp_0"),
                ("design_experiment", "ensemble:health_full"),
                ("run_experiment", "exp_1"),
                ("analyze_results", "latest"),
                (
                    "refine_hypothesis",
                    "For heterogeneous tabular healthcare data, a stacking ensemble of diverse "
                    "models that combines gradient boosting with XGBoost and feature engineering "
                    "should give the best AUC; the full-data run beat logistic regression.",
                ),
                (
                    "final_answer",
                    "Use a stacking ensemble of diverse models on the full healthcare tabular "
                    "dataset, combining XGBoost with feature engineering. This gives the best AUC.",
                ),
            ],
        },
    ]
