"""Behaviour checks for the dashboard, in a real browser: python tests/dashboard_check.py site_out"""
import json
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agh_compat import serve  # noqa: E402

site = Path(sys.argv[1])
status = json.loads((site / "status.json").read_text())
url = serve(site) + "/"
names = lambda page: [e.inner_text() for e in page.query_selector_all("#links strong")]  # noqa: E731
try:
    launch = dict(channel="chrome")
    with sync_playwright() as p:
        p.chromium.launch(**launch).close()
except Exception:
    launch = {}
with sync_playwright() as p:
    browser = p.chromium.launch(**launch)
    page = browser.new_context(viewport=dict(width=390, height=844), permissions=["clipboard-read", "clipboard-write"]).new_page()
    errors, outside = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    # Once live, the page also asks GitHub for the latest build result, and nothing else.
    allowed = (url, "data:", "https://api.github.com/repos/") if status["live"] else (url, "data:")
    page.on("request", lambda r: None if r.url.startswith(allowed) else outside.append(r.url))
    page.route("https://api.github.com/**", lambda r: r.fulfill(json=dict(workflow_runs=[dict(conclusion="success")])))
    page.goto(url)
    page.wait_for_selector("#links li")
    assert page.evaluate("document.documentElement.scrollWidth") <= 390, page.evaluate("""() => ({viewport: innerWidth, doc: document.documentElement.scrollWidth, overflow: [...document.querySelectorAll('body *')].filter(e => {const r=e.getBoundingClientRect();return r.width && r.right > innerWidth + 1 && !e.closest('.scroll')}).slice(0, 15).map(e => ({tag:e.tagName,id:e.id,cls:e.className,right:Math.round(e.getBoundingClientRect().right)}))})""")
    assert names(page) == ["MillerDNS Standard", "MillerDNS Shield"]
    expected = [x["url"] for i in ("standard", "shield") for x in status["profiles"] if x["id"] == i]
    if status["live"]:
        page.click("#copy-all")
        expect(page.locator("#said")).to_contain_text("links copied")
        got = page.evaluate("navigator.clipboard.readText()").split("\n")
        assert got == expected, got
        assert [a.get_attribute("href") for a in page.query_selector_all("#links a.subscription-url")] == expected
        assert len(page.query_selector_all("#lists a.subscription-url")) == len(status["profiles"])
    else:
        assert page.is_disabled("#copy-all")
        assert not page.query_selector_all("#links a.subscription-url")
        assert not page.query_selector_all("#lists a.subscription-url")
    page.check("input[value=adult]")
    page.check("input[value=family]")
    assert names(page)[2:] == ["MillerDNS Family"] and page.is_disabled("input[value=dating]")
    page.uncheck("input[value=family]")
    assert names(page)[2:] == ["MillerDNS Adult"], "earlier choices are restored"
    assert len(page.query_selector_all("#lists tbody tr")) == len(status["profiles"])
    assert len(page.query_selector_all("#sources tbody tr")) == len(status["sources"])
    if status["live"]:
        assert page.get_attribute("#report", "href").endswith("template=wrongly-blocked.yml")
        assert f"{len(status['profiles'])} lists" in page.inner_text("#stats")
        assert ("now supplies" in page.inner_text("#legacy")) == status["migrated"]
    else:
        assert page.get_attribute("#report", "aria-disabled") == "true"
        assert f"{len(status['profiles'])} profiles" in page.inner_text("#stats")
    assert page.is_visible("#preview") != status["live"]
    assert page.is_visible("#beta") == (status["live"] and not status["migrated"])
    assert page.locator("html").get_attribute("data-theme") == "dark"
    assert page.get_attribute("#theme-toggle", "aria-label") == "Switch to light mode"
    page.click("#theme-toggle")
    assert page.locator("html").get_attribute("data-theme") == "light"
    assert page.get_attribute("#theme-toggle", "aria-pressed") == "false"
    page.reload()
    page.wait_for_selector("#links li")
    assert page.locator("html").get_attribute("data-theme") == "light", "theme preference was not retained"
    page.click("#theme-toggle")
    assert page.locator("html").get_attribute("data-theme") == "dark"
    assert not errors and not outside, (errors, outside)
    # Bad news must be shown.
    bad = json.loads(json.dumps(status))
    bad["profiles"][-1]["state"], bad["live"] = "held", True
    page.route("**/status.json", lambda r: r.fulfill(json=bad))
    page.route("https://api.github.com/**", lambda r: r.fulfill(json=dict(workflow_runs=[dict(conclusion="failure")])))
    page.goto(url)
    expect(page.locator("#build")).to_contain_text("latest build failed", timeout=10000)
    assert "On hold" in page.inner_text("#lists")
    page.unroute("**/status.json")
    page.route("**/status.json", lambda r: r.fulfill(status=500))
    page.goto(url)
    expect(page.locator("#build")).to_contain_text("could not be loaded", timeout=10000)
    browser.close()
print("dashboard OK")
