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


def scan(root, min_size=0, exclude_dirs=()):
    """Return duplicate groups and paths that could not be read.

    Excluded directory names are matched at every depth. Symlinks are skipped.
    """
    if min_size < 0:
        raise ValueError("min_size must be non-negative")
    excluded = set(exclude_dirs)
    sizes = defaultdict(list)
    errors = []
    for directory, dirs, names in os.walk(
        root, followlinks=False, onerror=lambda e: errors.append(str(e))
    ):
        dirs[:] = [name for name in dirs if name not in excluded]
        for name in names:
            path = Path(directory) / name
            try:
                if not path.is_symlink() and path.is_file():
                    size = path.stat().st_size
                    if size >= min_size:
                        sizes[size].append(path)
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


def nonnegative_int(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be non-negative")
    return number


def main():
    parser = argparse.ArgumentParser(description="Report identical files without changing them.")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--min-size", type=nonnegative_int, default=0, metavar="BYTES",
                        help="ignore files smaller than this many bytes")
    parser.add_argument("--exclude-dir", action="append", default=[], metavar="NAME",
                        help="skip directories with this name (repeatable)")
    parser.add_argument("--summary", action="store_true",
                        help="print counts only, without file paths or error details")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error("directory must exist")
    groups, errors = scan(args.directory, args.min_size, args.exclude_dir)
    if args.summary:
        report = {"duplicate_groups": len(groups),
                  "files_in_groups": sum(len(group) for group in groups),
                  "error_count": len(errors)}
    else:
        report = {"duplicates": groups, "errors": errors}
    print(json.dumps(report, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
