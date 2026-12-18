import copy
import hashlib
import re
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from character.app import checked, generate, rebuild, rotate
from character.audit import verify
from character.editions import END, ROOT, START, anchor, load, select, validate


class Rotation(unittest.TestCase):
    start = anchor("2028-02-28")

    def test_boundaries_including_leap_day_and_rollover(self):
        for i in range(401):
            when = self.start + timedelta(hours=48 * i)
            self.assertEqual(select(when, self.start, 8), i % 8)
            self.assertEqual(
                select(when + timedelta(hours=48, microseconds=-1), self.start, 8),
                i % 8,
            )

    def test_new_year_and_ist(self):
        t = anchor("2026-12-31")
        self.assertEqual(
            select(datetime.fromisoformat("2027-01-02T08:46:59+05:30"), t, 8), 0
        )
        self.assertEqual(
            select(datetime.fromisoformat("2027-01-02T08:47:00+05:30"), t, 8), 1
        )
        self.assertEqual(select(t.astimezone(timezone(timedelta(hours=-7))), t, 8), 0)

    def test_invalid_clocks(self):
        with self.assertRaises(ValueError):
            select(datetime(2026, 12, 18), self.start, 8)
        with self.assertRaises(ValueError):
            anchor("2026-02-29")
        with self.assertRaises(ValueError):
            anchor("2026-12-18; anything")
        with self.assertRaises(ValueError):
            select(self.start, self.start, 1)

    def test_before_launch(self):
        self.assertIsNone(select(self.start - timedelta(seconds=1), self.start, 8))


class Integrity(unittest.TestCase):
    def test_distributed_tree(self):
        records, _, _, _, idx = checked(ROOT)
        self.assertLess(idx, len(records))
        self.assertTrue(all(r["source"]["author"] == "hub-mayank" for r in records))

    def test_determinism_and_markup(self):
        result = generate(ROOT)
        self.assertEqual(result, generate(ROOT))
        records, assets, bodies = result
        for r, text in zip(records, bodies):
            self.assertEqual(text.count("<details>"), 2)
            self.assertEqual(text.count("</details>"), 2)
            self.assertIn(r["source"]["merge"], text)
            self.assertIn(f"/pull/{r['source']['pr']}", text)
            for val in r["pair"]:
                self.assertIn("`" + val.replace("\n", "\\n") + "`", text)
            urls = re.findall(r'(?:src|srcset)="([^"]+)"', text)
            self.assertEqual(len(set(urls)), 4)
            for url in urls:
                tree = ElementTree.fromstring(assets[url])
                self.assertIn(tree.get("width"), ("440", "840"))
                self.assertTrue(
                    all(
                        n.tag.split("}")[-1]
                        in {"svg", "title", "g", "text", "rect", "path"}
                        for n in tree.iter()
                    )
                )
                self.assertIn(hashlib.sha256(assets[url]).hexdigest()[:12], url)

    def test_invalid_editions(self):
        items = load()
        for k, bad in [
            ("author", "other"),
            ("merge", "main"),
            ("pr", 0),
            ("lines", [12, 4]),
            ("repo", "../other"),
            ("path", "../../data"),
            ("merged_at", "pending"),
        ]:
            clone = copy.deepcopy(items)
            clone[0]["source"][k] = bad
            with self.subTest(k=k), self.assertRaises(ValueError):
                validate(clone)
        for k, bad in [
            ("pair", ["a", "a"]),
            ("question", "<img>"),
            ("id", "missing"),
            ("pair", ["a", "`hello`"]),
            ("pair", ["x" * 33, "y"]),
        ]:
            clone = copy.deepcopy(items)
            clone[0][k] = bad
            with self.subTest(k=k), self.assertRaises(ValueError):
                validate(clone)
        with self.assertRaises(ValueError):
            validate(items + [items[0]])

    def test_evidence_mismatch(self):
        r = load()[0]
        s = r["source"]
        pr = {
            "user": {"login": "hub-mayank"},
            "number": s["pr"],
            "merged": True,
            "merged_at": s["merged_at"],
            "merge_commit_sha": s["merge"],
            "base": {"repo": {"full_name": s["repo"]}},
        }
        with self.assertRaisesRegex(ValueError, "blob"):
            verify(r, pr, b"bad")
        with self.assertRaisesRegex(ValueError, "Merge"):
            verify(r, {**pr, "merged": False}, b"bad")
        with self.assertRaisesRegex(ValueError, "Author"):
            verify(r, {**pr, "user": {"login": "other"}}, b"bad")


class LocalFiles(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        for folder in ("assets", "editions"):
            shutil.copytree(ROOT / folder, self.root / folder)
        self.path = self.root / "README.md"
        self.path.write_text("hand-edited intro\n" + START + END + "\nkeep me\n")
        rebuild(self.root, 1)
        self.first = self.path.read_bytes()
        self.t = anchor("2026-12-18")

    def tick(self, hours, apply=True):
        return rotate(self.root, self.t + timedelta(hours=hours), self.t, apply)

    def test_skips_and_wraps(self):
        n = len(load())
        for hour in [-1, 0, 47]:
            self.tick(hour)
        self.tick(48, False)
        self.assertEqual(self.first, self.path.read_bytes())
        self.tick(48)
        self.assertEqual(checked(self.root)[-1], 1)
        self.assertTrue(self.path.read_bytes().startswith(b"hand-edited intro"))
        self.assertTrue(self.path.read_bytes().endswith(b"keep me\n"))
        with patch(
            "character.app.write", side_effect=AssertionError("unnecessary rewrite")
        ):
            self.tick(49)
        self.tick(48 * (n - 1) + 1)
        self.assertEqual(checked(self.root)[-1], n - 1)
        self.tick(48 * n)
        self.assertEqual(self.path.read_bytes(), self.first)

    def test_missing_or_changed_assets(self):
        f = next((self.root / "assets").rglob("*.svg"))
        f.write_bytes(b"incorrect")
        with self.assertRaises(ValueError):
            self.tick(48)
        f.unlink()
        with self.assertRaises(FileNotFoundError):
            self.tick(48)
        self.assertEqual(self.first, self.path.read_bytes())

    def test_invalid_readme_never_replaced(self):
        body = self.first.decode()
        for v in [
            body + START,
            body.replace(END, ""),
            END + START,
            body.replace("Read the fix", "manual change"),
        ]:
            self.path.write_text(v)
            with self.assertRaises(ValueError):
                self.tick(48)
            self.assertEqual(self.path.read_text(), v)

    def test_content_changes_require_rebuild(self):
        src = self.root / "editions/approved.json"
        src.write_text(src.read_text().replace("Two files", "Both files"))
        with self.assertRaises(ValueError):
            self.tick(48)
        self.assertEqual(self.first, self.path.read_bytes())

    def test_failed_atomic_rename(self):
        with (
            patch(
                "character.app.os.replace", side_effect=OSError("simulated disk error")
            ),
            self.assertRaises(OSError),
        ):
            self.tick(48)
        self.assertEqual(self.first, self.path.read_bytes())

    def test_no_symlink_writes(self):
        alt = self.root / "other"
        self.path.rename(alt)
        self.path.symlink_to(alt)
        with self.assertRaises(ValueError):
            self.tick(48)
        self.assertEqual(alt.read_bytes(), self.first)
