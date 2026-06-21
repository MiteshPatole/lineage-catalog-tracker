-- Staging load: raw CRM export into staging layer
INSERT INTO staging.customers
SELECT
    customer_id,
    first_name,
    last_name,
    email,
    signup_date
FROM raw.crm_customers_export;

INSERT INTO staging.orders
SELECT
    order_id,
    customer_id,
    order_date,
    total_amount
FROM raw.erp_orders_export;
