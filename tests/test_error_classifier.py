"""
Unit tests for the error classifier.
Verifies that page text signals and exception types map to the right ErrorCode.
"""

import pytest
from src.errors.classifier import classify_exception, apply_error_to_task
from src.errors.exceptions import (
    OutOfWindowError, CaptchaBlockedError, ItemNotFoundError,
    LoginFailedError, NetworkError, ReturnAlreadyExistsError,
)
from src.models.return_task import ErrorCode, Platform, ReturnTask, TaskStatus


@pytest.fixture
def sample_task():
    return ReturnTask(
        row_index=2,
        platform=Platform.AMAZON,
        order_id="408-TEST-001",
        product_name="Test Product",
        sku="TEST-SKU",
        return_reason="Defective",
        return_window_end=None,
        task_status=TaskStatus.TODO,
    )


# --- Typed exceptions map through directly ---

def test_out_of_window_exception():
    code, detail = classify_exception(OutOfWindowError("SKU-X"))
    assert code == ErrorCode.OUT_OF_WINDOW
    assert "SKU-X" in detail


def test_captcha_exception():
    code, detail = classify_exception(CaptchaBlockedError())
    assert code == ErrorCode.CAPTCHA_BLOCKED


def test_item_not_found_exception():
    code, detail = classify_exception(ItemNotFoundError("ORD-1", "SKU-1"))
    assert code == ErrorCode.ITEM_NOT_FOUND


def test_login_failed_exception():
    code, detail = classify_exception(LoginFailedError("Amazon", "wrong creds"))
    assert code == ErrorCode.LOGIN_FAILED


def test_network_exception():
    code, detail = classify_exception(NetworkError("https://amazon.in", "timeout"))
    assert code == ErrorCode.NETWORK_ERROR


def test_return_already_exists():
    code, detail = classify_exception(ReturnAlreadyExistsError("SKU-A"))
    assert code == ErrorCode.RETURN_ALREADY_EXISTS


# --- Page text signals ---

def test_page_text_out_of_window():
    exc = Exception("Something went wrong")
    code, _ = classify_exception(exc, page_text="This item is no longer eligible for return")
    assert code == ErrorCode.OUT_OF_WINDOW


def test_page_text_captcha():
    exc = Exception("Unexpected page")
    code, _ = classify_exception(exc, page_text="Please solve the CAPTCHA to continue")
    assert code == ErrorCode.CAPTCHA_BLOCKED


def test_page_text_already_exists():
    exc = Exception("Unexpected page")
    code, _ = classify_exception(exc, page_text="A return request already exists for this item")
    assert code == ErrorCode.RETURN_ALREADY_EXISTS


def test_playwright_timeout():
    exc = Exception("Timeout 30000ms exceeded waiting for selector")
    code, _ = classify_exception(exc)
    assert code == ErrorCode.NETWORK_ERROR


def test_unknown_exception():
    exc = Exception("Some totally unknown error xyz")
    code, _ = classify_exception(exc)
    assert code == ErrorCode.UNKNOWN


# --- apply_error_to_task stamps the task correctly ---

def test_apply_error_marks_task(sample_task):
    apply_error_to_task(sample_task, OutOfWindowError("TEST-SKU"))
    assert sample_task.error_code == ErrorCode.OUT_OF_WINDOW
    from src.models.return_task import TaskStatus, ReturnStatus
    assert sample_task.task_status == TaskStatus.NEEDS_REVIEW
    assert sample_task.return_status == ReturnStatus.OUT_OF_WINDOW


def test_apply_error_marks_failed(sample_task):
    apply_error_to_task(sample_task, CaptchaBlockedError())
    assert sample_task.error_code == ErrorCode.CAPTCHA_BLOCKED
    from src.models.return_task import TaskStatus, ReturnStatus
    assert sample_task.task_status == TaskStatus.NEEDS_REVIEW
    assert sample_task.return_status == ReturnStatus.FAILED
