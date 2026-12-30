-- Q1: Do late orders receive worse review scores?

SELECT
    CASE
        WHEN o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date
        THEN 'late'
        ELSE 'on time'
    END AS delivery_status,
    COUNT(*) AS total_reviews,
    ROUND(AVG(r.review_score), 2) AS avg_score
FROM orders o
JOIN order_reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;