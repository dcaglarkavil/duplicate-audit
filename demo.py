"""Run a self-contained demonstration using temporary sample files."""
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory(prefix="duplicate-audit-demo-") as tmp:
        root = Path(tmp)
        (root / "notes.txt").write_text("Example notes", encoding="utf-8")
        (root / "notes-copy.txt").write_text("Example notes", encoding="utf-8")
        (root / "other.txt").write_text("Different content", encoding="utf-8")
        print("Sample files: notes.txt, notes-copy.txt, other.txt", flush=True)
        subprocess.run(
            [sys.executable, "-m", "duplicate_audit", tmp, "--summary"],
            check=True
        )
    print("Temporary sample files removed.")


if __name__ == "__main__":
    main()
