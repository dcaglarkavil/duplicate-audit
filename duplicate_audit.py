"""Find identical files without modifying them."""
import argparse
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def scan(root):
    """Return duplicate groups and paths that could not be read."""
    sizes = defaultdict(list)
    errors = []
    for directory, _, names in os.walk(root, followlinks=False, onerror=lambda e: errors.append(str(e))):
        for name in names:
            path = Path(directory) / name
            try:
                if not path.is_symlink() and path.is_file():
                    sizes[path.stat().st_size].append(path)
            except OSError as exc:
                errors.append(str(exc))
    groups = []
    for paths in sizes.values():
        if len(paths) < 2:
            continue
        hashes = defaultdict(list)
        for path in paths:
            try:
                hashes[digest(path)].append(str(path))
            except OSError as exc:
                errors.append(str(exc))
        groups.extend(sorted(group) for group in hashes.values() if len(group) > 1)
    return sorted(groups), errors


def main():
    parser = argparse.ArgumentParser(description="Report identical files without changing them.")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error("directory must exist")
    groups, errors = scan(args.directory)
    print(json.dumps({"duplicates": groups, "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
