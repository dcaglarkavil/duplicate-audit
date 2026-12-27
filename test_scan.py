import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from duplicate_audit import scan


class ScanTests(unittest.TestCase):
    def test_duplicates_and_distinct_same_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, content in [("a", b"abc"), ("b", b"abc"), ("c", b"xyz")]:
                (root / name).write_bytes(content)
            groups, errors = scan(root)
            self.assertEqual(groups, [[str(root / "a"), str(root / "b")]])
            self.assertEqual(errors, [])
            self.assertEqual((root / "a").read_bytes(), b"abc")

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(scan(Path(tmp)), ([], []))

    def test_minimum_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("a", "b"):
                (root / name).write_bytes(b"abc")
            self.assertEqual(scan(root, min_size=4), ([], []))
            self.assertEqual(len(scan(root, min_size=3)[0]), 1)
            with self.assertRaises(ValueError):
                scan(root, min_size=-1)

    def test_excluded_directories_at_any_depth(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / "nested" / "cache"
            nested.mkdir(parents=True)
            (root / "a").write_bytes(b"same")
            (nested / "b").write_bytes(b"same")
            self.assertEqual(scan(root, exclude_dirs=["cache"]), ([], []))
            self.assertEqual(len(scan(root)[0]), 1)

    def test_symlinks_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a").write_bytes(b"same")
            try:
                os.symlink(root / "a", root / "link")
            except OSError:
                self.skipTest("symlinks unavailable")
            self.assertEqual(scan(root), ([], []))

    def test_read_errors_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("a", "b"):
                (root / name).write_bytes(b"same")
            with patch("duplicate_audit.digest", side_effect=OSError("read failed")):
                groups, errors = scan(root)
            self.assertEqual(groups, [])
            self.assertEqual(errors, ["read failed", "read failed"])

    def test_cli_json_and_invalid_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            command = [sys.executable, "-m", "duplicate_audit", tmp]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout), {"duplicates": [], "errors": []})
            result = subprocess.run(command + ["--min-size", "-1"], capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_summary_omits_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("private-a", "private-b"):
                (root / name).write_bytes(b"same")
            result = subprocess.run(
                [sys.executable, "-m", "duplicate_audit", tmp, "--summary"],
                capture_output=True, text=True, check=True
            )
            self.assertEqual(json.loads(result.stdout), {
                "duplicate_groups": 1, "files_in_groups": 2, "error_count": 0
            })
            self.assertNotIn(tmp, result.stdout)
