import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from pipeline import intelligence


class Intelligence(unittest.TestCase):
    def test_exact_index_changes_and_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site, state = root / "site", root / "state"
            (site / "filters").mkdir(parents=True)
            (state / "good/lists").mkdir(parents=True)
            profiles = [{"id": "standard", "state": "passed"}, {"id": "shield", "state": "held"}]
            (site / "filters/standard.txt").write_text("! Version: current\n||ads.example.com^\n@@||ok.example.com^\n")
            (site / "filters/shield.txt").write_text("! Version: old\n||ads.example.com^\n||bad.example.com^\n")
            (state / "good/lists/standard.txt").write_text("! Version: previous\n||old.example.com^\n@@||ok.example.com^\n")
            (state / "good/lists/shield.txt").write_bytes((site / "filters/shield.txt").read_bytes())
            first = intelligence.assemble(site, state, profiles, "2026-12-28T10:00:00+00:00")
            data = (site / first["index"]["file"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), first["index"]["sha256"])
            self.assertEqual(dict(line.split("\t")[::-1] for line in gzip.decompress(data).decode().splitlines()),
                             {"||ads.example.com^": "3", "@@||ok.example.com^": "1", "||bad.example.com^": "2"})
            self.assertEqual(first["summary"]["unique"], 3)
            self.assertEqual(first["summary"]["memberships"], 4)
            self.assertEqual(first["summary"]["repeated"], 1)
            self.assertEqual(first["summary"]["held"], 1)
            self.assertEqual([(p["added"], p["removed"]) for p in first["profiles"]], [(1, 1), (0, 0)])
            (site / "status.json").write_text(json.dumps({"live": True, "intelligence": first}))
            intelligence.remember(state, site)
            second = intelligence.assemble(site, state, profiles, "2026-12-29T10:00:00+00:00")
            self.assertEqual(second["index"], first["index"])
            self.assertEqual(len(second["history"]), 2)
            (site / "status.json").write_text(json.dumps({"live": False}))
            intelligence.remember(state, site)
            self.assertEqual(len(json.loads((state / "good/intelligence-history.json").read_text())), 1)

    def test_missing_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "filters").mkdir()
            (root / "filters/standard.txt").write_text("||x.example.com^\n")
            report = intelligence.assemble(root, root / "absent", [{"id": "standard", "state": "passed"}], "2026-12-28T00:00:00Z")
            self.assertIsNone(report["profiles"][0]["added"])
            self.assertIsNone(report["profiles"][0]["removed"])
            self.assertEqual(len(report["history"]), 1)
