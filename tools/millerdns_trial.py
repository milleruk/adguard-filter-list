#!/usr/bin/env python3
"""Try MillerDNS on chosen devices only, using your existing AdGuard Home. Python 3.8+, nothing to install.

  python3 millerdns_trial.py check --url http://ADGUARD:PORT --user NAME
  python3 millerdns_trial.py start --url ... --user ... --client 192.168.1.50 [--client ...] [--lists standard shield]
  python3 millerdns_trial.py pause --url ... --user ...     stop filtering the trial devices now
  python3 millerdns_trial.py resume --url ... --user ...
  python3 millerdns_trial.py stop --url ... --user ...      remove everything the trial added

The global filtering and protection switches are never touched. 'check' changes nothing.
Your password is asked for each time and never saved.
"""
import argparse
import base64
import functools
import getpass
import http.server
import json
import os
import socket
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PREFIX = "MillerDNS trial"
HERE = Path(__file__).resolve().parent


class Stop(Exception):
    pass


class Home:
    def __init__(self, url, user, password):
        self.url = url.rstrip("/")
        self.auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode() if user else None

    def call(self, path, body=None):
        headers = {"Content-Type": "application/json"}
        if self.auth:
            headers["Authorization"] = self.auth
        data = json.dumps(body).encode() if body is not None else None
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{self.url}/control/{path}", data, headers), timeout=90) as r:
                text = r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace").strip()[:200]
            raise Stop("AdGuard Home refused the user name or password" if e.code in (401, 403) else f"AdGuard Home said: {detail} (HTTP {e.code})")
        except OSError as e:
            raise Stop(f"cannot reach AdGuard Home at {self.url}: {e}")
        try:
            return json.loads(text)
        except ValueError:
            return text.decode(errors="replace")

    def lists(self):
        return self.call("filtering/status").get("filters") or []

    def clients(self):
        return self.call("clients").get("clients") or []

    def set_list(self, item, enabled):
        self.call("filtering/set_url", dict(url=item["url"], whitelist=False, data=dict(name=item["name"], url=item["url"], enabled=enabled)))


def trial_clients(home):
    return [c for c in home.clients() if c["name"].startswith(PREFIX)]


def snapshot(home):
    status, filtering, clients = home.call("status"), home.call("filtering/status"), home.call("clients")
    return dict(protection=status["protection_enabled"], version=status.get("version"), filtering=filtering["enabled"],
                lists=[dict(name=f["name"], url=f["url"], enabled=f["enabled"]) for f in filtering.get("filters") or []],
                user_rules=filtering.get("user_rules") or [], clients=clients.get("clients") or [],
                rewrites=home.call("rewrite/list") or [])


def explain(s):
    print(f"AdGuard Home {s['version']}")
    print(f"  Protection (main switch):       {'on' if s['protection'] else 'OFF'}")
    print(f"  Filtering (General settings):   {'on' if s['filtering'] else 'off'}")
    print(f"  Block lists switched on:        {sum(l['enabled'] for l in s['lists'])}")
    print(f"  Custom rules / DNS rewrites:    {len(s['user_rules'])} / {len(s['rewrites'])}")
    if not s["protection"]:
        print("\nNOT READY. Protection is off, so filtering cannot be switched on for single devices.\n"
              "Do not simply turn it on. See 'If protection is off' in the trial guide.")
    elif s["filtering"]:
        print("\nNOT READY. Filtering is on for everyone, so a trial list would affect every device.")
    else:
        print("\nREADY. Filtering is off, so it can be switched on for chosen devices only.")
        if s["user_rules"] or s["rewrites"]:
            print("Note: trial devices will also start using your custom rules and DNS rewrites, which are inactive now.")
    return s["protection"] and not s["filtering"]


def serve(folder, target):
    """Offer the trial lists to AdGuard Home for the moment it needs to copy them."""
    host = urllib.parse.urlparse(target)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect((host.hostname, host.port or 80))
        mine = s.getsockname()[0]

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    httpd = http.server.ThreadingHTTPServer((mine, 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://{mine}:{httpd.server_port}"


def start(home, a, state):
    if state.exists() or trial_clients(home):
        raise Stop("a trial is already set up. Run 'stop' first.")
    before = snapshot(home)
    if not explain(before):
        raise Stop("nothing was changed")
    files = [a.filters / f"{i}.txt" for i in a.lists]
    for f in files:
        if not f.is_file():
            raise Stop(f"missing list file {f}")
    known = {i.lower(): c["name"] for c in before["clients"] for i in c.get("ids") or []}
    for ip in a.client:
        if ip.lower() in known:
            raise Stop(f"{ip} already belongs to the client '{known[ip.lower()]}'. Use the manual steps for that device.")
    state.write_text(json.dumps(before, indent=1))
    os.chmod(state, 0o600)
    print(f"\nSaved your current settings to {state}")
    httpd, base = serve(a.filters, a.url)
    try:
        for item in before["lists"]:
            if item["enabled"]:
                home.set_list(item, False)
                print(f"  paused list: {item['name']}")
        for f in files:
            print(f"  added {PREFIX} {f.stem}: " + str(home.call("filtering/add_url", dict(name=f"{PREFIX} {f.stem}", url=f"{base}/{f.name}", whitelist=False))).strip())
        loaded = {l["name"]: l["rules_count"] for l in home.lists()}
        if not all(loaded.get(f"{PREFIX} {f.stem}") for f in files):
            raise Stop("AdGuard Home did not load every trial list")
        for n, ip in enumerate(a.client, 1):
            home.call("clients/add", dict(name=f"{PREFIX} {n}", ids=[ip], use_global_settings=False, filtering_enabled=True,
                                          parental_enabled=False, safebrowsing_enabled=False, safesearch_enabled=False,
                                          safe_search=dict(enabled=False), use_global_blocked_services=True, blocked_services=[], upstreams=[], tags=[]))
            print(f"  filtering on for {ip}")
    except (Stop, KeyboardInterrupt) as e:
        print(f"\nProblem: {e or 'interrupted'}. Undoing.")
        stop(home, a, state)
        raise Stop("the trial was not started; your settings are as before")
    finally:
        httpd.shutdown()
    print("\nTrial running. To stop filtering at once: pause. To remove the trial: stop.")


def switch(home, on):
    clients = trial_clients(home)
    if not clients:
        raise Stop("no trial devices found")
    for c in clients:
        home.call("clients/update", dict(name=c["name"], data=dict(c, filtering_enabled=on)))
        print(f"  filtering {'on' if on else 'off'} for {', '.join(c['ids'])}")


def stop(home, a, state):
    for c in trial_clients(home):
        home.call("clients/delete", dict(name=c["name"]))
    for item in home.lists():
        if item["name"].startswith(PREFIX):
            home.call("filtering/remove_url", dict(url=item["url"], whitelist=False))
    if not state.exists():
        print("Trial devices and lists removed. No saved settings were found, so check your other lists yourself.")
        return
    before = json.loads(state.read_text())
    now = {l["url"]: l for l in home.lists()}
    for item in before["lists"]:
        if item["url"] in now and now[item["url"]]["enabled"] != item["enabled"]:
            home.set_list(item, item["enabled"])
    after = snapshot(home)
    changed = [k for k in before if before[k] != after[k]]
    if changed:
        print(f"Trial removed. These settings differ from before, perhaps because you changed them during the trial: {', '.join(changed)}")
        print(f"The saved copy is in {state}")
    else:
        state.unlink()
        print("Trial removed. Your settings match the saved copy exactly.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=["check", "start", "pause", "resume", "stop"])
    p.add_argument("--url", required=True, help="address you use to open AdGuard Home")
    p.add_argument("--user", default="", help="AdGuard Home user name")
    p.add_argument("--client", action="append", default=[], help="IP address of a device to include; repeat for more")
    p.add_argument("--lists", nargs="+", default=["standard", "shield"])
    p.add_argument("--filters", type=Path, default=HERE / "filters")
    p.add_argument("--state", type=Path, default=HERE / "millerdns-trial-saved.json")
    a = p.parse_args(argv)
    password = (os.environ.get("AGH_PASSWORD") or getpass.getpass("AdGuard Home password: ")) if a.user else ""
    home = Home(a.url, a.user, password)
    try:
        if a.action == "check":
            explain(snapshot(home))
        elif a.action == "start":
            if not a.client:
                raise Stop("name at least one device with --client")
            start(home, a, a.state)
        elif a.action in ("pause", "resume"):
            switch(home, a.action == "resume")
        else:
            stop(home, a, a.state)
    except Stop as e:
        print(f"STOPPED: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
