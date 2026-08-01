"""
Excel writer — writes agent results back to the workbook at the exact row
of each line item. Uses file-safe open/close cycle per write to avoid
corruption if the process is interrupted mid-run.
"""

import logging
import threading
from datetime import datetime
from pathlib import Path

import openpyxl

from src.models.return_task import ReturnTask

logger = logging.getLogger(__name__)

# Column map — must match reader.py
COL_TASK_STATUS = 7
COL_RETURN_ID = 8
COL_RETURN_STATUS = 9
COL_REFUND_AMOUNT = 10
COL_ERROR_CODE = 11
COL_ERROR_DETAIL = 12
COL_TIMESTAMP = 13
COL_LOG_NOTES = 14

# File-level lock so concurrent async tasks don't corrupt the file
_file_lock = threading.Lock()


def write_task_result(excel_path: Path, task: ReturnTask, sheet_name: str = "Returns") -> None:
    """
    Atomically write the result of one task back to its row in Excel.
    Safe to call from multiple coroutines — serialised via threading lock.
    """
    with _file_lock:
        try:
            wb = openpyxl.load_workbook(excel_path)
            ws = wb[sheet_name]

            row = task.row_index

            ws.cell(row=row, column=COL_TASK_STATUS).value = (
                task.task_status.value if task.task_status else ""
            )
            ws.cell(row=row, column=COL_RETURN_ID).value = task.return_id or ""
            ws.cell(row=row, column=COL_RETURN_STATUS).value = (
                task.return_status.value if task.return_status else ""
            )
            ws.cell(row=row, column=COL_REFUND_AMOUNT).value = task.refund_amount or ""
            ws.cell(row=row, column=COL_ERROR_CODE).value = (
                task.error_code.value if task.error_code else ""
            )
            ws.cell(row=row, column=COL_ERROR_DETAIL).value = task.error_detail or ""
            ws.cell(row=row, column=COL_TIMESTAMP).value = (
                task.timestamp.strftime("%Y-%m-%d %H:%M:%S") if task.timestamp else ""
            )
            ws.cell(row=row, column=COL_LOG_NOTES).value = task.log_notes or ""

            wb.save(excel_path)
            wb.close()

            logger.info(
                "Write-back OK: row=%d order=%s sku=%s status=%s",
                row, task.order_id, task.sku, task.task_status,
            )
        except Exception as exc:
            logger.error(
                "Write-back FAILED for row=%d order=%s: %s",
                task.row_index, task.order_id, exc,
            )
            raise


def write_in_progress(excel_path: Path, task: ReturnTask, sheet_name: str = "Returns") -> None:
    """Mark a row as In Progress before the agent starts working on it."""
    with _file_lock:
        try:
            wb = openpyxl.load_workbook(excel_path)
            ws = wb[sheet_name]
            ws.cell(row=task.row_index, column=COL_TASK_STATUS).value = "In Progress"
            ws.cell(
                row=task.row_index,
                column=COL_TIMESTAMP,
            ).value = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            wb.save(excel_path)
            wb.close()
        except Exception as exc:
            logger.warning("Could not mark in-progress for row %d: %s", task.row_index, exc)
