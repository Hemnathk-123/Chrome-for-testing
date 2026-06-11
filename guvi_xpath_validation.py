"""
GUVI Dynamic XPath Validation
==============================
This script demonstrates the usage of Dynamic XPath (Relative XPath & Axes)
on the GUVI web application (https://www.guvi.in/).

Tasks Covered:
  3. Relative XPath
       - Identify the red-underlined navigation element, locate its parent
         and the first child of that parent.
       - Locate the second sibling of the red-underlined element.
       - Select the parent element of an element that contains the 'href' attribute.
  4. Axes
       - Find all ancestor elements of the red-underlined element.
       - Locate all following siblings of the red-underlined element.
       - Select all preceding elements of the red-underlined element.

Code Hygiene:
  - Proper function names & docstrings.
  - Descriptive comments for every XPath strategy.
  - WebDriverWait for stable element synchronization.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import time

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
BASE_URL = "https://www.guvi.in/"

# XPath for the red-underlined navigation item (Courses menu in the header).
# The navigation is rendered inside <header> and the visible text "Courses"
# lives inside a <p> tag. We traverse two levels up to reach the container
# (<div class="group relative cursor-pointer">) that represents the entire
# menu item shown in the UI.
RED_ELEMENT_XPATH = (
    "//header//p[contains(text(),'Courses')]"
    "/parent::div"
    "/parent::div"
)

# Max wait time for explicit waits (seconds)
EXPLICIT_WAIT = 20


def get_chrome_driver():
    """
    Initialise and return a headless Chrome WebDriver.

    The function attempts to use Chrome-For-Testing binaries if they are
    present in the workspace (./chrome_for_testing/...) otherwise it falls
    back to the system Chrome installation.
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
    )

    base_dir = os.path.dirname(os.path.abspath(__file__))
    chrome_binary = os.path.join(
        base_dir, "chrome_for_testing", "chrome-linux64", "chrome"
    )
    chromedriver_binary = os.path.join(
        base_dir, "chrome_for_testing", "chromedriver-linux64", "chromedriver"
    )

    service = None
    if os.path.exists(chromedriver_binary):
        service = Service(executable_path=chromedriver_binary)
    if os.path.exists(chrome_binary):
        chrome_options.binary_location = chrome_binary

    if service:
        driver = webdriver.Chrome(service=service, options=chrome_options)
    else:
        driver = webdriver.Chrome(options=chrome_options)

    return driver


# =========================================================================
# Task 3 : Relative XPath
# =========================================================================
def relative_xpath_tasks(driver):
    """
    Execute relative-XPath tasks on the GUVI homepage.

    Returns a dict with the tag names of the located elements so that the
    caller can run assertions or print diagnostics.
    """
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, EXPLICIT_WAIT)

    # -------------------------------------------------------------------
    # 3.1  Locate the red-underlined element (Courses nav item)
    # -------------------------------------------------------------------
    red_element = wait.until(
        EC.presence_of_element_located((By.XPATH, RED_ELEMENT_XPATH))
    )

    # -------------------------------------------------------------------
    # 3.1  Parent of the red-underlined element
    #      XPath syntax :  <context>/parent::*
    # -------------------------------------------------------------------
    parent_element = red_element.find_element(By.XPATH, "parent::*")

    # -------------------------------------------------------------------
    # 3.1  First child of the parent element
    #      XPath syntax :  <parent>/*[1]
    # -------------------------------------------------------------------
    first_child_of_parent = parent_element.find_element(By.XPATH, "./*[1]")

    # -------------------------------------------------------------------
    # 3.2  Second sibling of the red-underlined element (if any)
    #      XPath syntax :  <context>/following-sibling::*[2]
    # -------------------------------------------------------------------
    try:
        second_sibling = red_element.find_element(
            By.XPATH, "following-sibling::*[2]"
        )
        second_sibling_tag = second_sibling.tag_name
    except Exception:
        second_sibling_tag = None

    # -------------------------------------------------------------------
    # 3.3  Parent of an element that carries the 'href' attribute
    #      XPath syntax :  //*[@href]/parent::*
    # -------------------------------------------------------------------
    # We restrict the search to the header so that we pick a nav-related
    # anchor rather than an arbitrary link elsewhere on the page.
    href_parent = driver.find_element(
        By.XPATH, "//header//a[@href]/parent::*"
    )

    return {
        "red_element_tag": red_element.tag_name,
        "red_element_text": red_element.text,
        "parent_tag": parent_element.tag_name,
        "first_child_of_parent_tag": first_child_of_parent.tag_name,
        "second_sibling_tag": second_sibling_tag,
        "href_parent_tag": href_parent.tag_name,
    }


# =========================================================================
# Task 4 : XPath Axes
# =========================================================================
def axes_tasks(driver):
    """
    Execute XPath-axes tasks on the GUVI homepage.

    Returns a dict with counts and representative tag names for the axes
    queries.
    """
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, EXPLICIT_WAIT)

    # Anchor element : the red-underlined Courses menu item
    red_element = wait.until(
        EC.presence_of_element_located((By.XPATH, RED_ELEMENT_XPATH))
    )

    # -------------------------------------------------------------------
    # 4.1  All ancestor elements
    #      XPath syntax :  <context>/ancestor::*
    # -------------------------------------------------------------------
    ancestors = red_element.find_elements(By.XPATH, "ancestor::*")

    # -------------------------------------------------------------------
    # 4.2  All following siblings
    #      XPath syntax :  <context>/following-sibling::*
    # -------------------------------------------------------------------
    following_siblings = red_element.find_elements(
        By.XPATH, "following-sibling::*"
    )

    # -------------------------------------------------------------------
    # 4.3  All preceding elements (document-wide, not just siblings)
    #      XPath syntax :  <context>/preceding::*
    # -------------------------------------------------------------------
    preceding_elements = red_element.find_elements(
        By.XPATH, "preceding::*"
    )

    return {
        "ancestor_count": len(ancestors),
        "ancestor_tags": [a.tag_name for a in ancestors[:6]],
        "following_sibling_count": len(following_siblings),
        "following_sibling_tags": [f.tag_name for f in following_siblings],
        "preceding_count": len(preceding_elements),
        "preceding_tags": [p.tag_name for p in preceding_elements[:6]],
    }


# =========================================================================
# Entry-point for standalone execution (optional)
# =========================================================================
if __name__ == "__main__":
    drv = get_chrome_driver()
    try:
        print("=" * 60)
        print("TASK 3 : Relative XPath")
        print("=" * 60)
        rel_result = relative_xpath_tasks(drv)
        for k, v in rel_result.items():
            print(f"  {k:<30} : {v}")

        print("\n" + "=" * 60)
        print("TASK 4 : XPath Axes")
        print("=" * 60)
        axes_result = axes_tasks(drv)
        for k, v in axes_result.items():
            print(f"  {k:<30} : {v}")
    finally:
        drv.quit()
