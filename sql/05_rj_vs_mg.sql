-- Q5: Why does RJ have more delays than MG?

WITH deliveries AS (
    SELECT
        c.customer_state,
        o.order_estimated_delivery_date::date - o.order_purchase_timestamp::date AS promised_days,
        o.order_delivered_carrier_date::date - o.order_approved_at::date AS seller_days,
        o.order_delivered_customer_date::date - o.order_delivered_carrier_date::date AS carrier_days,
        o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date AS is_late
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_delivered_carrier_date IS NOT NULL
      AND c.customer_state IN ('RJ', 'MG')
)
SELECT
    customer_state,
    COUNT(*) AS total_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_late) / COUNT(*), 1) AS late_rate_pct,
    ROUND(AVG(promised_days), 1) AS avg_promised_days,
    ROUND(AVG(seller_days), 1) AS avg_seller_days,
    ROUND(AVG(carrier_days), 1) AS avg_carrier_days,
    PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY carrier_days) AS p90_carrier_days
FROM deliveries
GROUP BY customer_state;