"""
Error classifier — maps any exception to a typed ErrorCode + human-readable note.
Single place where all error routing decisions are made.
"""

import logging
from typing import Tuple

from src.models.return_task import ErrorCode, ReturnTask
from .exceptions import (
    CaptchaBlockedError,
    ItemNotFoundError,
    LoginFailedError,
    NetworkError,
    OutOfWindowError,
    ReturnAgentError,
    ReturnAlreadyExistsError,
)

logger = logging.getLogger(__name__)


# Text patterns that indicate a return window has closed
_OUT_OF_WINDOW_SIGNALS = [
    "return window",
    "return period",
    "no longer eligible",
    "not eligible for return",
    "return period has ended",
    "outside the return window",
    "past the return date",
    "cannot be returned",
    "ineligible for return",
]

# Text patterns that indicate a CAPTCHA or bot-block
_CAPTCHA_SIGNALS = [
    "captcha",
    "are you a human",
    "robot check",
    "prove you're human",
    "unusual traffic",
    "suspicious activity",
]

# Text patterns for an already-existing return
_ALREADY_EXISTS_SIGNALS = [
    "return already",
    "return request exists",
    "return request already",
    "already exists for this item",
    "already initiated",
    "duplicate return",
]


def classify_exception(exc: Exception, page_text: str = "") -> Tuple[ErrorCode, str]:
    """
    Given an exception (and optionally the page text at the time of failure),
    return (ErrorCode, human-readable detail string).
    """
    # Already typed — trust it
    if isinstance(exc, ReturnAgentError):
        return exc.code, exc.detail

    exc_str = str(exc).lower()
    combined = (exc_str + " " + page_text.lower())

    # Out of window
    if any(sig in combined for sig in _OUT_OF_WINDOW_SIGNALS):
        return ErrorCode.OUT_OF_WINDOW, "Return window has closed for this item."

    # CAPTCHA
    if any(sig in combined for sig in _CAPTCHA_SIGNALS):
        return ErrorCode.CAPTCHA_BLOCKED, "Platform CAPTCHA challenge detected."

    # Already exists
    if any(sig in combined for sig in _ALREADY_EXISTS_SIGNALS):
        return ErrorCode.RETURN_ALREADY_EXISTS, "A return was already initiated for this item."

    # Playwright network errors
    if any(t in exc_str for t in ["timeout", "navigation", "net::", "err_", "socket"]):
        return ErrorCode.NETWORK_ERROR, f"Network/navigation failure: {exc}"

    # Fallback
    return ErrorCode.UNKNOWN, f"Unclassified error: {exc}"


def apply_error_to_task(task: ReturnTask, exc: Exception, page_text: str = "") -> ReturnTask:
    """
    Classify the exception and stamp the task with the result.
    """
    code, detail = classify_exception(exc, page_text)

    if code == ErrorCode.OUT_OF_WINDOW:
        task.mark_out_of_window()
        task.error_detail = detail
    else:
        task.mark_failed(code, detail)

    logger.error(
        "Task failed: row=%d order=%s sku=%s code=%s detail=%s",
        task.row_index, task.order_id, task.sku, code, detail,
    )
    return task
