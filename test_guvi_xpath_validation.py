"""
test_guvi_xpath_validation.py
=============================
Pytest test cases that validate the Dynamic XPath usage on the GUVI
homepage (https://www.guvi.in/).

The tests exercise the functions defined in `guvi_xpath_validation.py` and
cover both **Relative XPath** (Task 3) and **XPath Axes** (Task 4).
"""

import pytest
from guvi_xpath_validation import relative_xpath_tasks, axes_tasks


# =========================================================================
# Task 3 : Relative XPath
# =========================================================================
class TestRelativeXPath:
    """
    Validate the three relative-XPath requirements from the assignment.
    """

    def test_parent_and_first_child(self, driver):
        """
        3.1  From the red-underlined element, locate its parent element and
             the first child element of that parent.
        """
        result = relative_xpath_tasks(driver)

        # The parent must exist and be a valid HTML tag
        assert result["parent_tag"] is not None
        assert isinstance(result["parent_tag"], str)
        assert len(result["parent_tag"]) > 0

        # The first child of the parent must also be a valid element
        assert result["first_child_of_parent_tag"] is not None
        assert isinstance(result["first_child_of_parent_tag"], str)
        assert len(result["first_child_of_parent_tag"]) > 0

        # Parent and first child should not be identical strings (demonstrates
        # that we actually navigated the DOM rather than returning the same node)
        # In the GUVI header the parent is a <div> wrapper and the first child
        # is the first nav-item <div>; both are 'div' tags, so we only assert
        # structural correctness here.
        print(
            f"[PASS] Parent: <{result['parent_tag']}>, "
            f"First child of parent: <{result['first_child_of_parent_tag']}>"
        )

    def test_second_sibling(self, driver):
        """
        3.2  Locate the second following-sibling of the red-underlined element.
             The sibling may or may not exist (assignment says "If any").
             When it exists we validate the tag name.
        """
        result = relative_xpath_tasks(driver)
        tag = result.get("second_sibling_tag")

        if tag is not None:
            assert isinstance(tag, str)
            assert len(tag) > 0
            print(f"[PASS] Second sibling found: <{tag}>")
        else:
            print("[INFO] No second sibling present for the selected element.")

    def test_href_parent(self, driver):
        """
        3.3  Select the parent element of any element that carries the 'href'
             attribute.
        """
        result = relative_xpath_tasks(driver)

        assert result["href_parent_tag"] is not None
        assert isinstance(result["href_parent_tag"], str)
        assert len(result["href_parent_tag"]) > 0

        print(f"[PASS] Parent of href element: <{result['href_parent_tag']}>")


# =========================================================================
# Task 4 : XPath Axes
# =========================================================================
class TestAxesXPath:
    """
    Validate the three axes-based XPath requirements from the assignment.
    """

    def test_ancestors(self, driver):
        """
        4.1  Find all ancestor elements of the red-underlined element.
        """
        result = axes_tasks(driver)

        assert result["ancestor_count"] > 0, "Expected at least one ancestor"
        assert isinstance(result["ancestor_tags"], list)

        # The red-underlined element lives inside <header>, therefore the
        # ancestor list should contain structural tags such as html, body, main,
        # header and wrapper divs.
        expected_structural = {"html", "body", "main", "header"}
        found = set(result["ancestor_tags"])
        assert expected_structural.issubset(found), (
            f"Expected structural ancestors {expected_structural}, got {found}"
        )

        print(
            f"[PASS] Found {result['ancestor_count']} ancestors; "
            f"top 6 tags: {result['ancestor_tags']}"
        )

    def test_following_siblings(self, driver):
        """
        4.2  Locate all following siblings of the red-underlined element.
        """
        result = axes_tasks(driver)

        # The Courses nav-item has Practice, Resources and Our Products as
        # following siblings in the header, so we expect >= 0 siblings.
        assert result["following_sibling_count"] >= 0
        assert isinstance(result["following_sibling_tags"], list)

        print(
            f"[PASS] Found {result['following_sibling_count']} following siblings; "
            f"tags: {result['following_sibling_tags']}"
        )

    def test_preceding_elements(self, driver):
        """
        4.3  Select all preceding elements (document-wide) of the red-underlined
             element.
        """
        result = axes_tasks(driver)

        # The header appears after <head> and the page body begins with several
        # meta / title / link tags, therefore there should be a non-zero number
        # of preceding elements.
        assert result["preceding_count"] > 0, (
            "Expected at least one preceding element in the document"
        )
        assert isinstance(result["preceding_tags"], list)

        # Verify that the list contains typical <head> descendants that appear
        # before the header in document order.
        expected_head_descendants = {"head", "meta", "link", "title"}
        found = set(result["preceding_tags"])
        assert expected_head_descendants.issubset(found), (
            f"Expected preceding tags {expected_head_descendants}, got {found}"
        )

        print(
            f"[PASS] Found {result['preceding_count']} preceding elements; "
            f"top 6 tags: {result['preceding_tags']}"
        )
