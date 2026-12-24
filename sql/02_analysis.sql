USE supply_chain;

-- product turnover and stockouts
CREATE OR REPLACE VIEW product_performance AS
SELECT p.product_id, p.product_name, p.category, p.supplier_id,
       SUM(d.units_sold) AS units_sold,
       SUM(d.units_sold * p.unit_price) AS revenue,
       SUM(d.demand - d.units_sold) AS lost_units,
       ROUND(AVG(d.closing_stock) * p.unit_cost) AS avg_stock_value,
       ROUND(SUM(d.units_sold) / 2 / AVG(d.closing_stock), 2) AS turnover,
       ROUND(SUM(d.demand > d.units_sold) * 100 / COUNT(*), 2) AS stockout_pct
FROM daily_stock d
JOIN products p ON p.product_id = d.product_id
GROUP BY p.product_id, p.product_name, p.category, p.supplier_id, p.unit_cost;

-- supplier delivery
CREATE OR REPLACE VIEW supplier_performance AS
SELECT s.supplier_id, s.supplier_name, s.city,
       COUNT(*) AS delivered_orders,
       ROUND(SUM(o.received_date <= o.expected_date) * 100 / COUNT(*), 2) AS on_time_pct,
       ROUND(AVG(DATEDIFF(o.received_date, o.expected_date)), 2) AS avg_delay_days
FROM purchase_orders o
JOIN suppliers s ON s.supplier_id = o.supplier_id
WHERE o.received_date IS NOT NULL
GROUP BY s.supplier_id, s.supplier_name, s.city;

-- monthly sales
CREATE OR REPLACE VIEW monthly_sales AS
SELECT DATE_FORMAT(d.stock_date, '%Y-%m') AS ym, p.category,
       SUM(d.units_sold) AS units_sold,
       SUM(d.units_sold * p.unit_price) AS revenue,
       SUM(d.demand - d.units_sold) AS lost_units
FROM daily_stock d
JOIN products p ON p.product_id = d.product_id
GROUP BY ym, p.category;

-- category summary
SELECT category,
       SUM(revenue) AS revenue,
       ROUND(AVG(turnover), 2) AS avg_turnover,
       ROUND(AVG(stockout_pct), 2) AS avg_stockout_pct
FROM product_performance
GROUP BY category
ORDER BY revenue DESC;

-- slow moving products
SELECT product_name, category, turnover, avg_stock_value
FROM product_performance
WHERE turnover < 6
ORDER BY avg_stock_value DESC;

-- top 10 by stockouts
SELECT product_name, category, stockout_pct, lost_units
FROM product_performance
ORDER BY stockout_pct DESC
LIMIT 10;

-- worst suppliers
SELECT *, RANK() OVER (ORDER BY on_time_pct) AS delay_rank
FROM supplier_performance
ORDER BY on_time_pct
LIMIT 5;

-- overall numbers
SELECT ROUND(AVG(stockout_pct), 2) AS stockout_pct,
       ROUND(AVG(turnover), 2) AS avg_turnover,
       SUM(turnover < 6) AS slow_products
FROM product_performance;

SELECT ROUND(SUM(received_date <= expected_date) * 100 / COUNT(*), 2) AS on_time_pct
FROM purchase_orders
WHERE received_date IS NOT NULL;