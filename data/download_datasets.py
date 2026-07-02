#!/usr/bin/env python3
"""Download public pediatric training datasets for PediaSuite.

Reads the registry in ``datasets.yaml`` and fetches datasets into ``raw/<module>``.
Only public, de-identified data is referenced. Review each dataset's license
before use. Nothing here is committed to the repository.

Usage:
    python download_datasets.py --module pneumonia
    python download_datasets.py --all
    python download_datasets.py --list
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - dependency hint
    sys.exit("Missing dependency: pip install pyyaml")

HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "datasets.yaml"
RAW = HERE / "raw"


def load_registry() -> dict:
    with REGISTRY.open() as fh:
        return yaml.safe_load(fh)


def _require(cmd: str) -> None:
    if shutil.which(cmd) is None:
        sys.exit(
            f"'{cmd}' is not installed or not on PATH. See data/README.md for setup."
        )


def _run(args: list[str]) -> None:
    print("  $", " ".join(args))
    subprocess.run(args, check=True)


def fetch_entry(module: str, entry: dict) -> None:
    provider = entry.get("provider")
    dest = RAW / module
    dest.mkdir(parents=True, exist_ok=True)
    name = entry.get("name", "unknown")
    print(f"\n→ {module}: {name} ({provider})")

    if provider == "kaggle":
        _require("kaggle")
        _run(
            [
                "kaggle",
                "datasets",
                "download",
                "-d",
                entry["ref"],
                "-p",
                str(dest),
                "--unzip",
            ]
        )
    elif provider == "git":
        _require("git")
        target = dest / Path(entry["ref"]).stem
        if target.exists():
            print(f"  already present: {target}")
            return
        _run(["git", "clone", "--depth", "1", entry["ref"], str(target)])
    elif provider == "physionet":
        _require("wget")
        _run(["wget", "-r", "-N", "-c", "-np", "-P", str(dest), entry["url"]])
    elif provider == "download":
        url = entry["url"]
        target = dest / Path(url).name
        if target.exists():
            print(f"  already present: {target}")
            return
        if shutil.which("curl"):
            _run(["curl", "-L", "-o", str(target), url])
        elif shutil.which("wget"):
            _run(["wget", "-O", str(target), url])
        else:
            sys.exit("Need 'curl' or 'wget' to fetch direct downloads.")
    elif provider == "manual":
        print(f"  Manual download required from: {entry.get('url')}")
        print(f"  Place files under: {dest}")
    else:
        print(f"  Unknown provider '{provider}', skipping.")


def main() -> int:
    registry = load_registry()
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--module", choices=sorted(registry), help="Download one module's datasets")
    group.add_argument("--all", action="store_true", help="Download every dataset")
    group.add_argument("--list", action="store_true", help="List available datasets")
    args = parser.parse_args()

    if args.list:
        for module, entries in registry.items():
            print(f"\n{module}:")
            for e in entries:
                print(f"  - {e['name']} [{e['provider']}] {e.get('notes', '')}")
        return 0

    modules = list(registry) if args.all else [args.module]
    for module in modules:
        for entry in registry[module]:
            try:
                fetch_entry(module, entry)
            except subprocess.CalledProcessError as exc:
                print(f"  ! failed: {exc}", file=sys.stderr)
    print("\nDone. Downloaded data lives under data/raw/ (gitignored).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
