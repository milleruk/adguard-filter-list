"""Check the V1 hotfix branch against main: python tests/hotfix_check.py <main checkout> <hotfix checkout>"""
import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agh_compat  # noqa: E402
from pipeline import config, rules  # noqa: E402

main, hotfix = map(Path, sys.argv[1:3])
before, after = ((p / "blocklist").read_text().splitlines() for p in (main, hotfix))
approved = (hotfix / "v1-exceptions.txt").read_text().split()
added = [l for l in after if l.startswith("@@")]
assert added == approved, "the list's exceptions are not exactly the reviewed set"
assert [l for l in after if not l.startswith("@@")] == before, "something other than exceptions changed"

# The script's clean-up must leave the list unchanged, however often it runs.
script = (hotfix / "script.sh").read_text()
subprocess.run(["bash", "-n", str(hotfix / "script.sh")], check=True)
step = script[script.index("# Upstream exceptions"):script.index("# Date and time")]
with tempfile.TemporaryDirectory() as tmp:
    for name in ("blocklist", "v1-exceptions.txt"):
        shutil.copy(hotfix / name, tmp)
    for _ in range(2):
        subprocess.run(["bash", "-ec", step], cwd=tmp, check=True)
        assert (Path(tmp) / "blocklist").read_text().splitlines() == after, "script.sh changes the reviewed list"

rows = list(csv.DictReader((hotfix / "docs/v1-exception-review.csv").open()))
hosts = {k: [(k, h) for r in rows if r["decision"].startswith(k) for h in [rules.exception_host(r["rule"])] if h]
         for k in ("RESTORE", "HOLD")}
_, profiles = config.load()
r = agh_compat.check(agh_compat.binary(".agh"), "hotfix", [hotfix / "blocklist"], hosts["RESTORE"], hosts["HOLD"])
assert not r["wrongly_blocked"], r["wrongly_blocked"]
assert not r["not_blocked"], r["not_blocked"]
print(f"hotfix OK: {len(approved)} exceptions, {len(hosts['RESTORE'])} restored hosts resolve, {len(hosts['HOLD'])} held hosts stay blocked")
