import tempfile
import unittest
from pathlib import Path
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
