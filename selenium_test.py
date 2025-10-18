"""Selenium smoke test for the Todo List App.

Usage:
  python selenium_test.py [--no-headless]

This script will open the local `index.html`, add a task, wait for the task to appear,
assert that it was added, and capture a screenshot on failure into the Artifacts/ folder.
"""
import logging
import argparse
import sys
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options


LOG = logging.getLogger(__name__)


def setup_logger():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def make_driver(headless: bool = True):
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1200,900")
    # Allow access to local files if necessary
    options.add_argument("--allow-file-access-from-files")
    options.add_argument("--enable-local-file-accesses")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver


def run_test(headless: bool = True):
    project_root = Path(__file__).resolve().parent
    index_path = project_root / "index.html"
    if not index_path.exists():
        LOG.error("index.html not found at %s", index_path)
        raise FileNotFoundError(index_path)

    artifacts = project_root / "Artifacts"
    artifacts.mkdir(exist_ok=True)

    task_text = "Buy groceries"
    TIMEOUT = 10

    driver = None
    try:
        LOG.info("Starting Chrome (headless=%s)", headless)
        driver = make_driver(headless=headless)

        url = index_path.as_uri()
        LOG.info("Opening %s", url)
        driver.get(url)

        wait = WebDriverWait(driver, TIMEOUT)

        # Wait for input and add button
        LOG.info("Waiting for task input and add button")
        driver.execute_script("localStorage.clear();")
        task_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[data-test='task-input']")))
        add_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-test='add-task-btn']")))

        # Enter task and click add
        LOG.info("Entering task: %s", task_text)
        task_input.clear()
        task_input.send_keys(task_text)
        add_button.click()

        # Wait for the task to appear in the list
        LOG.info("Waiting for the new task to appear in #taskList")
        xpath = f"//ul[@id='taskList']/li[contains(., '{task_text}')]"
        new_task = wait.until(EC.visibility_of_element_located((By.XPATH, xpath)))

        # Assertion
        found_text = new_task.text.strip()
        LOG.info("New task element text: %s", found_text)
        assert task_text in found_text, f"Expected '{task_text}' in '{found_text}'"

        LOG.info("Test passed: task was added and found in the list")

    except (AssertionError, TimeoutException, WebDriverException) as e:
        LOG.exception("Test failed: %s", e)
        if driver:
            timestamp = int(time.time())
            screenshot = artifacts / f"failure_{timestamp}.png"
            try:
                driver.save_screenshot(str(screenshot))
                LOG.info("Saved screenshot to %s", screenshot)
            except Exception:
                LOG.exception("Failed to save screenshot")
        raise
    finally:
        if driver:
            driver.quit()


def main():
    setup_logger()
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-headless", dest="headless", action="store_false", help="Run with browser UI (not headless)")
    args = parser.parse_args()

    try:
        run_test(headless=args.headless)
        LOG.info("All done")
    except Exception as e:
        LOG.error("Exiting with error: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
