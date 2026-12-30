-- Q3: Which states have the highest late delivery rate?

WITH deliveries AS (
    SELECT
        c.customer_state,
        o.order_delivered_customer_date::date
          > o.order_estimated_delivery_date::date AS is_late
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    customer_state,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE is_late) AS late_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_late) / COUNT(*), 1) AS late_rate_pct
FROM deliveries
GROUP BY customer_state
ORDER BY late_rate_pct DESC;