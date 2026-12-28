"""Browser test using both the real candidate and a controlled rule fixture."""
import argparse
import gzip
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agh_compat import serve

parser = argparse.ArgumentParser()
parser.add_argument("site", type=Path)
parser.add_argument("--chromium")
args = parser.parse_args()
status = json.loads((args.site / "status.json").read_text())
assert status["live"]
info = status["intelligence"]
compressed = (args.site / info["index"]["file"]).read_bytes()
assert hashlib.sha256(compressed).hexdigest() == info["index"]["sha256"]
assert len(gzip.decompress(compressed).splitlines()) == info["summary"]["unique"]
assert info["summary"]["memberships"] == sum(p["rules"] for p in status["profiles"])
assert info["summary"]["repeated"] == info["summary"]["memberships"] - info["summary"]["unique"]

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser = pw.chromium.launch(**({"executable_path": args.chromium} if args.chromium else {"channel": "chrome"}))
    for folder, controlled in ((args.site, False), (Path(tmp), True)):
        if controlled:
            for f in args.site.iterdir():
                if f.is_file() and not f.name.startswith("lookup-"):
                    shutil.copyfile(f, folder / f.name)
            fixture = json.loads(json.dumps(status))
            index = {p["id"]: 1 << i for i, p in enumerate(fixture["profiles"])}
            # A suffix block, a subdomain exception and a cross-list important block.
            lines = [(index["standard"], "||example.net^"),
                     (index["standard"], "@@||allow.example.net^"),
                     (index["shield"], "||force.allow.example.net^$important"),
                     (index["standard"], "||track*.example.org^"),
                     (index["standard"], "||disabled.example.org^"),
                     (index["shield"], "||disabled.example.org^$badfilter"),
                     (index["standard"], "/example/")]
            data = gzip.compress("".join(f"{mask:x}\t{rule}\n" for mask, rule in lines).encode(), mtime=0)
            digest = hashlib.sha256(data).hexdigest()
            name = f"lookup-{digest[:16]}.tsv.gz"
            (folder / name).write_bytes(data)
            fixture["intelligence"]["index"] = dict(file=name, bytes=len(data), sha256=digest)
            fixture["intelligence"]["summary"]["unique"] = len(lines)
            (folder / "status.json").write_text(json.dumps(fixture))
        url = serve(folder) + "/"
        page = browser.new_page(viewport={"width":390,"height":844})
        errors, requests = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url))
        page.route("https://api.github.com/**", lambda r: r.fulfill(json={"workflow_runs":[{"conclusion":"success"}]}))
        page.goto(url)
        page.wait_for_selector("#links li")
        expect(page.locator("#lookup-button")).to_be_enabled()
        assert not any("lookup-" in r for r in requests), "eager rule-index download"
        assert page.evaluate("document.documentElement.scrollWidth") <= 390
        def lookup(host, expected):
            page.fill("#lookup-domain", host)
            page.click("#lookup-button")
            expect(page.locator("#lookup-result .intel-verdict")).to_contain_text(expected, timeout=60000)
            assert not page.locator("#lookup-result .intel-error").count()
        if controlled:
            lookup("sub.example.net","Block rule")
            lookup("allow.example.net","Allow exception")
            lookup("force.allow.example.net","Block rule")
            lookup("tracker.example.org","Block rule")
            lookup("disabled.example.org","No supported match")
            lookup("not-example.net","No supported match")
        else:
            page.fill("#lookup-domain","pagead.l.doubleclick.net")
            page.click("#lookup-button")
            expect(page.locator("#lookup-result .intel-verdict")).to_be_visible(timeout=60000)
            assert page.locator("#lookup-result details > div").count() == len(status["profiles"])
        page.click("#coverage-button")
        expect(page.locator("#coverage-result")).to_contain_text("Sample result", timeout=60000)
        assert page.locator("#coverage-result meter").count() == 3
        assert not page.locator("#coverage-result .intel-error").count()
        assert page.evaluate("document.documentElement.scrollWidth") <= 390
        # Only static same-origin data and the pre-existing GitHub status check.
        assert all(r.startswith((url,"data:","https://api.github.com/repos/")) for r in requests), requests
        assert sum("lookup-" in r for r in requests) == 1, requests
        assert not any("sub.example.net" in r or "pagead.l.doubleclick.net" in r for r in requests)
        assert not errors, errors
        page.close()
    browser.close()
print("Intelligence browser checks OK")
