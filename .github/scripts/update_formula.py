#!/usr/bin/env python3
"""Point Formula/argus-scan.rb at an argus-scan release, and fix up resources after
`brew update-python-resources` rewrote them.

    update_formula.py current                 # version the formula installs now
    update_formula.py eligible                # newest release uploaded over 24 hours ago
    update_formula.py next                    # eligible version if newer than current, else ""
    update_formula.py set-version VERSION     # point the formula at that release
    update_formula.py fix-resources           # swap sdists that can't be built for GitHub tarballs

Homebrew only resolves packages uploaded more than a day ago (pip --uploaded-prior-to=P1D),
so `eligible` skips anything newer.

Standard library only, so it runs on any runner.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

FORMULA = Path(__file__).resolve().parents[2] / "Formula" / "argus-scan.rb"

# PyPI sdists that are missing files needed to build from source, and where the complete
# source lives. Each is only swapped when its sdist really lacks the file.
GITHUB_SOURCES = {
    "tree-sitter-typescript": (
        "tree_sitter/parser.h",
        "https://github.com/tree-sitter/tree-sitter-typescript/archive/refs/tags/v{version}.tar.gz",
    ),
}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def pypi(package: str, version: str = "") -> dict:
    path = f"{package}/{version}/json" if version else f"{package}/json"
    return json.loads(fetch(f"https://pypi.org/pypi/{path}"))


def current() -> str:
    match = re.search(r'(?m)^  url "[^"]*/argus_scan-([^"/]+)\.tar\.gz"', FORMULA.read_text())
    return match.group(1) if match else ""


def eligible() -> str:
    """Newest argus-scan with an sdist uploaded more than 24 hours ago (not yanked)."""
    from datetime import datetime, timedelta, timezone

    cutoff = datetime.now(timezone.utc) - timedelta(days=1)
    best: tuple[datetime, str] | None = None
    for version, files in pypi("argus-scan")["releases"].items():
        for f in files:
            if f["packagetype"] != "sdist" or f.get("yanked"):
                continue
            uploaded = datetime.fromisoformat(f["upload_time_iso_8601"].replace("Z", "+00:00"))
            if uploaded <= cutoff and (best is None or uploaded > best[0]):
                best = (uploaded, version)
    return best[1] if best else ""


def _key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def next_version() -> str:
    candidate, installed = eligible(), current()
    return candidate if candidate and _key(candidate) > _key(installed) else ""


def set_version(version: str = "") -> str:
    info = pypi("argus-scan", version)
    version = info["info"]["version"]
    sdist = next(u for u in info["urls"] if u["packagetype"] == "sdist")
    text = FORMULA.read_text()
    # The first url/sha256 pair in the file is the formula's own (resources come later).
    text = re.sub(r'(?m)^(  url ")[^"]+(")', rf'\g<1>{sdist["url"]}\2', text, count=1)
    text = re.sub(r'(?m)^(  sha256 ")[^"]+(")', rf'\g<1>{sdist["digests"]["sha256"]}\2', text, count=1)
    FORMULA.write_text(text)
    return version


def fix_resources() -> list[str]:
    text = FORMULA.read_text()
    changed = []
    for name, (needed, template) in GITHUB_SOURCES.items():
        block = re.search(
            rf'  resource "{re.escape(name)}" do\n    url "([^"]+)"\n    sha256 "([0-9a-f]+)"\n  end',
            text,
        )
        if not block or "files.pythonhosted.org" not in block.group(1):
            continue
        sdist_url = block.group(1)
        with tarfile.open(fileobj=io.BytesIO(fetch(sdist_url)), mode="r:gz") as tar:
            if any(member.name.endswith(needed) for member in tar.getmembers()):
                continue  # this release's sdist is complete again
        version = re.search(r"-(\d+(?:\.\d+)+)\.tar\.gz$", sdist_url).group(1)
        url = template.format(version=version)
        sha256 = hashlib.sha256(fetch(url)).hexdigest()
        # No comment inside the resource list: brew update-python-resources rewrites the
        # list as one block and gives up when something else sits between resources.
        new = f'  resource "{name}" do\n    url "{url}"\n    sha256 "{sha256}"\n  end'
        text = text.replace(block.group(0), new)
        changed.append(f"{name} {version}")
    FORMULA.write_text(text)
    return changed


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "current":
        print(current())
    elif command == "eligible":
        print(eligible())
    elif command == "next":
        print(next_version())
    elif command == "set-version":
        print(set_version(sys.argv[2] if len(sys.argv) > 2 else ""))
    elif command == "fix-resources":
        for item in fix_resources():
            print(f"from GitHub: {item}")
    else:
        sys.exit(__doc__)
