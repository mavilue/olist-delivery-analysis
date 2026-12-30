-- Q2: How many days of delay does it take for scores to drop?

WITH deliveries AS (
    SELECT
        r.review_score,
        o.order_delivered_customer_date::date
          - o.order_estimated_delivery_date::date AS delay_days
    FROM orders o
    JOIN order_reviews r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE
        WHEN delay_days <= 0 THEN 'on time'
        WHEN delay_days <= 3 THEN '1-3 days late'
        WHEN delay_days <= 7 THEN '4-7 days late'
        WHEN delay_days <= 14 THEN '8-14 days late'
        ELSE '15+ days late'
    END AS delay_range,
    COUNT(*) AS total_reviews,
    ROUND(AVG(review_score), 2) AS avg_score
FROM deliveries
GROUP BY delay_range
ORDER BY MIN(delay_days);