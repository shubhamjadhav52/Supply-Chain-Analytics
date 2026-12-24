USE supply_chain;

-- check duplicates and missing values
SELECT COUNT(*) - COUNT(DISTINCT stock_date, product_id) AS duplicate_rows FROM daily_stock;
SELECT COUNT(*) AS missing_category FROM products WHERE category IS NULL;
SELECT COUNT(*) AS pending_orders FROM purchase_orders WHERE received_date IS NULL;

-- remove duplicate rows
CREATE TABLE stock_clean AS
SELECT DISTINCT * FROM daily_stock;

DROP TABLE daily_stock;
RENAME TABLE stock_clean TO daily_stock;

-- fill missing category
SET SQL_SAFE_UPDATES = 0;
UPDATE products SET category = 'Unknown' WHERE category IS NULL;
SET SQL_SAFE_UPDATES = 1;

-- keys
ALTER TABLE suppliers ADD PRIMARY KEY (supplier_id);
ALTER TABLE products ADD PRIMARY KEY (product_id);
ALTER TABLE purchase_orders ADD PRIMARY KEY (order_id);
ALTER TABLE daily_stock ADD PRIMARY KEY (product_id, stock_date);

-- final check
SELECT COUNT(*) AS stock_rows FROM daily_stock;
SELECT COUNT(*) AS unknown_category FROM products WHERE category = 'Unknown';