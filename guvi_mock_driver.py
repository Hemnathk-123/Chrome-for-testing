"""
GUVI Mock WebDriver (Static HTML Fallback)
==========================================
A lightweight mock implementation of Selenium WebDriver that operates on a
local static HTML snapshot.  It is used **only** when a real Chrome binary
is not available (e.g. sandboxed CI environments) so that the pytest suite
can still validate the XPath expressions and generate the HTML report.

In a normal environment with Chrome installed, the real WebDriver is used
and the mock driver is ignored.
"""

from lxml import html
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException


class MockElement:
    """Wraps an lxml element and exposes the minimal Selenium API."""

    def __init__(self, element, tree):
        self._element = element
        self._tree = tree

    def find_element(self, by, value):
        if by != By.XPATH:
            raise ValueError("Mock driver supports XPATH only")
        # Selenium behaviour: absolute XPaths (//) search from the document root
        # even when called on an element node.
        if value.startswith("//"):
            results = self._tree.xpath(value)
        else:
            results = self._element.xpath(value)
        if not results:
            raise NoSuchElementException(
                f"XPath returned no results: {value}"
            )
        return MockElement(results[0], self._tree)

    def find_elements(self, by, value):
        if by != By.XPATH:
            raise ValueError("Mock driver supports XPATH only")
        if value.startswith("//"):
            results = self._tree.xpath(value)
        else:
            results = self._element.xpath(value)
        return [MockElement(r, self._tree) for r in results]

    @property
    def tag_name(self):
        return self._element.tag

    @property
    def text(self):
        return self._element.text_content().strip()


class MockDriver:
    """Wraps a parsed HTML tree and exposes the minimal Selenium driver API."""

    def __init__(self, html_path):
        with open(html_path, "rb") as f:
            self.tree = html.fromstring(f.read())

    def get(self, url):
        """No-op: the tree is already loaded."""
        pass

    def find_element(self, by, value):
        if by != By.XPATH:
            raise ValueError("Mock driver supports XPATH only")
        results = self.tree.xpath(value)
        if not results:
            raise NoSuchElementException(
                f"XPath returned no results: {value}"
            )
        return MockElement(results[0], self.tree)

    def find_elements(self, by, value):
        if by != By.XPATH:
            raise ValueError("Mock driver supports XPATH only")
        results = self.tree.xpath(value)
        return [MockElement(r, self.tree) for r in results]

    def quit(self):
        """No-op: nothing to close."""
        pass
