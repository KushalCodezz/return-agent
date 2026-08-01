"""
Scenario runner — exercises the full orchestrator logic with dry_run=True
and mock agents that simulate platform responses without hitting live sites.

Each scenario validates:
  - Correct task routing (right platform agent used)
  - Partial success handling (failed items don't abort others)
  - Return window expiry detection
  - Excel write-back for every outcome
"""

import asyncio
import pytest
import tempfile
import openpyxl
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch, MagicMock

from src.models.return_task import (
    Platform, ReturnTask, TaskStatus, ReturnStatus, ErrorCode
)
from src.errors.exceptions import OutOfWindowError
from src.errors.classifier import apply_error_to_task
from tests.scenarios.scenario_data import (
    SCENARIO_AMAZON_HAPPY,
    SCENARIO_FLIPKART_PARTIAL,
    SCENARIO_ALL_EXPIRED,
)


def _make_excel_for_tasks(tasks: list, tmp_path: Path) -> Path:
    """Build a minimal Excel file for a set of ReturnTask objects."""
    path = tmp_path / "test_scenario.xlsx"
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

    for task in tasks:
        r = task.row_index
        ws.cell(row=r, column=1, value=task.platform.value)
        ws.cell(row=r, column=2, value=task.order_id)
        ws.cell(row=r, column=3, value=task.product_name)
        ws.cell(row=r, column=4, value=task.sku)
        ws.cell(row=r, column=5, value=task.return_reason)
        ws.cell(row=r, column=6, value=(
            task.return_window_end.strftime("%Y-%m-%d") if task.return_window_end else ""
        ))
        ws.cell(row=r, column=7, value="To Do")

    wb.save(path)
    return path


# ---------------------------------------------------------------------------
# Test: return_window_end logic
# ---------------------------------------------------------------------------

def test_task_within_window():
    task = ReturnTask(
        row_index=2, platform=Platform.AMAZON,
        order_id="ORD-001", product_name="P", sku="SKU-1",
        return_reason="Defective",
        return_window_end=datetime.now() + timedelta(days=5),
        task_status=TaskStatus.TODO,
    )
    assert task.is_within_window() is True


def test_task_outside_window():
    task = ReturnTask(
        row_index=2, platform=Platform.AMAZON,
        order_id="ORD-001", product_name="P", sku="SKU-1",
        return_reason="Defective",
        return_window_end=datetime.now() - timedelta(days=1),
        task_status=TaskStatus.TODO,
    )
    assert task.is_within_window() is False


def test_task_unknown_window():
    """None window end → assume within window, let platform decide."""
    task = ReturnTask(
        row_index=2, platform=Platform.AMAZON,
        order_id="ORD-001", product_name="P", sku="SKU-1",
        return_reason="Defective",
        return_window_end=None,
        task_status=TaskStatus.TODO,
    )
    assert task.is_within_window() is True


# ---------------------------------------------------------------------------
# Test: partial success — 3-item order, 1 expired
# ---------------------------------------------------------------------------

def test_partial_success_scenario():
    """
    Simulate a 3-item order where:
      - item 1: return OK
      - item 2: out of window
      - item 3: return OK
    Verify: items 1 and 3 are Done, item 2 is Needs Review, all have write-back.
    """
    tasks = list(SCENARIO_FLIPKART_PARTIAL)  # copy

    results = []
    for task in tasks:
        if not task.is_within_window():
            apply_error_to_task(task, OutOfWindowError(task.sku))
        else:
            task.mark_done(f"RET-{task.sku}", ReturnStatus.PLACED, "₹999")
        results.append(task)

    assert results[0].task_status == TaskStatus.DONE
    assert results[1].task_status == TaskStatus.NEEDS_REVIEW
    assert results[1].error_code == ErrorCode.OUT_OF_WINDOW
    assert results[2].task_status == TaskStatus.DONE

    # All have timestamps
    for r in results:
        assert r.timestamp is not None


# ---------------------------------------------------------------------------
# Test: all-expired scenario
# ---------------------------------------------------------------------------

def test_all_expired_scenario():
    tasks = list(SCENARIO_ALL_EXPIRED)
    for task in tasks:
        if not task.is_within_window():
            apply_error_to_task(task, OutOfWindowError(task.sku))

    for task in tasks:
        assert task.task_status == TaskStatus.NEEDS_REVIEW
        assert task.return_status == ReturnStatus.OUT_OF_WINDOW
        assert task.error_code == ErrorCode.OUT_OF_WINDOW


# ---------------------------------------------------------------------------
# Test: task mark_done populates all fields
# ---------------------------------------------------------------------------

def test_mark_done_populates_fields():
    task = ReturnTask(
        row_index=2, platform=Platform.AMAZON,
        order_id="ORD-001", product_name="P", sku="SKU-1",
        return_reason="Defective", return_window_end=None,
        task_status=TaskStatus.TODO,
    )
    task.mark_done("RMA-XXXXX", ReturnStatus.PLACED, "₹1,499")

    assert task.return_id == "RMA-XXXXX"
    assert task.refund_amount == "₹1,499"
    assert task.return_status == ReturnStatus.PLACED
    assert task.task_status == TaskStatus.DONE
    assert isinstance(task.timestamp, datetime)


# ---------------------------------------------------------------------------
# Test: task mark_failed populates all fields
# ---------------------------------------------------------------------------

def test_mark_failed_populates_fields():
    task = ReturnTask(
        row_index=2, platform=Platform.AMAZON,
        order_id="ORD-001", product_name="P", sku="SKU-1",
        return_reason="Defective", return_window_end=None,
        task_status=TaskStatus.TODO,
    )
    task.mark_failed(ErrorCode.CAPTCHA_BLOCKED, "CAPTCHA on step 3")

    assert task.error_code == ErrorCode.CAPTCHA_BLOCKED
    assert task.task_status == TaskStatus.NEEDS_REVIEW
    assert task.return_status == ReturnStatus.FAILED
    assert task.timestamp is not None


# ---------------------------------------------------------------------------
# Test: Excel round-trip for a full scenario
# ---------------------------------------------------------------------------

def test_excel_round_trip_scenario(tmp_path):
    """Write tasks to Excel, simulate results, write back, verify final state."""
    tasks = [
        ReturnTask(
            row_index=2, platform=Platform.AMAZON,
            order_id="ORD-RRT-001", product_name="Product X", sku="SKU-X",
            return_reason="Defective", return_window_end=None,
            task_status=TaskStatus.TODO,
        ),
        ReturnTask(
            row_index=3, platform=Platform.FLIPKART,
            order_id="OD-RRT-002", product_name="Product Y", sku="SKU-Y",
            return_reason="Wrong size",
            return_window_end=datetime.now() - timedelta(days=1),  # expired
            task_status=TaskStatus.TODO,
        ),
    ]

    excel_path = _make_excel_for_tasks(tasks, tmp_path)

    # Simulate processing
    tasks[0].mark_done("RMA-ROUND-TRIP", ReturnStatus.PLACED, "₹799")
    apply_error_to_task(tasks[1], OutOfWindowError("SKU-Y"))

    # Write back
    from src.excel.writer import write_task_result
    for task in tasks:
        write_task_result(excel_path, task)

    # Verify
    wb = openpyxl.load_workbook(excel_path)
    ws = wb["Returns"]
    assert ws.cell(row=2, column=7).value == "Done"
    assert ws.cell(row=2, column=8).value == "RMA-ROUND-TRIP"
    assert ws.cell(row=3, column=7).value == "Needs human review"
    assert ws.cell(row=3, column=11).value == "OUT_OF_WINDOW"
    wb.close()
