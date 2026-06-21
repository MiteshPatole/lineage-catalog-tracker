-- Governance layer: compliance-facing view on top of the LTV mart
INSERT INTO governance.customer_ltv_masked
SELECT
    customer_id,
    lifetime_value
FROM marts.customer_ltv;
