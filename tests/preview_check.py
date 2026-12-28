"""The public preview shows planned addresses without active subscription links: python tests/preview_check.py site_preview [screenshots]"""
import hashlib
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agh_compat import serve  # noqa: E402

site = Path(sys.argv[1])
shots = Path(sys.argv[2]) if len(sys.argv) > 2 else None
allowed = {"index.html", "404.html", "app.js", "style.css", "intelligence.js", "intelligence.css", "status.json", ".nojekyll", "CNAME", "fonts/LICENSES.txt",
           "fonts/atkinson-400.woff2", "fonts/atkinson-700.woff2", "fonts/bricolage.woff2"}
files = {str(f.relative_to(site)) for f in site.rglob("*") if f.is_file() and ".git" not in f.relative_to(site).parts}
assert files <= allowed, f"unexpected files: {files - allowed}"
for name in files:
    if not name.endswith(".woff2"):
        text = (site / name).read_text(encoding="utf-8")
        assert not re.search(r"^\s*(\|\||@@)", text, re.M), f"filter rules in {name}"
        # Planned addresses are constructed in app.js only; no filter content or checksums in preview.
        if name != "app.js":
            assert "/filters/" not in text, f"list address in {name}"
        assert "filters/SHA" not in text, f"checksum address in {name}"
        assert "blob/main/blocklist" not in text, f"original list address in {name}"
for asset in ("style.css", "app.js", "intelligence.css", "intelligence.js"):
    mark = hashlib.sha256((site / asset).read_bytes()).hexdigest()[:10]
    assert f'{asset}?v={mark}"' in (site / "index.html").read_text(), f"{asset} has no version, so browsers may show an old copy"
status = json.loads((site / "status.json").read_text())
assert status["preview"] and not status["live"] and "Not live" in status["note"]
assert "intelligence" not in status
assert len(status["profiles"]) == 14 and not any({"url", "sha256"} & set(p) for p in status["profiles"])

url = serve(site) + "/"
try:
    launch = dict(channel="chrome")
    with sync_playwright() as p:
        p.chromium.launch(**launch).close()
except Exception:
    launch = {}
with sync_playwright() as p:
    browser = p.chromium.launch(**launch)
    for name, width, height, scheme in (("phone", 390, 844, "light"), ("small", 320, 568, "light"), ("desktop", 1280, 900, "light"), ("dark", 390, 844, "dark")):
        page = browser.new_page(viewport=dict(width=width, height=height), color_scheme=scheme)
        problems = []
        page.on("pageerror", lambda e: problems.append(str(e)))
        page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
        page.on("request", lambda r: None if r.url.startswith((url, "data:")) else problems.append(r.url))
        page.goto(url)
        page.wait_for_selector("#links li")
        assert page.evaluate("document.documentElement.scrollWidth") <= width, (name, page.evaluate("""() => ({viewport: innerWidth, doc: document.documentElement.scrollWidth, overflow: [...document.querySelectorAll('body *')].filter(e => {const r=e.getBoundingClientRect();return r.width && r.right > innerWidth + 1 && !e.closest('.scroll')}).slice(0, 15).map(e => ({tag:e.tagName,id:e.id,cls:e.className,right:Math.round(e.getBoundingClientRect().right)}))})"""))
        for box in page.query_selector_all("#extras input:not(:disabled)"):  # choosing lists never enables anything
            if not box.is_disabled():
                box.check()
        buttons = page.query_selector_all("#copy-all, .copy-button")
        assert len(buttons) > 14 and all(b.is_disabled() for b in buttons), "a subscription button works"
        assert page.is_disabled("#download-urls")
        assert page.is_disabled("#lookup-button") and page.is_disabled("#coverage-button")
        page.click("#review-setup")
        assert page.locator("#setup-dialog .copy-button").count() > 0
        assert all(b.is_disabled() for b in page.query_selector_all("#setup-dialog .copy-button"))
        assert not page.query_selector_all("#setup-dialog a.subscription-url")
        page.click("#dialog-close")
        assert len(page.query_selector_all("#lists tbody tr")) == 14
        assert len(page.query_selector_all("#lists .planned-endpoint")) == 14
        for profile in status["profiles"]:
            assert f"https://dns.miller.host/filters/{profile['id']}.txt" in page.inner_text("#lists")
        assert "Validation snapshot" in page.inner_text("#tested")
        assert "Validation results" in page.inner_text("#stats")
        assert page.is_visible("#preview") and "subscriptions open at launch" in page.inner_text("#preview")
        assert not page.is_visible("#beta")
        hrefs = [a.get_attribute("href") for a in page.query_selector_all("a:not([aria-disabled=true])")]
        assert not [h for h in hrefs if not h or "filters/" in h or "blocklist?" in h], hrefs
        assert page.locator("html").get_attribute("data-theme") == "dark"
        page.click("#theme-toggle")
        assert page.locator("html").get_attribute("data-theme") == "light"
        page.reload()
        page.wait_for_selector("#links li")
        assert page.locator("html").get_attribute("data-theme") == "light"
        page.click("#theme-toggle")
        assert page.locator("html").get_attribute("data-theme") == "dark"
        assert not problems, problems
        if shots:
            page.reload()
            page.wait_for_selector("#links li")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(300)
            page.screenshot(path=str(shots / f"{name}.png"), full_page=True)
    browser.close()
print("preview OK")
