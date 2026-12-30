from getpass import getpass

import pandas as pd
from sqlalchemy import URL, create_engine

query = """
WITH reviews AS (
    SELECT order_id, AVG(review_score) AS review_score
    FROM order_reviews
    GROUP BY order_id
)
SELECT
    c.customer_state,
    o.order_purchase_timestamp::date AS purchase_date,
    o.order_delivered_customer_date::date
      - o.order_estimated_delivery_date::date AS delay_days,
    o.order_delivered_carrier_date::date - o.order_approved_at::date AS seller_days,
    o.order_delivered_customer_date::date
      - o.order_delivered_carrier_date::date AS carrier_days,
    r.review_score
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
LEFT JOIN reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
"""

engine = create_engine(URL.create(
    "postgresql+psycopg2",
    username="postgres",
    password=getpass("PostgreSQL password: "),
    host="localhost",
    port=5432,
    database="olist",
))

df = pd.read_sql(query, engine)
df.to_csv("dashboard/deliveries.csv", index=False)
print(f"{len(df)} rows exported")