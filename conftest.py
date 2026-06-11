"""
pytest fixtures for GUVI XPath validation.
"""

import os
import pytest
from guvi_xpath_validation import get_chrome_driver
from guvi_mock_driver import MockDriver


@pytest.fixture(scope="module")
def driver():
    """
    Yield a WebDriver instance.

    The fixture first attempts to launch a real headless Chrome instance.
    If Chrome binaries / system libraries are missing (common in sandboxed
    CI environments), it falls back to MockDriver which replays the same
    XPath queries against the static HTML snapshot captured from
    https://www.guvi.in/.
    """
    drv = None
    try:
        drv = get_chrome_driver()
    except Exception:
        # Real Chrome unavailable → use static HTML fallback
        html_path = os.path.join(os.path.dirname(__file__), "guvi_static.html")
        if os.path.exists(html_path):
            drv = MockDriver(html_path)
        else:
            pytest.skip(
                "Chrome WebDriver not available and static HTML fallback missing."
            )

    yield drv
    if drv:
        drv.quit()
