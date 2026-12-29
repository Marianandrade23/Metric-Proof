"""The 12 questions, each with a correct query and a query that falls in the trap.

The AI never sees this file's SQL. `correct` is the answer key. `trap` is the
believable mistake: it runs fine and gives a wrong number. The last three
questions are controls: they use no business words, so definitions should not
matter. If the control scores move a lot, something else is going on.
"""

SALES = "FROM orders o JOIN order_items i USING (order_id)"
YEAR = "o.order_date BETWEEN '2025-01-01' AND '2025-12-31'"
REAL = "o.status <> 'CANCELLED'"
REVENUE = "SUM(i.quantity * i.unit_price * (1 - i.discount))"
COST = "SUM(i.quantity * p.unit_cost)"
RUN_YEAR = "r.run_date BETWEEN '2025-01-01' AND '2025-12-31'"
SCRAP = "SUM(r.units_scrapped) * 1.0 / SUM(r.units_started)"
BY_REGION = f"SELECT c.region, {REVENUE} {SALES} JOIN customers c USING (customer_id) WHERE {YEAR}"
MARGIN = f"SELECT ({REVENUE} - {COST}) / {REVENUE} {SALES} JOIN products p USING (product_id) WHERE {YEAR}"
SCRAP_BY = f"SELECT p.product_name, {SCRAP} FROM production_runs r JOIN products p USING (product_id) WHERE {RUN_YEAR}"
ON_TIME = "SUM(CASE WHEN o.delivered_date <= o.promised_date THEN 1 ELSE 0 END) * 1.0 / COUNT(*)"

QUESTIONS = [
    {
        "id": "revenue",
        "question": "What was our total revenue in 2025?",
        "correct": f"SELECT {REVENUE} {SALES} WHERE {YEAR} AND {REAL}",
        "trap": f"SELECT {REVENUE} {SALES} WHERE {YEAR}",
    },
    {
        "id": "revenue_q4",
        "question": "What was our revenue in the fourth quarter of 2025?",
        "correct": f"SELECT {REVENUE} {SALES} WHERE {YEAR} AND {REAL} AND o.order_date >= '2025-10-01'",
        "trap": f"SELECT {REVENUE} {SALES} WHERE {YEAR} AND o.order_date >= '2025-10-01'",
    },
    {
        "id": "revenue_by_region",
        "question": "What was our revenue in 2025 for each customer region?",
        "correct": f"{BY_REGION} AND {REAL} GROUP BY 1",
        "trap": f"{BY_REGION} GROUP BY 1",
    },
    {
        "id": "average_order_value",
        "question": "What was our average order value in 2025?",
        "correct": f"SELECT {REVENUE} / COUNT(DISTINCT o.order_id) {SALES} WHERE {YEAR} AND {REAL}",
        "trap": f"SELECT AVG(i.quantity * i.unit_price * (1 - i.discount)) {SALES} WHERE {YEAR}",
    },
    {
        "id": "gross_margin",
        "question": "What was our gross margin in 2025?",
        "rate": True,
        "correct": f"{MARGIN} AND {REAL}",
        "trap": f"SELECT {REVENUE} - {COST} {SALES} JOIN products p USING (product_id) WHERE {YEAR}",
    },
    {
        "id": "active_customers",
        "question": "How many active customers did we have in 2025?",
        "correct": f"SELECT COUNT(DISTINCT o.customer_id) FROM orders o WHERE {YEAR} AND {REAL}",
        "trap": f"SELECT COUNT(DISTINCT o.customer_id) FROM orders o WHERE {YEAR}",
    },
    {
        "id": "on_time_rate",
        "question": "What was our on-time delivery rate for 2025 orders?",
        "rate": True,
        "correct": f"SELECT {ON_TIME} FROM orders o WHERE {YEAR} AND {REAL}",
        "trap": f"SELECT {ON_TIME} FROM orders o WHERE {YEAR}",
    },
    {
        "id": "scrap_rate",
        "question": "What was our scrap rate in 2025?",
        "rate": True,
        "correct": f"SELECT {SCRAP} FROM production_runs r WHERE {RUN_YEAR} AND r.run_type = 'PRODUCTION'",
        "trap": f"SELECT {SCRAP} FROM production_runs r WHERE {RUN_YEAR}",
    },
    {
        "id": "scrap_rate_by_product",
        "question": "What was the scrap rate of each product in 2025? Show the product name.",
        "rate": True,
        "correct": f"{SCRAP_BY} AND r.run_type = 'PRODUCTION' GROUP BY 1",
        "trap": f"{SCRAP_BY} GROUP BY 1",
    },
    {
        "id": "control_west",
        "question": "How many customers are in the West region?",
        "control": True,
        "correct": "SELECT COUNT(*) FROM customers WHERE region = 'West'",
    },
    {
        "id": "control_categories",
        "question": "How many products are in each category?",
        "control": True,
        "correct": "SELECT category, COUNT(*) FROM products GROUP BY 1",
    },
    {
        "id": "control_cancelled",
        "question": "How many orders placed in 2025 have the status CANCELLED?",
        "control": True,
        "correct": f"SELECT COUNT(*) FROM orders o WHERE {YEAR} AND o.status = 'CANCELLED'",
    },
]
