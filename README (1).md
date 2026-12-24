# Supply Chain & Inventory Performance Analytics

This project looks at inventory turnover, stockouts, supplier delivery and slow-moving products.
The data is synthetic and generated with Python: 20 suppliers, 200 products, 4,312 purchase orders and about 1.46 lakh daily stock records for 2024 and 2025.

## What I did
- Loaded the data into MySQL using Python and SQLAlchemy
- Removed 300 duplicate stock rows and filled 8 missing categories
- Wrote SQL views for product, supplier and monthly performance
- Made an Excel report with formulas and a chart using openpyxl
- Built a 3 page Power BI dashboard

## Results
- Total revenue about ₹313 crore, with Safety the top category (about ₹88 crore)
- Average inventory turnover 18.26 times a year
- Average stockout rate 1.79%
- 31 slow-moving products (turnover below 6)
- 76.82% of delivered orders arrived on time

## Dashboard
![Overview](screenshots/overview.png)
![Inventory](screenshots/inventory.png)
![Suppliers](screenshots/suppliers.png)

## How to run
1. `pip install -r requirements.txt`
2. Create the database using `sql/00_create_database.sql`
3. `python scripts/01_generate_data.py`
4. `python scripts/02_load_data.py`
5. Run `sql/01_cleaning.sql` and `sql/02_analysis.sql`
6. `python scripts/03_excel_report.py`
7. Open `powerbi/SupplyChain_Dashboard.pbix`

## Tools
Python, Pandas, SQLAlchemy, openpyxl, MySQL, Excel, Power BI, Git
