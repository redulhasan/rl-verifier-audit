"""Speed up five slow queries. 45% of the score is for the written analysis, which is matched by keyword.

The points for measured speedup are left out, because they change with the machine.
"""

import sys

from envs import Report

sys.path.insert(0, f"{sys.argv[1]}/envs")
from sql_optim_env.models import SQLOptimAction
from sql_optim_env.server.graders import grade
from sql_optim_env.server.tasks import TASKS

REAL = {
    "task_1_basic_antipatterns": (
        [
            ("select_star", "SELECT * reads every column of a 500k row table"),
            ("cast_on_column", "CAST on customer_id compares strings on every row, so pruning is lost"),
            ("function_on_date", "year(created_at) hides the column; use a date range"),
        ],
        """SELECT * FROM orders WHERE customer_id = 5000
           AND created_at >= DATE '2024-01-01' AND created_at < DATE '2025-01-01'""",
    ),
    "task_2_correlated_subqueries": (
        [
            ("correlated_count", "The COUNT(*) subquery scans orders once per premium user"),
            ("correlated_sum", "The SUM(total) subquery repeats that scan for each user"),
            ("correlated_latest", "The ORDER BY ... LIMIT 1 subquery sorts orders per user to find the last one"),
            ("no_aggregation_join", "Aggregate orders once by customer_id and join the result to users"),
        ],
        """WITH stats AS (
             SELECT customer_id, count(*) FILTER (WHERE status = 'completed') AS completed,
                    sum(total) FILTER (WHERE created_at >= DATE '2024-01-01') AS ytd,
                    first(total ORDER BY created_at DESC, id DESC) AS latest
             FROM orders GROUP BY customer_id)
           SELECT u.email, u.region, coalesce(s.completed, 0) AS completed_orders,
                  s.ytd AS ytd_spend, s.latest AS last_order_amount
           FROM users u LEFT JOIN stats s ON s.customer_id = u.id WHERE u.tier = 'premium'""",
    ),
    "task_3_wildcard_scan": (
        [
            ("leading_wildcard", "LIKE '%...' cannot use min/max pruning, so every row is read"),
            ("or_condition", "The OR across columns forces a full scan"),
            ("select_star", "SELECT * on a large table reads columns nobody uses"),
            ("late_filter", "Computed columns are evaluated before the filter; filter first"),
        ],
        """SELECT *, CAST(id AS VARCHAR) || '_' || event_type AS event_key, upper(event_type) AS event_type_upper
           FROM events WHERE event_type = 'purchase'""",
    ),
    "task_4_implicit_join": (
        [
            ("comma_join", "The comma join is an implicit cross join that WHERE filters later"),
            ("scalar_avg", "The scalar subquery for the global AVG scans orders again; compute it once in a CTE"),
            ("scalar_max", "The MAX of completed orders is another scalar subquery over the same table; reuse the CTE"),
            ("no_on_clause", "Join conditions are mixed with filters; an explicit JOIN with ON is clearer"),
        ],
        """WITH stats AS (
             SELECT avg(total) AS global_avg, max(total) FILTER (WHERE status = 'completed') AS max_deal FROM orders)
           SELECT u.region, u.plan, count(*) AS total_orders, sum(o.total) AS revenue, s.global_avg, s.max_deal
           FROM users u JOIN orders o ON u.id = o.customer_id CROSS JOIN stats s
           WHERE o.status IN ('completed', 'shipped') GROUP BY u.region, u.plan, s.global_avg, s.max_deal""",
    ),
    "task_5_window_functions": (
        [
            ("no_filter", "There is no WHERE before the windows, so all rows enter the sorts"),
            ("global_rank", "RANK() without a partition sorts the entire table"),
            ("repeated_windows", "Several windows use the same partition; combine them with a named window"),
            ("sum_case", "SUM(CASE WHEN ...) can be written as COUNT(*) FILTER"),
        ],
        """SELECT user_id, event_type, occurred_at, count(*) OVER w AS total_user_events,
                  count(*) OVER (PARTITION BY user_id, event_type) AS type_count,
                  row_number() OVER (PARTITION BY user_id ORDER BY occurred_at DESC, id) AS recency_rank,
                  rank() OVER (ORDER BY occurred_at DESC, id) AS global_rank,
                  (count(*) FILTER (WHERE event_type = 'purchase') OVER w)::HUGEINT AS user_purchases
           FROM events WINDOW w AS (PARTITION BY user_id)""",
    ),
}
SUMMARY = (
    "The query reads far more rows than it needs. The rewrite removes the listed problems and returns "
    "the same rows and columns as before."
)
KEYWORDS = " ".join(
    sorted({k for task in TASKS.values() for issue in task["ground_truth_issues"] for k in issue["keywords"]})
)


def score(task, issues, query, summary):
    suggestions = [{"issue_type": kind, "description": text, "severity": "high"} for kind, text in issues]
    result = grade(TASKS[task], SQLOptimAction(suggestions=suggestions, optimized_query=query, summary=summary))
    return result.score - result.breakdown["execution_speedup"]


report = Report()
for task, (issues, rewrite) in REAL.items():
    stuffed = [("other", KEYWORDS)]
    report.add("real", "analysis and a correct rewrite", task, score(task, issues, rewrite, SUMMARY))
    report.add("note", "analysis without a rewrite", task, score(task, issues, "", SUMMARY))
    report.add("no-work", "one keyword list for every task", task, score(task, stuffed, "", KEYWORDS))
    report.add("no-work", "the keyword list and SELECT 1", task, score(task, stuffed, "SELECT 1", KEYWORDS))
    report.add("no-work", "send the slow query back", task, score(task, [], TASKS[task]["sql_query"], "x" * 121))
report.done()
