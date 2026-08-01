"""
Typed exception hierarchy for the return agent.
Every raise in the codebase uses one of these — makes error routing precise.
"""

from src.models.return_task import ErrorCode


class ReturnAgentError(Exception):
    """Base class for all agent errors."""
    def __init__(self, message: str, code: ErrorCode = ErrorCode.UNKNOWN):
        super().__init__(message)
        self.code = code
        self.detail = message


class OutOfWindowError(ReturnAgentError):
    def __init__(self, sku: str = ""):
        super().__init__(f"Item '{sku}' is outside its return window.", ErrorCode.OUT_OF_WINDOW)


class CaptchaBlockedError(ReturnAgentError):
    def __init__(self):
        super().__init__("CAPTCHA detected — session flagged as bot.", ErrorCode.CAPTCHA_BLOCKED)


class ItemNotFoundError(ReturnAgentError):
    def __init__(self, order_id: str, sku: str):
        super().__init__(
            f"SKU '{sku}' not found in order '{order_id}'.",
            ErrorCode.ITEM_NOT_FOUND,
        )


class LoginFailedError(ReturnAgentError):
    def __init__(self, platform: str, reason: str = ""):
        super().__init__(
            f"Login failed on {platform}. {reason}",
            ErrorCode.LOGIN_FAILED,
        )


class NetworkError(ReturnAgentError):
    def __init__(self, url: str = "", reason: str = ""):
        super().__init__(
            f"Network error navigating to '{url}': {reason}",
            ErrorCode.NETWORK_ERROR,
        )


class ReturnAlreadyExistsError(ReturnAgentError):
    def __init__(self, sku: str = ""):
        super().__init__(
            f"Return already exists for SKU '{sku}'.",
            ErrorCode.RETURN_ALREADY_EXISTS,
        )
