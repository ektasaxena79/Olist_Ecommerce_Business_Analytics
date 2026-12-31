-- ==========================================
-- E-COMMERCE SALES AND BUSINESS ANALYSIS
-- Project: Olist E-Commerce Analytics
-- ==========================================

-- 1. Total number of orders
SELECT COUNT(*)
FROM olist_orders_dataset;

-- 2. Total delivered orders
SELECT COUNT(*)
FROM olist_orders_dataset
WHERE order_status = 'delivered';

-- 3. Latest 10 orders
SELECT
    order_id,
    order_status,
    order_purchase_timestamp
FROM olist_orders_dataset
ORDER BY order_purchase_timestamp DESC
LIMIT 10;

-- 4. Orders by status
SELECT
    order_status,
    COUNT(*) AS total_orders
FROM olist_orders_dataset
GROUP BY order_status
ORDER BY total_orders DESC;

-- 5. Monthly order trend
SELECT
    strftime('%Y-%m', order_purchase_timestamp) AS order_month,
    COUNT(*) AS total_orders
FROM olist_orders_dataset
GROUP BY order_month
ORDER BY order_month;

-- 6. Total recorded payment value
SELECT
    ROUND(SUM(payment_value), 2) AS total_revenue
FROM olist_order_payments_dataset;

-- 7. Average order value
SELECT
    ROUND(
        SUM(payment_value) / COUNT(DISTINCT order_id), 2
    ) AS average_order_value
FROM olist_order_payments_dataset;

-- 8. Top 10 best-selling products
SELECT
    product_id,
    COUNT(*) AS total_sold
FROM olist_order_items_dataset
GROUP BY product_id
ORDER BY total_sold DESC
LIMIT 10;

-- 9. Top 10 product categories
SELECT
    p.product_category_name,
    COUNT(*) AS total_items_sold
FROM olist_order_items_dataset AS oi
JOIN olist_products_dataset AS p
    ON oi.product_id = p.product_id
GROUP BY p.product_category_name
ORDER BY total_items_sold DESC
LIMIT 10;

-- 11. Top 10 customers by spending

SELECT
    c.customer_unique_id,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.payment_value), 2) AS total_spent
FROM olist_customers_dataset AS c
JOIN olist_orders_dataset AS o
    ON c.customer_id = o.customer_id
JOIN olist_order_payments_dataset AS p
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
ORDER BY total_spent DESC
LIMIT 10;

-- 12. Average delivery time in days

SELECT
    ROUND(
        AVG(
            julianday(order_delivered_customer_date) -
            julianday(order_purchase_timestamp)
        ), 2
    ) AS average_delivery_days
FROM olist_orders_dataset
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL;

-- 13. On-time vs late deliveries

SELECT
    CASE
        WHEN order_delivered_customer_date <=
             order_estimated_delivery_date
        THEN 'On Time'
        ELSE 'Late'
    END AS delivery_status,

    COUNT(*) AS total_orders

FROM olist_orders_dataset

WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_estimated_delivery_date IS NOT NULL

GROUP BY delivery_status
ORDER BY total_orders DESC;

-- 14. Customer review score analysis

SELECT
    review_score,
    COUNT(*) AS total_reviews
FROM olist_order_reviews_dataset
GROUP BY review_score
ORDER BY review_score DESC;

-- 15. Delivery performance vs customer reviews

SELECT
    CASE
        WHEN o.order_delivered_customer_date >
             o.order_estimated_delivery_date
        THEN 'Late'
        ELSE 'On Time'
    END AS delivery_status,

    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(*) AS total_reviews

FROM olist_orders_dataset AS o

JOIN olist_order_reviews_dataset AS r
    ON o.order_id = r.order_id

WHERE o.order_status = 'delivered'
AND o.order_delivered_customer_date IS NOT NULL
AND o.order_estimated_delivery_date IS NOT NULL

GROUP BY delivery_status;

-- 16. Late delivery percentage

SELECT
    COUNT(*) AS total_delivered_orders,

    SUM(
        CASE
            WHEN order_delivered_customer_date >
                 order_estimated_delivery_date
            THEN 1
            ELSE 0
        END
    ) AS late_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN order_delivered_customer_date >
                     order_estimated_delivery_date
                THEN 1
                ELSE 0
            END
        ) / COUNT(*), 2
    ) AS late_delivery_percentage

FROM olist_orders_dataset

WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_estimated_delivery_date IS NOT NULL;

-- 17. Payment method analysis

SELECT
    payment_type,
    COUNT(*) AS total_transactions,
    ROUND(SUM(payment_value), 2) AS total_payment_value
FROM olist_order_payments_dataset
GROUP BY payment_type
ORDER BY total_transactions DESC;

-- 18. Orders by customer state

SELECT
    c.customer_state,
    COUNT(o.order_id) AS total_orders
FROM olist_customers_dataset AS c
JOIN olist_orders_dataset AS o
    ON c.customer_id = o.customer_id
GROUP BY c.customer_state
ORDER BY total_orders DESC
LIMIT 10;

-- 19. Average shipping cost by product category

SELECT
    p.product_category_name,
    ROUND(AVG(oi.freight_value), 2) AS average_shipping_cost,
    COUNT(*) AS total_items
FROM olist_order_items_dataset AS oi
JOIN olist_products_dataset AS p
    ON oi.product_id = p.product_id
GROUP BY p.product_category_name
ORDER BY average_shipping_cost DESC
LIMIT 10;

-- 20. Monthly revenue analysis

SELECT
    strftime('%Y-%m', o.order_purchase_timestamp) AS order_month,
    ROUND(SUM(p.payment_value), 2) AS monthly_revenue
FROM olist_orders_dataset AS o
JOIN olist_order_payments_dataset AS p
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY order_month
ORDER BY order_month;

-- 21. Monthly order growth analysis

WITH monthly_orders AS (
    SELECT
        strftime('%Y-%m', order_purchase_timestamp) AS order_month,
        COUNT(*) AS total_orders
    FROM olist_orders_dataset
    GROUP BY order_month
)

SELECT
    order_month,
    total_orders,
    LAG(total_orders) OVER (
        ORDER BY order_month
    ) AS previous_month_orders,

    total_orders - LAG(total_orders) OVER (
        ORDER BY order_month
    ) AS order_difference

FROM monthly_orders
ORDER BY order_month;

-- 22. Repeat customer analysis

WITH customer_orders AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM olist_customers_dataset AS c
    JOIN olist_orders_dataset AS o
        ON c.customer_id = o.customer_id
    GROUP BY customer_unique_id
)

SELECT
    COUNT(*) AS repeat_customers
FROM customer_orders
WHERE total_orders > 1;

-- 23. Repeat customer percentage

WITH customer_orders AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS total_orders
    FROM olist_customers_dataset
    JOIN olist_orders_dataset
        USING (customer_id)
    GROUP BY customer_unique_id
)

SELECT
    COUNT(*) AS total_customers,

    SUM(CASE
        WHEN total_orders > 1 THEN 1
        ELSE 0
    END) AS repeat_customers,

    ROUND(
        100.0 * SUM(CASE
            WHEN total_orders > 1 THEN 1
            ELSE 0
        END) / COUNT(*), 2
    ) AS repeat_customer_percentage

FROM customer_orders;

-- 24. Payment installment analysis

SELECT
    payment_installments,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(AVG(payment_value), 2) AS average_payment
FROM olist_order_payments_dataset
GROUP BY payment_installments
ORDER BY payment_installments;

-- 25. Top 10 cities by payment value

SELECT
    c.customer_city,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.payment_value), 2) AS total_payment_value

FROM olist_customers_dataset AS c

JOIN olist_orders_dataset AS o
    ON c.customer_id = o.customer_id

JOIN olist_order_payments_dataset AS p
    ON o.order_id = p.order_id

GROUP BY c.customer_city
ORDER BY total_payment_value DESC
LIMIT 10;

