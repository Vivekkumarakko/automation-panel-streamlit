from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page.goto("http://127.0.0.1:8501/", wait_until="networkidle")
    page.get_by_role("button", name="Run task").click()
    page.get_by_text("System report completed successfully.").wait_for()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / "01-system-report.png"), animations="disabled")
    page.get_by_role("tab", name="Run history").click()
    page.get_by_text("Execution history").wait_for()
    page.get_by_text("Export history").wait_for()
    page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / "02-run-history.png"), animations="disabled")
    browser.close()
