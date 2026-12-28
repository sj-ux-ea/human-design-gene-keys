"""Run against python webapp.py with Playwright and Chromium installed."""
import shutil
from playwright.sync_api import sync_playwright


def run(page):
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto("http://127.0.0.1:8000/")
    page.wait_for_selector("#graph svg", timeout=8000)
    assert page.locator("#graph [role=button]").count() == 109
    for item in page.locator("#filters button").all():
        item.click()
        assert page.locator("#graph [role=button]").count() == 109
    page.locator("#graph [aria-label^='Gate 5,']").press("Enter")
    assert "Gate 5" in page.inner_text("#selection")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#theme")
    page.click("text=Gene Keys")
    for path, count in (("Activation", 4), ("Venus", 6), ("Pearl", 4)):
        page.get_by_role("button", name=path, exact=True).first.click()
        assert page.locator(".path button").count() == count
    page.click("text=Transits")
    page.wait_for_selector("#other .row")
    page.click("text=Compare")
    page.click("text=Enter second chart")
    page.fill("[name=local]", "2021-11-07T01:30")
    page.fill("[name=zone]", "America/New_York")
    page.locator("#birth .primary").click()
    page.wait_for_selector("#error:not(:empty)")
    assert "Ambiguous" in page.inner_text("#error")
    page.select_option("[name=fold]", "1")
    page.locator("#birth .primary").click()
    page.wait_for_selector("#links .row")
    with page.expect_download() as download:
        page.click("#save")
    assert download.value.suggested_filename.endswith(".json")
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        for width in (1366, 390):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.set_default_timeout(6000)
            run(page)
            print(width, "passed")
            page.close()
        browser.close()
