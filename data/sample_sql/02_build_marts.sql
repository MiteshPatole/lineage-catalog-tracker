-- Mart layer: joins staging tables into reporting-ready models
INSERT INTO marts.customer_orders
SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    o.order_id,
    o.total_amount
FROM staging.customers c
JOIN staging.orders o ON c.customer_id = o.customer_id;

INSERT INTO marts.customer_ltv
SELECT
    customer_id,
    SUM(total_amount) AS lifetime_value
FROM marts.customer_orders
GROUP BY customer_id;
