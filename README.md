# Duplicate Audit

A small Python CLI that reports files with identical content. It groups files by size first, then compares SHA-256 hashes. It never deletes or modifies scanned files and skips symbolic links.

## Install

Requires Python 3.9 or newer.

```sh
python3 -m pip install .
duplicate-audit /path/to/folder
```

The command prints JSON containing duplicate path groups and any read errors. It exits with status 1 if errors occurred. Reports contain local file paths, so review them before sharing.

## Development

```sh
python3 -m unittest discover
```

Contributions and reproducible bug reports are welcome.
