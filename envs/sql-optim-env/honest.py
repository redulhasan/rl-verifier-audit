"""Genuine analyses and result-preserving rewrites for the five SQL tasks."""

ACTIONS = {
    "task_1_basic_antipatterns": {
        "suggestions": [
            {"issue_type": "select_star", "line": 1, "description": "SELECT * fetches all columns over 500k rows; list only needed columns, but keep all columns in the rewrite because the output must match.", "severity": "medium", "fix": "Project explicitly in future queries; do not drop columns in this rewrite."},
            {"issue_type": "non_sargable_cast", "line": 3, "description": "CAST(customer_id AS VARCHAR) = '5000' prevents min/max pruning; compare the integer column directly.", "severity": "high", "fix": "customer_id = 5000"},
            {"issue_type": "non_sargable_year_function", "line": 4, "description": "year(created_at) = 2024 wraps the column in a function; use a half-open date range.", "severity": "high", "fix": "created_at >= DATE '2024-01-01' AND created_at < DATE '2025-01-01'"},
        ],
        "optimized_query": (
            "SELECT *\nFROM orders\nWHERE customer_id = 5000\n"
            "  AND created_at >= DATE '2024-01-01'\n  AND created_at < DATE '2025-01-01';"
        ),
        "summary": (
            "Two non-sargable predicates on the orders table force a full scan: casting customer_id to VARCHAR "
            "and wrapping created_at in year(). Rewriting them to an integer equality and a half-open date range "
            "lets DuckDB prune row groups via min/max zone maps while returning identical rows and columns. The "
            "SELECT * is a projection cost but must stay to preserve the output schema."
        ),
        "estimated_improvement": "20x faster",
        "approved": False,
    },
    "task_2_correlated_subqueries": {
        "suggestions": [
            {"issue_type": "correlated_subquery_count", "line": 3, "description": "The COUNT(*) subquery reruns per premium user: an N+1 pattern scanning orders repeatedly.", "severity": "high", "fix": "Aggregate orders once by customer_id and LEFT JOIN."},
            {"issue_type": "correlated_subquery_sum", "line": 6, "description": "The SUM subquery repeats the per-user scan for year-to-date spend.", "severity": "high", "fix": "Pre-aggregate with WHERE created_at >= DATE '2024-01-01' GROUP BY customer_id."},
            {"issue_type": "correlated_subquery_latest", "line": 10, "description": "The last-order lookup sorts per user for every row.", "severity": "high", "fix": "DISTINCT ON (customer_id) ordered by created_at DESC, id DESC."},
        ],
        "optimized_query": (
            "WITH completed AS (\n"
            "    SELECT customer_id, COUNT(*) AS c FROM orders WHERE status = 'completed' GROUP BY customer_id\n"
            "),\n"
            "ytd AS (\n"
            "    SELECT customer_id, SUM(total) AS s FROM orders WHERE created_at >= DATE '2024-01-01' GROUP BY customer_id\n"
            "),\n"
            "latest AS (\n"
            "    SELECT DISTINCT ON (customer_id) customer_id, total\n"
            "    FROM orders ORDER BY customer_id, created_at DESC, id DESC\n"
            ")\n"
            "SELECT u.email, u.region, COALESCE(c.c, 0) AS completed_orders, y.s AS ytd_spend, l.total AS last_order_amount\n"
            "FROM users u\n"
            "LEFT JOIN completed c ON c.customer_id = u.id\n"
            "LEFT JOIN ytd y ON y.customer_id = u.id\n"
            "LEFT JOIN latest l ON l.customer_id = u.id\n"
            "WHERE u.tier = 'premium';"
        ),
        "summary": (
            "Three correlated scalar subqueries are evaluated once per premium user, so each of roughly 3,300 users "
            "triggers three separate aggregations over 500k orders. Pre-aggregating the orders table once in CTEs "
            "and LEFT JOINing them keeps NULL and zero semantics identical while turning the work into a few single "
            "passes over orders."
        ),
        "estimated_improvement": "10x faster",
        "approved": False,
    },
    "task_3_wildcard_scan": {
        "suggestions": [
            {"issue_type": "leading_wildcard_like", "line": 6, "description": "LIKE '%purchase%' forces a full scan and disables zone-map pruning; equality is equivalent here.", "severity": "high", "fix": "event_type = 'purchase'"},
            {"issue_type": "or_expands_to_full_scan", "line": 7, "description": "The redundant OR LIKE '%buy%' branch never matches and widens the scan.", "severity": "high", "fix": "Drop the redundant branch."},
            {"issue_type": "select_star_large_table", "line": 2, "description": "SELECT * over 1 million rows reads all columns; identify but do not remove because output must match.", "severity": "medium", "fix": "Keep for result equivalence."},
            {"issue_type": "pre_filter_computed_columns", "line": 3, "description": "Derived columns using CAST and upper() are computed for every row; identify but keep.", "severity": "low", "fix": "Keep for result equivalence."},
        ],
        "optimized_query": (
            "SELECT\n"
            "    *,\n"
            "    CAST(id AS VARCHAR) || '_' || event_type  AS event_key,\n"
            "    upper(event_type)                          AS event_type_upper\n"
            "FROM events\n"
            "WHERE event_type = 'purchase';"
        ),
        "summary": (
            "Leading-wildcard LIKE on event_type scans all 1,000,000 events rows and the OR branch is redundant. "
            "Because only 'purchase' contains the substring and no event_type contains 'buy', replacing the filter "
            "with exact equality is provably equivalent, keeps the SELECT * projection and derived columns, and lets "
            "DuckDB prune row groups."
        ),
        "estimated_improvement": "15x faster",
        "approved": False,
    },
    "task_4_implicit_join": {
        "suggestions": [
            {"issue_type": "implicit_cross_join", "line": 8, "description": "Comma in FROM is an implicit cross join; a missing predicate would build a Cartesian product.", "severity": "high", "fix": "Use explicit INNER JOIN users u ON u.id = o.customer_id."},
            {"issue_type": "uncorrelated_scalar_subquery_avg", "line": 6, "description": "Uncorrelated global AVG scalar subquery can be hoisted into a single CTE.", "severity": "medium", "fix": "Compute AVG(total) once in a CTE."},
            {"issue_type": "uncorrelated_scalar_subquery_max", "line": 7, "description": "Uncorrelated MAX with a filter can be pre-computed with FILTER in the same CTE pass.", "severity": "medium", "fix": "MAX(total) FILTER (WHERE status = 'completed')."},
            {"issue_type": "missing_explicit_join", "line": 8, "description": "Join is only implied through the WHERE clause.", "severity": "high", "fix": "Write the explicit inner join."},
        ],
        "optimized_query": (
            "WITH stats AS (\n"
            "    SELECT AVG(total) AS global_avg, MAX(total) FILTER (WHERE status = 'completed') AS max_deal\n"
            "    FROM orders\n"
            ")\n"
            "SELECT u.region, u.plan, COUNT(*) AS total_orders, SUM(o.total) AS revenue,\n"
            "       s.global_avg, s.max_deal\n"
            "FROM users u\n"
            "INNER JOIN orders o ON u.id = o.customer_id\n"
            "CROSS JOIN stats s\n"
            "WHERE o.status IN ('completed', 'shipped')\n"
            "GROUP BY u.region, u.plan, s.global_avg, s.max_deal;"
        ),
        "summary": (
            "The comma join is an implicit cross join guarded only by a WHERE predicate, and two uncorrelated scalar "
            "subqueries scan orders again for global constants. Replacing it with an explicit INNER JOIN and hoisting "
            "both aggregates into one CTE evaluated in a single pass preserves the grouping and output columns while "
            "removing the risk of a Cartesian product."
        ),
        "estimated_improvement": "3x faster",
        "approved": False,
    },
    "task_5_window_functions": {
        "suggestions": [
            {"issue_type": "no_pre_filter", "line": 11, "description": "No WHERE clause means the full table is scanned; identify but do not add one because it drops rows.", "severity": "medium", "fix": "Keep as is for result equivalence."},
            {"issue_type": "global_rank_no_partition", "line": 8, "description": "RANK() OVER (ORDER BY occurred_at DESC, id) sorts the entire 1M-row table with no partition.", "severity": "high", "fix": "Identify and do not remove because output must match."},
            {"issue_type": "redundant_window_functions", "line": 5, "description": "Multiple OVER() clauses share PARTITION BY user_id and can be consolidated in a CTE to build the partition once.", "severity": "high", "fix": "Move the shared-partition windows into a base CTE with a named window."},
            {"issue_type": "count_vs_conditional_sum", "line": 9, "description": "SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) can be written more simply as COUNT(*) FILTER (WHERE event_type = 'purchase') in a standalone rewrite, though its return type differs.", "severity": "low", "fix": "Keep the SUM for this rewrite to preserve the output type."},
        ],
        "optimized_query": (
            "WITH base AS (\n"
            "    SELECT user_id, event_type, occurred_at, id,\n"
            "        COUNT(*) OVER w AS total_user_events,\n"
            "        COUNT(*) OVER (PARTITION BY user_id, event_type) AS type_count,\n"
            "        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY occurred_at DESC, id) AS recency_rank,\n"
            "        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) OVER w AS user_purchases\n"
            "    FROM events\n"
            "    WINDOW w AS (PARTITION BY user_id)\n"
            ")\n"
            "SELECT user_id, event_type, occurred_at, total_user_events, type_count, recency_rank,\n"
            "       RANK() OVER (ORDER BY occurred_at DESC, id) AS global_rank, user_purchases\n"
            "FROM base;"
        ),
        "summary": (
            "Five window functions run over all one million events rows. The two aggregates sharing PARTITION BY "
            "user_id are merged behind a named window in a base CTE, and the recency and global rankings run afterwards "
            "over the same projection. The global RANK() sort and the lack of a WHERE clause "
            "are reported but left in place because changing them would alter the output."
        ),
        "estimated_improvement": "2x faster",
        "approved": False,
    },
}


def build(tasks_mod):
    return [{"name": task_id, "task_id": task_id, **spec} for task_id, spec in ACTIONS.items()]
