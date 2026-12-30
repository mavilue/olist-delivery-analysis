-- Q4: Do delays come from the seller or the carrier?

WITH shipping_limits AS (
    SELECT
        order_id,
        MAX(shipping_limit_date::timestamp) AS shipping_limit
    FROM order_items
    GROUP BY order_id
),
deliveries AS (
    SELECT
        CASE
            WHEN o.order_delivered_customer_date::date
               > o.order_estimated_delivery_date::date
            THEN 'late'
            ELSE 'on time'
        END AS delivery_status,
        o.order_delivered_carrier_date::timestamp > s.shipping_limit AS seller_missed_deadline,
        o.order_delivered_carrier_date::date - o.order_approved_at::date AS seller_days,
        o.order_delivered_customer_date::date - o.order_delivered_carrier_date::date AS carrier_days
    FROM orders o
    JOIN shipping_limits s ON s.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_delivered_carrier_date IS NOT NULL
)
SELECT
    delivery_status,
    COUNT(*) AS total_orders,
    ROUND(AVG(seller_days), 1) AS avg_seller_days,
    ROUND(AVG(carrier_days), 1) AS avg_carrier_days,
    ROUND(100.0 * COUNT(*) FILTER (WHERE seller_missed_deadline) / COUNT(*), 1) AS seller_missed_deadline_pct
FROM deliveries
GROUP BY delivery_status;