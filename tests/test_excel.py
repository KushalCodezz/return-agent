"""
Unit tests for the Excel I/O layer.
No browser — pure file I/O testing.
"""

import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import openpyxl

from src.excel.reader import load_pending_tasks, create_template
from src.excel.writer import write_task_result, write_in_progress
from src.models.return_task import (
    Platform, ReturnTask, TaskStatus, ReturnStatus, ErrorCode
)


@pytest.fixture
def temp_excel(tmp_path) -> Path:
    """Creates a temporary Excel file with 3 test rows."""
    path = tmp_path / "test_returns.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Returns"

    headers = [
        "Platform", "Order ID", "Product Name", "SKU", "Return Reason",
        "Return Window End", "Task Status", "Return ID", "Return Status",
        "Refund Amount", "Error Code", "Error Detail", "Timestamp", "Log Notes",
    ]
    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)

    rows = [
        ["Amazon",   "408-111-2222", "Product A", "SKU-A", "Defective", "2026-12-01", "To Do",  "", "", "", "", "", "", ""],
        ["Flipkart", "OD-333-4444",  "Product B", "SKU-B", "Wrong size","2026-09-01", "To Do",  "", "", "", "", "", "", ""],
        ["Amazon",   "408-555-6666", "Product C", "SKU-C", "Not needed","2026-07-01", "Done",   "", "", "", "", "", "", ""],
    ]
    for r_idx, row in enumerate(rows, 2):
        for c_idx, val in enumerate(row, 1):
            ws.cell(row=r_idx, column=c_idx, value=val)

    wb.save(path)
    return path


def test_load_returns_only_pending(temp_excel):
    """Only rows with status 'To Do' are returned — 'Done' rows skipped."""
    tasks = load_pending_tasks(temp_excel)
    assert len(tasks) == 2
    skus = [t.sku for t in tasks]
    assert "SKU-A" in skus
    assert "SKU-B" in skus
    assert "SKU-C" not in skus  # Done row excluded


def test_platform_parsed_correctly(temp_excel):
    tasks = load_pending_tasks(temp_excel)
    platforms = {t.sku: t.platform for t in tasks}
    assert platforms["SKU-A"] == Platform.AMAZON
    assert platforms["SKU-B"] == Platform.FLIPKART


def test_write_back_done(temp_excel):
    tasks = load_pending_tasks(temp_excel)
    task = tasks[0]
    task.mark_done("RMA-12345", ReturnStatus.PLACED, "₹1,299")

    write_task_result(temp_excel, task)

    wb = openpyxl.load_workbook(temp_excel)
    ws = wb["Returns"]
    row = task.row_index
    assert ws.cell(row=row, column=7).value == "Done"
    assert ws.cell(row=row, column=8).value == "RMA-12345"
    assert ws.cell(row=row, column=9).value == "Placed"
    assert ws.cell(row=row, column=10).value == "₹1,299"
    wb.close()


def test_write_back_failed(temp_excel):
    tasks = load_pending_tasks(temp_excel)
    task = tasks[1]
    task.mark_failed(ErrorCode.OUT_OF_WINDOW, "Return window closed")

    write_task_result(temp_excel, task)

    wb = openpyxl.load_workbook(temp_excel)
    ws = wb["Returns"]
    row = task.row_index
    assert ws.cell(row=row, column=7).value == "Needs human review"
    assert ws.cell(row=row, column=11).value == "OUT_OF_WINDOW"
    wb.close()


def test_write_in_progress(temp_excel):
    tasks = load_pending_tasks(temp_excel)
    task = tasks[0]
    write_in_progress(temp_excel, task)

    wb = openpyxl.load_workbook(temp_excel)
    ws = wb["Returns"]
    assert ws.cell(row=task.row_index, column=7).value == "In Progress"
    wb.close()


def test_create_template(tmp_path):
    path = tmp_path / "template.xlsx"
    create_template(path)
    assert path.exists()
    tasks = load_pending_tasks(path)
    assert len(tasks) == 1  # the sample row
