# Todo List App — Selenium Test Instructions

This folder contains a small Todo List web app and a Selenium smoke test that demonstrates how to automate adding a task and asserting it appears in the list.

Prerequisites

- Python 3.8+ installed
- Chrome browser installed (or adjust the test to another browser)

Setup

1. (Optional) Create and activate a virtual environment:
   python -m venv .venv; .\.venv\Scripts\Activate
2. Install dependencies:
   python -m pip install -r requirements.txt

3. (Playwright) Install Playwright browsers (required for `playwright_test.py`):
   python -m pip install playwright
   python -m playwright install chromium

Running locally

- You can open `index.html` directly in the browser (file://) or serve it with a simple server (recommended):
  python -m http.server 8000
  Then open http://localhost:8000 in your browser.

Running the Selenium test

- By default the test uses a headless Chrome and will download a chromedriver via webdriver-manager if needed.
  python selenium_test.py

- To run with the visible browser UI:
  python selenium_test.py --no-headless

Running the Playwright test

- Install playwright and browsers (see step 3 above) then run:
  python playwright_test.py

Compare runtimes

- A tiny helper runs both tests and reports wall-clock time:
  python compare_runtimes.py

Artifacts

- Screenshots on failure are saved in the `Artifacts/` folder.

CI

- A GitHub Actions workflow is provided to run the test in headless mode on push or pull request (see `.github/workflows/selenium.yml`).

Notes

- The test locates elements by `id` and by the `onclick` attribute used by the app's buttons. If you change the markup, update the selectors accordingly.
- playwright test report

- http://localhost:9323/#?
