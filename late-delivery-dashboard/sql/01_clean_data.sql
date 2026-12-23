-- Goal: make one clean table with ONE ROW PER ORDER for Power BI.

DROP TABLE IF EXISTS orders_clean;

CREATE TABLE orders_clean AS

-- Step 1: an order can have many items, so add them up per order.
WITH item_totals AS (
    SELECT order_id,
           ROUND(SUM(price), 2) AS order_value
    FROM order_items
    GROUP BY order_id
),

-- Step 2: a few orders have more than one review, so take the average.
review_scores AS (
    SELECT order_id,
           AVG(review_score) AS review_score
    FROM order_reviews
    GROUP BY order_id
)

-- Step 3: join the tables and mark each order as On time or Late.
-- LEFT JOIN on reviews keeps orders that were never reviewed.
SELECT o.order_id,
       DATE(o.order_purchase_timestamp)      AS order_date,
       DATE(o.order_delivered_customer_date) AS delivered_date,
       DATE(o.order_estimated_delivery_date) AS promised_date,
       c.customer_state                      AS state_code,
       i.order_value,
       r.review_score,
       CAST(JULIANDAY(DATE(o.order_delivered_customer_date))
          - JULIANDAY(DATE(o.order_purchase_timestamp)) AS INTEGER) AS delivery_days,
       CASE WHEN DATE(o.order_delivered_customer_date)
               > DATE(o.order_estimated_delivery_date)
            THEN 'Late' ELSE 'On time' END   AS delivery_status
FROM orders o
JOIN customers c          ON c.customer_id = o.customer_id
JOIN item_totals i        ON i.order_id = o.order_id
LEFT JOIN review_scores r ON r.order_id = o.order_id

-- Step 4: keep only delivered orders with a delivery date, and only
-- full months (2016 and September 2018 onwards have very few orders).
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND DATE(o.order_purchase_timestamp) BETWEEN '2017-01-01' AND '2018-08-31';
