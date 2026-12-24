CREATE DATABASE supply_chain;

USE supply_chain;

SELECT COUNT(*) FROM suppliers;        -- 20
SELECT COUNT(*) FROM products;         -- 200
SELECT COUNT(*) FROM purchase_orders;  -- 4312
SELECT COUNT(*) FROM daily_stock;      -- 146500