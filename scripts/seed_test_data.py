"""
Seed realistic test data into data/returns.xlsx for a live demo run.
5 rows: 3 Amazon + 2 Flipkart, one with an expired window.
"""

import openpyxl
from datetime import datetime, timedelta
from pathlib import Path

path = Path("data/returns.xlsx")

wb = openpyxl.load_workbook(path)
ws = wb["Returns"]

# Clear any existing data rows
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    for cell in row:
        cell.value = None

def d(offset):
    return (datetime.now() + timedelta(days=offset)).strftime("%Y-%m-%d")

rows = [
    # Platform    Order ID                  Product Name                 SKU              Reason                  Window   Status
    ["Amazon",   "408-3946750-4712345",    "boAt Rockerz 255 Pro",     "BOAT-255PRO-B",  "Defective item",       d(8),   "To Do"],
    ["Amazon",   "408-3946750-4712345",    "boAt Bassheads 100",       "BOAT-BH100-W",   "Wrong item received",  d(-3),  "To Do"],  # EXPIRED
    ["Amazon",   "408-7821034-9056123",    "Anker PowerCore 10000",    "ANKER-PC10K",    "Not as described",     d(5),   "To Do"],
    ["Flipkart", "OD112345678901234",      "Nike Air Max 270",         "NK-AM270-10UK",  "Wrong size",           d(6),   "To Do"],
    ["Flipkart", "OD112345678901234",      "Nike Dri-FIT T-Shirt M",   "NK-DFIT-M-BLK",  "Damaged in transit",   d(4),   "To Do"],
]

for i, row in enumerate(rows, 2):
    for j, val in enumerate(row, 1):
        ws.cell(row=i, column=j, value=val)

wb.save(path)
print(f"Seeded {len(rows)} test rows into {path}")
print()
today = datetime.now().date()
for r in rows:
    window_date = datetime.strptime(r[5], "%Y-%m-%d").date()
    status = "** EXPIRED - will be flagged **" if window_date < today else "OK"
    print(f"  [{r[0]:8s}] {r[2]:<32s} | Window: {r[5]}  [{status}]")
