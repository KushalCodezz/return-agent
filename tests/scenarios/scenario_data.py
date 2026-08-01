"""
Canonical test scenarios covering every execution path.
Each scenario is a list of ReturnTask objects + expected outcome.
Used by the scenario runner to verify agent logic without hitting live platforms.
"""

from datetime import datetime, timedelta
from src.models.return_task import Platform, ReturnTask, TaskStatus, ReturnStatus, ErrorCode


def _days_from_now(n: int) -> datetime:
    return datetime.now() + timedelta(days=n)


# ---------------------------------------------------------------------------
# Scenario 1: Happy path — Amazon, single item, within window
# ---------------------------------------------------------------------------
SCENARIO_AMAZON_HAPPY = [
    ReturnTask(
        row_index=2,
        platform=Platform.AMAZON,
        order_id="408-1234567-8901234",
        product_name="boAt Rockerz 255 Sports Earphones",
        sku="BOAT-RK255-BLK",
        return_reason="Defective item",
        return_window_end=_days_from_now(5),
        task_status=TaskStatus.TODO,
    )
]
SCENARIO_AMAZON_HAPPY_EXPECTED = {
    "task_status": TaskStatus.DONE,
    "return_status": ReturnStatus.PLACED,
}


# ---------------------------------------------------------------------------
# Scenario 2: Partial success — Flipkart order with 3 items, 1 out-of-window
# ---------------------------------------------------------------------------
SCENARIO_FLIPKART_PARTIAL = [
    ReturnTask(
        row_index=3,
        platform=Platform.FLIPKART,
        order_id="OD123456789012345",
        product_name="Nike Air Max 270",
        sku="NK-AM270-9UK",
        return_reason="Wrong size",
        return_window_end=_days_from_now(3),
        task_status=TaskStatus.TODO,
    ),
    ReturnTask(
        row_index=4,
        platform=Platform.FLIPKART,
        order_id="OD123456789012345",
        product_name="Nike Dri-FIT T-Shirt",
        sku="NK-DFIT-M-BLK",
        return_reason="Wrong size",
        return_window_end=_days_from_now(-2),  # EXPIRED
        task_status=TaskStatus.TODO,
    ),
    ReturnTask(
        row_index=5,
        platform=Platform.FLIPKART,
        order_id="OD123456789012345",
        product_name="Nike Sports Socks 3-Pack",
        sku="NK-SOC-3PK-WHT",
        return_reason="Not as described",
        return_window_end=_days_from_now(7),
        task_status=TaskStatus.TODO,
    ),
]
SCENARIO_FLIPKART_PARTIAL_EXPECTED = [
    {"sku": "NK-AM270-9UK",    "task_status": TaskStatus.DONE,         "return_status": ReturnStatus.PLACED},
    {"sku": "NK-DFIT-M-BLK",  "task_status": TaskStatus.NEEDS_REVIEW, "return_status": ReturnStatus.OUT_OF_WINDOW},
    {"sku": "NK-SOC-3PK-WHT", "task_status": TaskStatus.DONE,         "return_status": ReturnStatus.PLACED},
]


# ---------------------------------------------------------------------------
# Scenario 3: Multi-platform order — Amazon + Flipkart items
# ---------------------------------------------------------------------------
SCENARIO_MULTI_PLATFORM = [
    ReturnTask(
        row_index=6,
        platform=Platform.AMAZON,
        order_id="408-9876543-2109876",
        product_name="Samsung Galaxy Buds2",
        sku="SAM-GB2-WHT",
        return_reason="Not satisfied with product",
        return_window_end=_days_from_now(10),
        task_status=TaskStatus.TODO,
    ),
    ReturnTask(
        row_index=7,
        platform=Platform.FLIPKART,
        order_id="OD987654321098765",
        product_name="Puma Running Shoes",
        sku="PUMA-RS-10UK-BLU",
        return_reason="Damaged in transit",
        return_window_end=_days_from_now(4),
        task_status=TaskStatus.TODO,
    ),
]

# ---------------------------------------------------------------------------
# Scenario 4: All items out of window
# ---------------------------------------------------------------------------
SCENARIO_ALL_EXPIRED = [
    ReturnTask(
        row_index=8,
        platform=Platform.AMAZON,
        order_id="408-0000000-0000000",
        product_name="Old Product A",
        sku="OLD-PROD-A",
        return_reason="Changed mind",
        return_window_end=_days_from_now(-10),
        task_status=TaskStatus.TODO,
    ),
    ReturnTask(
        row_index=9,
        platform=Platform.AMAZON,
        order_id="408-0000000-0000000",
        product_name="Old Product B",
        sku="OLD-PROD-B",
        return_reason="Changed mind",
        return_window_end=_days_from_now(-5),
        task_status=TaskStatus.TODO,
    ),
]

# ---------------------------------------------------------------------------
# Scenario 5: CAPTCHA hit mid-flow
# ---------------------------------------------------------------------------
SCENARIO_CAPTCHA = [
    ReturnTask(
        row_index=10,
        platform=Platform.AMAZON,
        order_id="408-CAPTCHA-TRIGGER",
        product_name="Test Product CAPTCHA",
        sku="TEST-CAPTCHA",
        return_reason="Defective",
        return_window_end=_days_from_now(5),
        task_status=TaskStatus.TODO,
    )
]
