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

## Filtering

Ignore small files and skip directories by name at any depth:

```sh
duplicate-audit /path/to/folder --min-size 1024 --exclude-dir .git --exclude-dir cache
```

The minimum size is in bytes. Repeat `--exclude-dir` to skip multiple names.
The tool only reports matches. Review the paths before taking any manual action.

## Try a safe demo

From a checkout, run `python3 demo.py`. The demo creates three sample files in a
temporary directory, reports one duplicate group, then removes its own samples.

## Share a summary

Use `duplicate-audit /path/to/folder --summary` to output counts without file
paths or error details. This mode still returns exit status 1 if errors occurred.
