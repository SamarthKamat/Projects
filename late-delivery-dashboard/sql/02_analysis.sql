-- Q1. How many orders are late overall?
SELECT COUNT(*) AS total_orders,
       SUM(delivery_status = 'Late') AS late_orders,
       ROUND(100.0 * AVG(delivery_status = 'Late'), 1) AS late_percent,
       ROUND(AVG(review_score), 2) AS average_rating,
       ROUND(AVG(delivery_days), 1) AS average_delivery_days,
       ROUND(SUM(order_value), 0) AS total_sales
FROM orders_clean;

-- Q2. Do late orders get worse ratings?
SELECT delivery_status,
       COUNT(*) AS orders,
       ROUND(AVG(review_score), 2) AS average_rating,
       ROUND(100.0 * SUM(review_score <= 2) / COUNT(review_score), 1) AS bad_review_percent
FROM orders_clean
GROUP BY delivery_status;

-- Q3. Which states have the highest late percentage?
-- HAVING removes small states, where a few orders can change the percentage a lot.
SELECT state_code,
       COUNT(*) AS orders,
       SUM(delivery_status = 'Late') AS late_orders,
       ROUND(100.0 * AVG(delivery_status = 'Late'), 1) AS late_percent,
       ROUND(AVG(review_score), 2) AS average_rating
FROM orders_clean
GROUP BY state_code
HAVING COUNT(*) >= 1000
ORDER BY late_percent DESC;

-- Q4. Which states have the most late orders in number?
SELECT state_code,
       SUM(delivery_status = 'Late') AS late_orders,
       ROUND(100.0 * SUM(delivery_status = 'Late')
             / (SELECT COUNT(*) FROM orders_clean WHERE delivery_status = 'Late'), 1)
             AS share_of_all_late_orders
FROM orders_clean
GROUP BY state_code
ORDER BY late_orders DESC
LIMIT 5;

-- Q5. Which months were the worst?
SELECT STRFTIME('%Y-%m', order_date) AS month,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(delivery_status = 'Late'), 1) AS late_percent
FROM orders_clean
GROUP BY month
ORDER BY month;
