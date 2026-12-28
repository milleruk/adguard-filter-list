"""End-to-end tests against a local HTTP server, including injected upstream failures."""
import http.server
import json
import shutil
import subprocess
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pipeline import build, config, fetch, publish, rules, site, validate

NOW = datetime(2027, 1, 10, tzinfo=timezone.utc)
ON = {"V2_PUBLISH_ENABLED": "true"}
SITE = dict(name="MillerDNS", base_url="https://example.invalid", legacy_url="x", repository="x/y")


def listing(prefix, n, extra="", modified="09 Jan 2027 00:00 UTC", declared=None):
    head = f"[Adblock Plus]\n! Last modified: {modified}\n"
    head += f"! Number of entries: {declared}\n" if declared else ""
    return head + "".join(f"||{prefix}{i}.example.net^\n" for i in range(n)) + extra


class Server(http.server.BaseHTTPRequestHandler):
    routes, hits = {}, {}

    def do_GET(self):
        Server.hits[self.path] = Server.hits.get(self.path, 0) + 1
        route = Server.routes.get(self.path, (404, ""))
        if callable(route):
            route = route(Server.hits[self.path])
        code, body = route[0], route[1].encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body) + (route[2] if len(route) > 2 else 0)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.httpd.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.root, self.state, self.dist = self.dir / "root", self.dir / "state", self.dir / "dist"
        for d in ("config", "rules", "fx", "site"):
            (self.root / d).mkdir(parents=True)
        for name, text in {"config/protected-domains.txt": "google.com\n", "rules/allow.txt": "", "rules/block.txt": "",
                           "rules/allow-banking.txt": "", "config/site.json": json.dumps(SITE), "site/index.html": "<h1>x</h1>",
                           "rules/denied.txt": "@@||adnet.example.org^ # ad network\n", "fx/allow.txt": "www.bank.example\n",
                           "fx/block.txt": "core1.example.net\n"}.items():
            (self.root / name).write_text(text)
        Server.hits = {}
        Server.routes = {"/core": (200, listing("core", 100, "||adnet.example.org^\n@@||adnet.example.org^\n@@||fn.core3.example.net^\n@@||evil.example.org^\n")),
                         "/extra": (200, listing("extra", 50)), "/tif": (200, listing("tif", 50, "||evil.example.org^\n"))}

        def src(sid, **k):
            return dict(dict(id=sid, name=sid, url=f"{self.url}/{sid}", format="adblock", role="core", licence="MIT",
                             licence_url="x", homepage="x", attribution="x", min_rules=20), **k)
        self.sources = {"core": src("core", allow_exceptions=True), "extra": src("extra"), "tif": src("tif", exception_guard=True)}
        self.profiles = {"standard": dict(
            id="standard", name="Standard", description="d", type="base", required=True, includes=[], audience="a", sources=["core", "extra"],
            upstream_exceptions=True, min_rules=50, max_rules=1000, min_exceptions=1, allow_files=["rules/allow.txt"],
            block_files=["rules/block.txt"], denied_exception_files=["rules/denied.txt"],
            must_allow=["fx/allow.txt"], must_block=["fx/block.txt"])}

    def run_build(self, now=NOW, published=None):
        health = fetch.fetch_all(self.sources, self.state, now, allow_http=True, timeout=2, retries=2)
        stats, built, _ = build.build(self.sources, self.profiles, self.state, self.dist, self.root)
        report = validate.validate_all(self.profiles, stats, built, health, self.root, published)
        (self.dist / "validation.json").write_text(json.dumps(report))
        return health, stats, report["standard"]

    def good_run(self):
        health, stats, report = self.run_build()
        self.assertTrue(report["passed"], report)
        fetch.promote(self.state)
        return stats

    def assert_falls_back(self, sid, needle, now=NOW):
        health, _, report = self.run_build(now)
        self.assertEqual(health[sid]["status"], "last_known_good", health[sid])
        self.assertIn(needle, health[sid]["error"])
        self.assertTrue(report["passed"], report)

    # --- composition
    def test_exceptions_reviewed_and_guarded(self):
        stats = self.good_run()["profiles"]["standard"]
        text = (self.dist / "standard.txt").read_text()
        self.assertIn("@@||fn.core3.example.net^", text)
        self.assertNotIn("@@||adnet.example.org^", text)
        self.assertNotIn("@@||evil.example.org^", text)
        self.assertEqual({d["reason"] for d in stats["dropped_exceptions"]},
                         {"denied by project review", "host is on the threat-intelligence list"})

    def test_builds_are_byte_identical(self):
        self.good_run()
        first = {p.name: p.read_bytes() for p in self.dist.glob("*.txt")}
        stats1 = (self.dist / "build-stats.json").read_bytes()
        shutil.rmtree(self.dist)
        build.build(self.sources, self.profiles, self.state, self.dist, self.root)
        self.assertEqual(first, {p.name: p.read_bytes() for p in self.dist.glob("*.txt")})
        self.assertEqual(stats1, (self.dist / "build-stats.json").read_bytes())

    def test_unchanged_upstream_gives_same_file_next_day(self):
        self.good_run()
        first = (self.dist / "standard.txt").read_bytes()
        self.run_build(NOW + timedelta(days=1))
        self.assertEqual(first, (self.dist / "standard.txt").read_bytes())

    # --- upstream failures
    def test_404_uses_last_known_good(self):
        self.good_run()
        Server.routes["/extra"] = (404, "gone")
        self.assert_falls_back("extra", "HTTP 404")

    def test_html_login_page(self):
        self.good_run()
        Server.routes["/extra"] = (200, "<!DOCTYPE html><html>Sign in</html>")
        self.assert_falls_back("extra", "web page")

    def test_empty_file(self):
        self.good_run()
        Server.routes["/extra"] = (200, "")
        self.assert_falls_back("extra", "usable rules")

    def test_sudden_shrink(self):
        self.good_run()
        Server.routes["/core"] = (200, listing("core", 60))
        self.assert_falls_back("core", "shrank")

    def test_truncated_against_declared_count(self):
        self.good_run()
        Server.routes["/extra"] = (200, listing("extra", 45, declared=50))
        self.assert_falls_back("extra", "truncated")

    def test_connection_cut_mid_body(self):
        self.good_run()
        Server.routes["/extra"] = (200, listing("extra", 50), 500)
        self.assert_falls_back("extra", "incomplete download")

    def test_abandoned_upstream(self):
        self.good_run()
        Server.routes["/extra"] = (200, listing("extra", 50, modified="01 Nov 2026 00:00 UTC"))
        self.assert_falls_back("extra", "not updated since")

    def test_transient_error_is_retried(self):
        Server.routes["/extra"] = lambda n: (503, "") if n == 1 else (200, listing("extra", 50))
        health, _, report = self.run_build()
        self.assertEqual(health["extra"]["status"], "fresh")

    def test_first_run_with_missing_source_fails(self):
        Server.routes["/extra"] = (404, "")
        _, stats, report = self.run_build()
        self.assertFalse(report["passed"])
        self.assertIn("incomplete", report["errors"][0])
        self.assertFalse((self.dist / "standard.txt").exists())

    def test_last_known_good_expires(self):
        self.good_run()
        Server.routes["/extra"] = (404, "")
        _, _, report = self.run_build(NOW + timedelta(days=20))
        self.assertFalse(report["passed"])

    def test_corrupted_snapshot_is_not_trusted(self):
        self.good_run()
        (self.state / "good/extra.txt").write_text("||tampered.example^\n")
        Server.routes["/extra"] = (404, "")
        health, _, report = self.run_build()
        self.assertEqual(health["extra"]["status"], "missing")
        self.assertFalse(report["passed"])

    # --- add-ons
    def addons(self):
        def addon(pid, **k):
            return dict(dict(id=pid, name=pid, description="d", audience="a", type="addon", required=False, includes=[],
                             min_rules=1, max_rules=1000), **k)
        base = f"{self.url}/"
        for sid, text in (("adult", "||sexdate.example^\n||tinder.example^\n||tv.example^\n@@||api.tv.example^\n"), ("dating", "||tinder.example^\n||sexdate.example^\n")):
            Server.routes["/" + sid] = (200, text)
            self.sources[sid] = dict(self.sources["extra"], id=sid, url=base + sid, min_rules=1, min_usable_ratio=0.1)
        self.profiles["adult"] = addon("adult", sources=["adult"], subtract="dating", subtract_keep="sex", yield_to_exceptions=True)
        self.profiles["dating"] = addon("dating", sources=["dating"])
        self.profiles["family"] = addon("family", includes=["adult", "dating"], sources=["adult", "dating"])

    def lines(self, pid):
        return publish.body(self.dist / f"{pid}.txt")

    def test_split_subtract_and_combine(self):
        self.addons()
        self.good_run()
        self.assertEqual(self.lines("adult"), ["||sexdate.example^"])  # dating moved out; explicit site kept in both
        self.assertEqual(self.lines("dating"), ["||sexdate.example^", "||tinder.example^"])
        self.assertEqual(self.lines("family"), sorted(set(self.lines("adult")) | set(self.lines("dating"))))

    def assemble(self):
        return site.assemble(self.sources, self.profiles, self.root, self.state, self.dist, self.dir / "out")

    def test_failing_addon_is_held_at_its_published_copy(self):
        self.addons()
        self.good_run()
        self.assemble()
        fetch.save_published(self.state, self.dir / "out")
        before = (self.dir / "out/filters/dating.txt").read_bytes()
        self.profiles["dating"]["min_rules"] = 500
        self.run_build()
        status = {p["id"]: p for p in self.assemble()["profiles"]}
        self.assertEqual((status["dating"]["state"], status["standard"]["state"]), ("held", "passed"))
        self.assertEqual(before, (self.dir / "out/filters/dating.txt").read_bytes())

    def test_preview_contains_no_lists_or_addresses(self):
        (self.root / "site/index.html").write_text("<!--live--><a>links</a><!--/live--><!--preview--><b>soon</b><!--/preview-->")
        self.run_build()
        status = site.assemble(self.sources, self.profiles, self.root, self.state, self.dist, self.dir / "out", preview=True)
        self.assertFalse((self.dir / "out/filters").exists())
        self.assertFalse(any("url" in p or "sha256" in p for p in status["profiles"]))
        self.assertEqual((self.dir / "out/index.html").read_text(), "<b>soon</b>")
        with self.assertRaises(site.SiteError):
            site.assemble(self.sources, self.profiles, self.root, self.state, self.dist, self.dir / "out", live=True, preview=True)

    def test_site_says_when_the_original_address_has_moved(self):
        self.good_run()
        (self.root / "blocklist").write_text("! Title: V1\n||v1.example^\n")
        status = self.assemble()
        self.assertEqual((status["live"], status["migrated"]), (False, False))
        (self.root / "blocklist").write_bytes((self.dist / "standard.txt").read_bytes())
        self.assertTrue(self.assemble()["migrated"])

    def test_site_is_not_built_without_a_good_copy_or_when_standard_fails(self):
        self.addons()
        self.profiles["dating"]["min_rules"] = 500
        self.run_build()
        with self.assertRaisesRegex(site.SiteError, "no earlier published copy"):
            self.assemble()
        self.profiles["standard"]["min_rules"] = 900
        self.run_build()
        with self.assertRaisesRegex(site.SiteError, "standard did not pass"):
            self.assemble()
        self.assertFalse((self.dir / "out").exists())

    def test_exception_may_not_override_shield(self):
        self.addons()
        self.profiles["shield"] = dict(self.profiles["dating"], id="shield")
        (self.root / "rules/allow.txt").write_text("@@||tinder.example^ # test\n")
        _, _, report = self.run_build()
        self.assertTrue(any("override MillerDNS Shield" in e for e in report["errors"]), report)

    # --- gates
    def test_gate_catches_protected_domain_and_fixture(self):
        Server.routes["/extra"] = (200, listing("extra", 50, "||google.com^\n||bank.example^\n"))
        _, _, report = self.run_build()
        self.assertEqual(len(report["errors"]), 2, report)

    def test_gate_catches_regression_against_published(self):
        self.good_run()
        pub = self.dir / "pub"
        pub.mkdir()
        text = (self.dist / "standard.txt").read_text() + "".join(f"||old{i}.example^\n" for i in range(200))
        (pub / "standard.txt").write_text(text)
        _, _, report = self.run_build(published=pub)
        self.assertTrue(any("rule count changed" in e for e in report["errors"]), report)

    def test_gate_catches_lost_exceptions(self):
        Server.routes["/core"] = (200, listing("core", 100))
        _, _, report = self.run_build()
        self.assertTrue(any("exceptions" in e for e in report["errors"]), report)

    # --- publication
    def test_publish_is_off_by_default(self):
        self.good_run()
        with self.assertRaisesRegex(publish.PublishError, "switched off"):
            publish.publish(self.dist, "standard", self.dir / "blocklist", env={})

    def test_failed_build_never_replaces_the_public_file(self):
        target = self.dir / "blocklist"
        self.good_run()
        publish.publish(self.dist, "standard", target, env=ON)
        before = target.read_bytes()
        Server.routes["/extra"] = (200, listing("extra", 50, "||google.com^\n"))
        self.run_build()
        with self.assertRaisesRegex(publish.PublishError, "did not pass"):
            publish.publish(self.dist, "standard", target, env=ON)
        self.assertEqual(before, target.read_bytes())

    def test_tampered_output_is_refused(self):
        self.good_run()
        with (self.dist / "standard.txt").open("a") as f:
            f.write("||x.example^\n")
        with self.assertRaisesRegex(publish.PublishError, "checksum"):
            publish.publish(self.dist, "standard", self.dir / "blocklist", env=ON)

    def test_first_migration_needs_a_flag_and_unchanged_is_a_no_op(self):
        target = self.dir / "blocklist"
        target.write_text("! Title: V1\n||v1.example^\n")
        self.good_run()
        with self.assertRaisesRegex(publish.PublishError, "first-migration"):
            publish.publish(self.dist, "standard", target, env=ON)
        self.assertTrue(publish.publish(self.dist, "standard", target, True, env=ON))
        stamp = target.stat().st_mtime_ns
        self.assertFalse(publish.publish(self.dist, "standard", target, env=ON))
        self.assertEqual(stamp, target.stat().st_mtime_ns)

    def test_rollback_restores_v1_byte_for_byte(self):
        """The runbook's rollback, run in a scratch Git repository."""
        repo = self.dir / "repo"
        repo.mkdir()

        def git(*a):
            return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                                  check=True, capture_output=True, text=True).stdout
        git("init", "-q")
        target = repo / "blocklist"
        target.write_text("! Title: V1\n||v1.example^\n")
        v1 = target.read_bytes()
        git("add", "blocklist"), git("commit", "-qm", "v1"), git("tag", "v1-final")
        self.good_run()
        publish.publish(self.dist, "standard", target, True, env=ON)
        git("add", "blocklist"), git("commit", "-qm", "v2")
        git("checkout", "v1-final", "--", "blocklist"), git("commit", "-qm", "rollback")
        self.assertEqual(v1, target.read_bytes())
        self.assertEqual(git("rev-list", "--count", "HEAD").strip(), "3")  # history kept


class RealConfig(unittest.TestCase):
    def test_configuration_loads(self):
        sources, profiles = config.load()
        self.assertEqual([p for p in profiles if profiles[p].get("required")], ["standard"])
        self.assertEqual(sources["oisd-big"]["role"], "reference")

    def test_ultimate_beta_denials_are_scoped_and_guarded(self):
        _, profiles = config.load()
        root = config.ROOT
        denial_file = "rules/exceptions-denied-ultimate.txt"
        fixture = "tests/fixtures/block/ultimate-beta.txt"
        denied = set(build.read_rules(root, [denial_file]))
        hosts = {rules.exception_host(e) for e in denied}
        self.assertNotIn(None, hosts)
        self.assertEqual(hosts, set(validate.read_fixture(root / fixture)))
        self.assertEqual(len(hosts), len(denied))
        self.assertIn("pagead.l.doubleclick.net", hosts)
        self.assertNotIn("graph.facebook.com", hosts)
        self.assertNotIn("connect.facebook.net", hosts)
        protected = set(build.read_rules(root, ["rules/allow-banking.txt", "rules/allow-ultimate.txt"]))
        self.assertFalse(hosts & {rules.exception_host(e) for e in protected})
        for pid, profile in profiles.items():
            self.assertEqual(denial_file in profile.get("denied_exception_files", []), pid == "ultimate")
            self.assertEqual(fixture in profile.get("must_block", []), pid == "ultimate")

        # Simulate the upstream collision: each selected exception would permit
        # a domain deliberately blocked by HaGeZi. Only Ultimate removes it.
        # Include the approved functional exceptions even when their hosts are blocked.
        protected_hosts = {rules.exception_host(e) for e in protected}
        upstream = rules.Parsed(exceptions=denied)
        hagezi = rules.Parsed(domains=hosts | protected_hosts)
        for pid in ("standard", "pro", "ultimate"):
            profile = profiles[pid]
            parsed = {sid: upstream if sid == "adguard-dns" else hagezi for sid in profile["sources"]}
            (exc, pat, dom), detail = build.compose(profile, parsed, root)
            matcher = rules.Matcher(dom, pat, exc)
            self.assertEqual(denied & set(exc), set() if pid == "ultimate" else denied)
            self.assertEqual({d["rule"] for d in detail["dropped_exceptions"]} & denied,
                             denied if pid == "ultimate" else set())
            for host in hosts:
                self.assertEqual(matcher.match(host)[0], "block" if pid == "ultimate" else "allow", (pid, host))
            for rule in build.read_rules(root, profile["allow_files"]):
                self.assertEqual(matcher.match(rules.exception_host(rule))[0], "allow", (pid, rule))

    def test_ultimate_beta_gate_refuses_missing_or_new_exception(self):
        _, profiles = config.load()
        root = config.ROOT
        profile = dict(profiles["ultimate"], min_rules=0, min_exceptions=0,
                       must_allow=[], must_block=["tests/fixtures/block/ultimate-beta.txt"])
        hosts = set(validate.read_fixture(root / profile["must_block"][0]))
        health = {sid: {"status": "fresh"} for sid in profile["sources"]}
        stats = dict(complete=True, rules=len(hosts), bytes=1000)
        self.assertFalse(validate.validate_profile(profile, stats, ([], [], hosts), health, root)[0])
        # Prevent future source drift from silently undoing the fix, even if
        # upstream spells the exception differently from the exact denial.
        for exc, domains in [(["@@||pagead.l.doubleclick.net^"], hosts),
                             ([], hosts - {"pagead.l.doubleclick.net"})]:
            errors, _ = validate.validate_profile(profile, stats, (exc, [], domains), health, root)
            self.assertIn("ultimate-beta: does not block pagead.l.doubleclick.net", errors)

    def test_unaccepted_licence_is_refused(self):
        sources, profiles = config.load()
        sources["oisd-big"] = dict(sources["oisd-big"], licence="CC-BY-NC-SA-4.0")
        with self.assertRaises(config.ConfigError):
            config.check(sources, profiles, config.ROOT)

    def test_licence_register_is_current(self):
        from pipeline.__main__ import licences
        self.assertEqual(licences(config.load()[0]), (config.ROOT / "docs/LICENCES.md").read_text())

    def test_restrictions_stay_out_of_base_profiles(self):
        _, profiles = config.load()
        addons = {s for p in profiles.values() if p["type"] == "addon" for s in p["sources"]}
        for p in profiles.values():
            if p["type"] == "base":
                self.assertFalse(addons & set(p["sources"]), p["id"])

    def test_every_brand_name_has_its_own_list(self):
        _, profiles = config.load()
        names = {p["name"] for p in profiles.values()}
        for n in ("Standard", "Pro", "Ultimate", "Shield", "Family", "Adult", "Gambling", "Dating", "IoT", "Bypass", "Regional"):
            self.assertIn(f"MillerDNS {n}", names)
        self.assertEqual(len(names), len(profiles))

    def test_family_is_exactly_its_three_parts(self):
        _, profiles = config.load()
        self.assertEqual(profiles["family"]["includes"], ["adult", "gambling", "dating"])
        self.assertEqual(set(profiles["family"]["sources"]), {s for c in profiles["family"]["includes"] for s in profiles[c]["sources"]})


if __name__ == "__main__":
    unittest.main()
