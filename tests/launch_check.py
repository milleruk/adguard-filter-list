"""Launch rehearsal on real AdGuard Home versions, all on 127.0.0.1.

1. The trial tool filters only the chosen device, pauses at once and restores every setting.
2. People already subscribed to the original address move from V1 to Standard, and back, at the same URL.
3. Redirects are followed; error pages never replace a good list.
Usage: python tests/launch_check.py --site site_out --v1 blocklist [--all-versions]
"""
import argparse
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]
import agh_compat as agh  # noqa: E402
import millerdns_trial as trial  # noqa: E402

VERSIONS = {
    agh.VERSION: agh.SHA256,
    "v1.1.0-b.3": "c2427870539ab22fbe7a9a1a96ede7a76cd2d8782b88254be2f9d2c12a0c42df",
    "v0.107.80": "28593bc761d71469abdbc6f39ca42cbed763ec92b63082c729177b037ed51d18",
    "v0.107.65": "4962c19375da498d2e5b8ecf3777958240799c0c5cb2b137e3e1e90567131e5d",
}
PASSWORD = "trial-test-only"
HASH = "$2b$04$zYkYOAQlDzJV4gYJ35f6yedKcw7EylgcYP64AlZOUbt2TYdPy1jHK"
AD, OLD, RULE, NAS = "ad.doubleclick.net", "only.oldlist.example", "x.userrule.example", "nas.home"


class Origin(http.server.BaseHTTPRequestHandler):
    """Stands in for the public address, so its content can change under a subscriber."""
    body, mode = b"", "ok"

    def do_GET(self):
        if self.path == "/old":
            self.send_response(301)
            self.send_header("Location", "/list")
            self.end_headers()
            return
        code, data = {"ok": (200, Origin.body), "429": (429, b"<html>Too many requests</html>"), "404": (404, b"Not found"),
                      "html": (200, b"<!doctype html><html><body>Sign in</body></html>"), "empty": (200, b"")}[Origin.mode]
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


class Running:
    def __init__(self, exe, filtering, filters=(), users=True):
        self.tmp = tempfile.TemporaryDirectory()
        work = Path(self.tmp.name)
        for _ in range(3):
            self.dns, self.web = agh.free_port(), agh.free_port()
            self.url = f"http://127.0.0.1:{self.web}"
            (work / "AdGuardHome.yaml").write_text(json.dumps(dict(
                schema_version=29, users=[dict(name="admin", password=HASH)] if users else [], http=dict(address=f"127.0.0.1:{self.web}"),
                dns=dict(bind_hosts=["127.0.0.1"], port=self.dns, upstream_dns=[f"127.0.0.1:{agh.stub_dns()}"], bootstrap_dns=["127.0.0.1"], ratelimit=0),
                filtering=dict(filtering_enabled=filtering, protection_enabled=True, filters_update_interval=24, blocking_mode="default",
                               rewrites=[dict(domain=NAS, answer="10.0.0.5")]),
                querylog=dict(enabled=True), statistics=dict(enabled=False), user_rules=[f"||{RULE}^"], filters=list(filters),
                clients=dict(runtime_sources=dict(whois=False, arp=False, rdns=False, dhcp=False, hosts=False),
                             persistent=[dict(name="Office PC", ids=["127.0.0.9"], use_global_settings=True, use_global_blocked_services=True, upstreams=[], tags=[])]))))
            self.proc = subprocess.Popen([str(exe), "-w", str(work), "-c", str(work / "AdGuardHome.yaml"), "--no-check-update"],
                                         stdout=(work / "log").open("w"), stderr=subprocess.STDOUT)
            for _ in range(100):
                time.sleep(0.2)
                if self.proc.poll() is not None:
                    break
                try:
                    agh.query(self.dns, "ready.example.com")
                    self.home = trial.Home(self.url, "admin" if users else "", PASSWORD)
                    self.home.call("status")
                    return
                except (OSError, trial.Stop):
                    continue
            self.proc.kill()
        raise SystemExit("AdGuard Home did not start:\n" + (work / "log").read_text()[-2000:])

    def ask(self, source, *hosts):
        return [agh.query(self.dns, h, source) for h in hosts]

    def settles(self, source, hosts, want):
        """New rules take effect a moment after the list has loaded."""
        for _ in range(60):
            got = self.ask(source, *hosts)
            if got == want:
                return True
            time.sleep(0.25)
        print("expected", want, "got", got, file=sys.__stderr__)
        return False

    def close(self):
        self.proc.terminate()
        self.proc.wait(20)
        self.tmp.cleanup()


def trial_check(exe, lists, origin):
    Origin.body, Origin.mode = f"||{OLD}^\n".encode(), "ok"
    r = Running(exe, filtering=False)
    try:
        r.home.call("filtering/add_url", dict(name="Household list", url=f"{origin}/list", whitelist=False))
        everyone = ["127.0.0.3", "127.0.0.9"]
        hosts = (AD, OLD, RULE, NAS, "www.bbc.co.uk")
        plain = r.ask("127.0.0.3", *hosts)
        assert plain == [agh.STUB_IP] * 5, plain
        before = trial.snapshot(r.home)
        os.environ["AGH_PASSWORD"] = PASSWORD
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "saved.json"

            def tool(action, *extra, expect=0):
                got = trial.main([action, "--url", r.url, "--user", "admin", "--filters", str(lists), "--state", str(state), *extra])
                assert got == expect, f"{action} returned {got}"
            tool("check")
            assert trial.snapshot(r.home) == before, "check must not change anything"
            tool("start", "--client", "127.0.0.9", expect=1)  # already a named client
            tool("start", "--client", "127.0.0.2", "--lists", "standard", "nosuchlist", expect=1)
            assert trial.snapshot(r.home) == before, "a refused start must not change anything"
            tool("start", "--client", "127.0.0.2")
            assert PASSWORD not in state.read_text()
            assert r.settles("127.0.0.2", hosts, ["0.0.0.0", agh.STUB_IP, "0.0.0.0", "10.0.0.5", agh.STUB_IP])
            for ip in everyone:
                assert r.ask(ip, *hosts) == plain, f"{ip} was affected by the trial"
            tool("pause")
            assert r.ask("127.0.0.2", *hosts) == plain, "pause must stop filtering at once"
            tool("resume")
            assert r.ask("127.0.0.2", AD) == ["0.0.0.0"]
            tool("stop")
            assert trial.snapshot(r.home) == before, "stop must restore every setting"
            assert not state.exists()
            for ip in ["127.0.0.2", *everyone]:
                assert r.ask(ip, *hosts) == plain
    finally:
        r.close()
    r = Running(exe, filtering=True)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            assert trial.main(["start", "--url", r.url, "--user", "admin", "--client", "127.0.0.2", "--filters", str(lists),
                               "--state", str(Path(tmp) / "s")]) == 1, "must refuse when filtering is on for everyone"
    finally:
        r.close()


def migration_check(exe, v1, standard, origin):
    Origin.body, Origin.mode = v1.read_bytes(), "ok"
    r = Running(exe, filtering=True)
    # Blocked by V1 only, blocked by both, never blocked.
    hosts = ("nordvpn.com", AD, "www.gov.uk")
    v1_answers, v2_answers = ["0.0.0.0", "0.0.0.0", agh.STUB_IP], [agh.STUB_IP, "0.0.0.0", agh.STUB_IP]

    def refresh():
        r.home.call("filtering/refresh", dict(whitelist=False))
        for _ in range(60):
            if not r.home.call("filtering/status").get("updating"):
                break
            time.sleep(0.5)
    try:
        r.home.call("filtering/add_url", dict(name="old address", url=f"{origin}/old", whitelist=False))  # through a redirect
        assert r.settles("127.0.0.1", hosts, v1_answers)
        Origin.body = standard.read_bytes()
        refresh()
        assert r.settles("127.0.0.1", hosts, v2_answers), "subscribers did not move to Standard"
        # An empty file is different: AdGuard Home accepts it and blocks nothing, so the release gates must never let one out.
        for mode in ("429", "404", "html"):
            Origin.mode = mode
            try:
                refresh()
            except trial.Stop:
                pass
            time.sleep(2)
            assert r.ask("127.0.0.1", *hosts) == v2_answers, f"a {mode} answer damaged a working list"
        Origin.body, Origin.mode = v1.read_bytes(), "ok"
        refresh()
        assert r.settles("127.0.0.1", hosts, v1_answers), "rollback did not reach subscribers"
    finally:
        r.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--site", type=Path, default=Path("site_out"))
    p.add_argument("--v1", type=Path, default=Path("blocklist"))
    p.add_argument("--all-versions", action="store_true")
    a = p.parse_args()
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Origin)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{httpd.server_port}"
    lists = a.site / "filters"
    for version, sha in VERSIONS.items() if a.all_versions else [(agh.VERSION, agh.SHA256)]:
        exe = agh.binary(".agh", version, sha)
        out, sys.stdout = sys.stdout, open(os.devnull, "w")
        err, sys.stderr = sys.stderr, sys.stdout
        try:
            trial_check(exe, lists, origin)
            migration_check(exe, a.v1, lists / "standard.txt", origin)
        finally:
            sys.stdout, sys.stderr = out, err
        print(f"{version}: trial, migration, rollback and error-page checks passed", flush=True)


if __name__ == "__main__":
    main()
