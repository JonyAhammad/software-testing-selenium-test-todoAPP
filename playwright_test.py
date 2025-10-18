"""Playwright test (Python) for the Todo List App.

Usage:
  python playwright_test.py

This script requires Playwright browsers to be installed (see README update). It will run a single
test in headless Chromium, add a task, and assert it appears in the `#taskList`.
"""
import asyncio
import logging
import sys
import time
from pathlib import Path

from playwright.async_api import async_playwright, TimeoutError as PWTimeout


LOG = logging.getLogger(__name__)


def setup_logger():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


async def run():
    project_root = Path(__file__).resolve().parent
    index_path = project_root / "index.html"
    if not index_path.exists():
        LOG.error("index.html not found at %s", index_path)
        raise FileNotFoundError(index_path)

    task_text = "Buy groceries"
    TIMEOUT = 10

    artifacts = project_root / "Artifacts"
    artifacts.mkdir(exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1200, "height": 900})
        page = await context.new_page()

        # collect console messages
        console_logs = []
        page.on("console", lambda msg: console_logs.append(f"{msg.type}: {msg.text}"))

        url = index_path.as_uri()
        LOG.info("Opening %s", url)
        await page.goto(url)
        # clear persisted state
        await page.evaluate("localStorage.clear();")

        try:
            await page.fill("input[data-test='task-input']", task_text)
            # click the add button that calls addTask()
            await page.click("button[data-test='add-task-btn']")

            # Wait for the list item
            await page.wait_for_selector(f"ul#taskList li:has-text('{task_text}')", timeout=TIMEOUT * 1000)

            el = await page.query_selector(f"ul#taskList li:has-text('{task_text}')")
            assert el is not None
            el_text = (await el.inner_text()).strip()
            LOG.info("Found task: %s", el_text)
            assert task_text in el_text
            LOG.info("Playwright test passed")

        except Exception as e:
            LOG.exception("Playwright test failed: %s", e)
            # save screenshot and console logs
            ts = int(time.time())
            screenshot = artifacts / f"playwright_failure_{ts}.png"
            try:
                await page.screenshot(path=str(screenshot), full_page=True)
                LOG.info("Saved screenshot to %s", screenshot)
            except Exception:
                LOG.exception("Failed to save screenshot")

            logs_file = artifacts / f"playwright_console_{ts}.log"
            try:
                with open(logs_file, 'w', encoding='utf-8') as fh:
                    fh.write('\n'.join(console_logs))
                LOG.info("Saved console logs to %s", logs_file)
            except Exception:
                LOG.exception("Failed to save console logs")

            raise
        finally:
            await context.close()
            await browser.close()


def main():
    setup_logger()
    try:
        asyncio.run(run())
    except Exception as e:
        LOG.error("Exiting with error: %s", e)
        sys.exit(1)


if __name__ == '__main__':
    main()
