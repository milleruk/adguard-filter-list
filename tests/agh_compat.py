"""Load built lists into the real AdGuard Home and resolve the regression fixtures through it.

Everything runs on 127.0.0.1. A stub upstream answers every query, so nothing leaves the machine.
With --site, AdGuard Home subscribes to each list over HTTP, as a user would.
Usage: python tests/agh_compat.py [--dist dist | --site site_out] [--json out.json]
"""
import argparse
import functools
import hashlib
import http.server
import json
import os
import socket
import struct
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline import config, rules, validate  # noqa: E402

VERSION = "v1.0.3"
SHA256 = "a0c599480f511178abec1fe1c05a7a7656a9772611618f1968243bd62ccabd2e"
STUB_IP = "192.0.2.1"


def binary(cache, version=VERSION, sha256=SHA256):
    cache = Path(cache)
    url = f"https://github.com/AdguardTeam/AdGuardHome/releases/download/{version}/AdGuardHome_linux_amd64.tar.gz"
    exe = cache / version / "AdGuardHome"
    if not exe.exists():
        cache.mkdir(parents=True, exist_ok=True)
        archive = cache / f"{version}.tar.gz"
        if not archive.exists():
            urllib.request.urlretrieve(url, archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != sha256:
            archive.unlink()
            raise SystemExit("AdGuard Home archive does not match the pinned checksum")
        exe.parent.mkdir(exist_ok=True)
        with tarfile.open(archive) as t:
            exe.write_bytes(t.extractfile("./AdGuardHome/AdGuardHome").read())
        exe.chmod(0o755)
    return exe


def free_port():
    """A port free for both TCP and UDP: AdGuard Home's DNS server needs the same number on each."""
    for _ in range(100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as t, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as u:
            t.bind(("127.0.0.1", 0))
            port = t.getsockname()[1]
            try:
                u.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise SystemExit("no free port")


class NotReady(Exception):
    pass


def serve(folder):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_port}"


def stub_dns():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))

    def loop():
        while True:
            data, addr = s.recvfrom(4096)
            end = data.index(b"\0", 12) + 5
            answer = b"\xc0\x0c\0\x01\0\x01\0\0\0\x3c\0\x04" + socket.inet_aton(STUB_IP)
            s.sendto(data[:2] + b"\x81\x80\0\x01\0\x01\0\0\0\0" + data[12:end] + answer, addr)
    threading.Thread(target=loop, daemon=True).start()
    return s.getsockname()[1]


def query(port, host, source="127.0.0.1"):
    q = b"".join(bytes([len(p)]) + p.encode() for p in host.split(".")) + b"\0\0\x01\0\x01"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(5)
        s.bind((source, 0))
        s.sendto(struct.pack(">HHHHHH", 7, 0x100, 1, 0, 0, 0) + q, ("127.0.0.1", port))
        data = s.recv(4096)
    count = struct.unpack(">H", data[6:8])[0]
    return socket.inet_ntoa(data[-4:]) if count else None


class AdGuardHome:
    def __init__(self, exe, lists):
        self.tmp = tempfile.TemporaryDirectory()
        work = Path(self.tmp.name)
        self.dns, self.web = free_port(), free_port()
        filters = [dict(enabled=True, url=p if str(p).startswith("http") else str(Path(p).resolve()), name=Path(p).stem, id=i + 1) for i, p in enumerate(lists)]
        cfg = dict(schema_version=29, users=[], http=dict(address=f"127.0.0.1:{self.web}"),
                   dns=dict(bind_hosts=["127.0.0.1"], port=self.dns, upstream_dns=[f"127.0.0.1:{stub_dns()}"],
                            bootstrap_dns=[f"127.0.0.1:{self.dns}"], ratelimit=0, cache_size=0),
                   filtering=dict(filtering_enabled=True, protection_enabled=True, filters_update_interval=0,
                                  blocking_mode="default", safe_fs_patterns=[str(Path(p).resolve()) for p in lists if not str(p).startswith("http")]),
                   querylog=dict(enabled=False), statistics=dict(enabled=False), filters=filters)
        (work / "AdGuardHome.yaml").write_text(json.dumps(cfg))  # JSON is valid YAML
        self.log = (work / "log").open("w+")
        self.proc = subprocess.Popen([str(exe), "-w", str(work), "-c", str(work / "AdGuardHome.yaml"), "--no-check-update"],
                                     stdout=self.log, stderr=subprocess.STDOUT)
        self.loaded = {}
        want = len(lists)
        for _ in range(240):
            time.sleep(0.5)
            if self.proc.poll() is not None:
                break
            try:
                status = self.api("filtering/status")
                self.loaded = {f["name"]: f["rules_count"] for f in status["filters"] or []}
                if sum(c > 0 for c in self.loaded.values()) == want and query(self.dns, "ready.example.com"):
                    return
                if not self.loaded or not all(self.loaded.values()):
                    self.api("filtering/refresh", {"whitelist": False})
            except OSError:
                continue
        self.log.seek(0)
        text = self.log.read()[-3000:]
        self.close()
        raise NotReady("AdGuard Home did not become ready:\n" + text)

    def api(self, path, body=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.web}/control/{path}",
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            text = r.read()
        return json.loads(text) if text else None

    def rss_mib(self):
        for line in Path(f"/proc/{self.proc.pid}/status").read_text().splitlines():
            if line.startswith("VmRSS"):
                return round(int(line.split()[1]) / 1024)

    def blocked(self, host):
        return query(self.dns, host) == "0.0.0.0"

    def close(self):
        self.proc.terminate()
        self.proc.wait(20)
        self.log.close()
        self.tmp.cleanup()


def hosts_for(profile, key):
    return [(path.stem, h) for pat in profile.get(key, []) for path in sorted(ROOT.glob(pat)) for h in validate.read_fixture(path)]


def check(exe, label, files, allow, block, matcher=None):
    for attempt in range(3):
        try:
            agh = AdGuardHome(exe, files)
            break
        except NotReady as e:  # another process can still take the port between the check and the start
            if attempt == 2:
                raise SystemExit(str(e))
    try:
        t = time.perf_counter()
        verdict = {h: agh.blocked(h) for _, h in allow + block}
        ms = (time.perf_counter() - t) * 1000 / max(len(verdict), 1)
        res = dict(rules_loaded=agh.loaded, rss_mib=agh.rss_mib(), hosts=len(verdict), avg_query_ms=round(ms, 2),
                   wrongly_blocked=[f"{c}: {h}" for c, h in allow if verdict[h]],
                   not_blocked=[f"{c}: {h}" for c, h in block if not verdict[h]])
        if matcher:
            res["matcher_disagreements"] = [h for h, v in verdict.items() if (matcher.match(h)[0] == "block") != v]
    finally:
        agh.close()
    print(f"{label:44} rules={sum(res['rules_loaded'].values()):>9,} rss={res['rss_mib']}MiB hosts={res['hosts']} "
          f"wrongly_blocked={len(res['wrongly_blocked'])} not_blocked={len(res['not_blocked'])} "
          f"disagreements={len(res.get('matcher_disagreements', []))}")
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dist", default="dist")
    p.add_argument("--site", help="test the lists in an assembled site, over HTTP")
    p.add_argument("--cache", default=".agh")
    p.add_argument("--v1", help="also measure a V1 list against the Standard fixtures (informational)")
    p.add_argument("--json")
    a = p.parse_args()
    exe, (_, profiles), dist = binary(a.cache), config.load(), Path(a.site or a.dist)
    dist = dist / "filters" if a.site else dist
    base_url = serve(dist) if a.site else None

    def at(pid):
        return f"{base_url}/{pid}.txt" if base_url else dist / f"{pid}.txt"
    out, failed = {}, False
    for pid, profile in profiles.items():
        path = dist / f"{pid}.txt"
        if not path.exists():
            continue
        parsed = rules.parse(path.read_text(), "adblock", True, True, True)
        m = rules.Matcher(parsed.domains, parsed.patterns, parsed.exceptions)
        r = out[pid] = check(exe, pid, [at(pid)], hosts_for(profile, "must_allow"), hosts_for(profile, "must_block"), m)
        bad = r["wrongly_blocked"] or r["not_blocked"] or r["matcher_disagreements"] or r["rules_loaded"][pid] != parsed.total
        failed |= bool(bad)
    std = profiles["standard"]
    # Combinations people will use. Add-ons must keep working beside each main list's exceptions.
    for base in ("standard", "pro", "ultimate"):
        for extras in (["shield"], ["shield", "family", "iot", "bypass", "regional"]):
            ids = [base, *extras]
            ok = [h for h in hosts_for(profiles[extras[-1]], "must_allow")] if len(extras) > 1 else hosts_for(profiles[base], "must_allow")
            must = [h for i in ids for h in hosts_for(profiles[i], "must_block")]
            r = out["+".join(ids)] = check(exe, "+".join(ids), [at(i) for i in ids], ok, must)
            failed |= bool(r["wrongly_blocked"] or r["not_blocked"])
    if a.v1:
        out["v1"] = check(exe, "v1 (informational)", [a.v1], hosts_for(std, "must_allow"), hosts_for(std, "must_block"))
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
