"""
Data contracts for the entire agent system.
Every field that moves between Excel, agents, and write-back lives here.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class Platform(str, Enum):
    AMAZON = "Amazon"
    FLIPKART = "Flipkart"


class ReturnStatus(str, Enum):
    PLACED = "Placed"
    FAILED = "Failed"
    OUT_OF_WINDOW = "Out of window"
    INELIGIBLE = "Ineligible"
    CAPTCHA_BLOCKED = "Captcha blocked"
    PENDING = "Pending"
    SKIPPED = "Skipped"


class TaskStatus(str, Enum):
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    DONE = "Done"
    NEEDS_REVIEW = "Needs human review"


class ErrorCode(str, Enum):
    OUT_OF_WINDOW = "OUT_OF_WINDOW"
    CAPTCHA_BLOCKED = "CAPTCHA_BLOCKED"
    ITEM_NOT_FOUND = "ITEM_NOT_FOUND"
    LOGIN_FAILED = "LOGIN_FAILED"
    NETWORK_ERROR = "NETWORK_ERROR"
    RETURN_ALREADY_EXISTS = "RETURN_ALREADY_EXISTS"
    REFUND_METHOD_UNAVAILABLE = "REFUND_METHOD_UNAVAILABLE"
    UNKNOWN = "UNKNOWN"


@dataclass
class ReturnTask:
    """One row in the Excel sheet = one line item return task."""

    # Input fields (pre-filled in Excel)
    row_index: int                      # Excel row number for write-back targeting
    platform: Platform
    order_id: str
    product_name: str
    sku: str
    return_reason: str
    return_window_end: Optional[datetime]
    task_status: TaskStatus = TaskStatus.TODO

    # Agent-written fields
    return_id: Optional[str] = None
    return_status: Optional[ReturnStatus] = None
    refund_amount: Optional[str] = None
    error_code: Optional[ErrorCode] = None
    error_detail: Optional[str] = None
    screenshot_path: Optional[str] = None
    timestamp: Optional[datetime] = None
    log_notes: str = ""

    def is_pending(self) -> bool:
        return self.task_status in (TaskStatus.TODO,)

    def is_within_window(self) -> bool:
        if self.return_window_end is None:
            return True  # unknown window → attempt and let platform decide
        return datetime.now() <= self.return_window_end

    def mark_done(self, return_id: str, return_status: ReturnStatus, refund_amount: str):
        self.return_id = return_id
        self.return_status = return_status
        self.refund_amount = refund_amount
        self.task_status = TaskStatus.DONE
        self.timestamp = datetime.now()

    def mark_failed(self, error_code: ErrorCode, detail: str):
        self.error_code = error_code
        self.error_detail = detail
        self.return_status = ReturnStatus.FAILED
        self.task_status = TaskStatus.NEEDS_REVIEW
        self.timestamp = datetime.now()

    def mark_out_of_window(self):
        self.return_status = ReturnStatus.OUT_OF_WINDOW
        self.error_code = ErrorCode.OUT_OF_WINDOW
        self.task_status = TaskStatus.NEEDS_REVIEW
        self.timestamp = datetime.now()
        self.log_notes = "Item is past its return window. Flagged for human review."
