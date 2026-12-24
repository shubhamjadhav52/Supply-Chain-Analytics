from getpass import getpass

import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=getpass("MySQL password: "),
    host="localhost",
    database="supply_chain",
)
engine = create_engine(url)

products = pd.read_sql("SELECT * FROM product_performance ORDER BY product_id", engine)
suppliers = pd.read_sql("SELECT * FROM supplier_performance ORDER BY on_time_pct", engine)
monthly = pd.read_sql(
    "SELECT ym, SUM(revenue) AS revenue, SUM(lost_units) AS lost_units "
    "FROM monthly_sales GROUP BY ym ORDER BY ym", engine)

path = "excel/Supply_Chain_Report.xlsx"
with pd.ExcelWriter(path, engine="openpyxl") as writer:
    summary = writer.book.create_sheet("Summary")
    products.to_excel(writer, sheet_name="Products", index=False)
    suppliers.to_excel(writer, sheet_name="Suppliers", index=False)
    monthly.to_excel(writer, sheet_name="Monthly", index=False)

    p = len(products) + 1
    s = len(suppliers) + 1
    rows = [
        ("Slow moving limit (turnover)", 6),
        ("Total revenue", f"=SUM(Products!F2:F{p})"),
        ("Average turnover", f"=AVERAGE(Products!I2:I{p})"),
        ("Average stockout %", f"=AVERAGE(Products!J2:J{p})"),
        ("Slow moving products", f'=COUNTIF(Products!I2:I{p},"<"&B1)'),
        ("On time delivery %",
         f"=SUMPRODUCT(Suppliers!D2:D{s},Suppliers!E2:E{s})/SUM(Suppliers!D2:D{s})"),
    ]
    for row in rows:
        summary.append(row)

    summary.append([])
    summary.append(["Category", "Revenue", "Lost units", "Stock value"])
    for i, cat in enumerate(sorted(products["category"].unique()), start=9):
        summary.append([cat] + [
            f"=SUMIFS(Products!{c}2:{c}{p},Products!C2:C{p},A{i})" for c in "FGH"])
    last = summary.max_row

    chart = BarChart()
    chart.title = "Revenue by category"
    chart.add_data(Reference(summary, min_col=2, min_row=8, max_row=last), titles_from_data=True)
    chart.set_categories(Reference(summary, min_col=1, min_row=9, max_row=last))
    chart.legend = None
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    summary.add_chart(chart, "F2")

    for ws in writer.book.worksheets:
        for line in ws.iter_rows():
            for cell in line:
                cell.font = Font(name="Arial")
                if isinstance(cell.value, (int, float)) or str(cell.value).startswith("="):
                    cell.number_format = "#,##0"
        for col in "ABCDEFGHIJ":
            ws.column_dimensions[col].width = 18
    for ws, col in [(writer.book["Products"], "IJ"), (writer.book["Suppliers"], "EF"),
                    (summary, "B")]:
        for c in col:
            for cell in ws[c][1:]:
                if ws is not summary or cell.row in (3, 4, 6):
                    cell.number_format = "0.00"
    summary.column_dimensions["A"].width = 32
    summary["B1"].font = Font(name="Arial", color="0000FF")
    for ws, r in [(summary, 8), (writer.book["Products"], 1),
                  (writer.book["Suppliers"], 1), (writer.book["Monthly"], 1)]:
        for cell in ws[r]:
            if cell.value:
                cell.font = Font(name="Arial", bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="14213D")

print("saved", path)