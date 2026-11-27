#!/usr/bin/env python3
"""
Single-source versioning for AutoSRE (standard library only).

The version lives in the root `VERSION` file. This script keeps every other
place that states a version in step with it, and checks the changelog.

    python3 scripts/version.py check            # exit 1 if anything disagrees
    python3 scripts/version.py show             # print the version
    python3 scripts/version.py bump patch       # 0.2.0 -> 0.2.1
    python3 scripts/version.py bump minor       # 0.2.0 -> 0.3.0
    python3 scripts/version.py bump major       # 0.2.0 -> 1.0.0

Rules (Semantic Versioning, https://semver.org):
  MAJOR  breaking change: renamed env vars, changed API, DB change that needs a
         manual step. While MAJOR is 0, a breaking change bumps MINOR.
  MINOR  new feature or new endpoint that does not break existing use.
  PATCH  bug fix only.

`bump` does NOT commit or tag. After it, fill in the new CHANGELOG.md section,
run the tests, commit, then:  git tag -a vX.Y.Z -m "AutoSRE X.Y.Z"
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "VERSION"
CHANGELOG = ROOT / "CHANGELOG.md"

# (file, regex with ONE group around the version, expected minimum matches)
TARGETS: list[tuple[Path, str, int]] = [
    (ROOT / "backend" / "pyproject.toml", r'(?m)^version = "([^"]+)"', 1),
    (ROOT / "backend" / "app" / "common" / "config.py", r'app_version: str = "([^"]+)"', 1),
    (ROOT / "frontend" / "package.json", r'(?m)^  "version": "([^"]+)"', 1),
    (
        ROOT / "frontend" / "package-lock.json",
        r'"name": "autosre-frontend",\s*"version": "([^"]+)"',
        1,
    ),
]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def read_version() -> str:
    v = VERSION_FILE.read_text().strip()
    if not SEMVER.match(v):
        sys.exit(f"VERSION file must look like 1.2.3, got: {v!r}")
    return v


def found_versions(path: Path, pattern: str) -> list[str]:
    return re.findall(pattern, path.read_text())


def check() -> int:
    version = read_version()
    problems: list[str] = []
    for path, pattern, minimum in TARGETS:
        found = found_versions(path, pattern)
        rel = path.relative_to(ROOT)
        if len(found) < minimum:
            problems.append(f"{rel}: version string not found")
        for f in found:
            if f != version:
                problems.append(f"{rel}: has {f}, VERSION says {version}")
    if CHANGELOG.exists():
        if not re.search(rf"(?m)^## \[{re.escape(version)}\]", CHANGELOG.read_text()):
            problems.append(f"CHANGELOG.md: no '## [{version}]' section")
    else:
        problems.append("CHANGELOG.md is missing")
    if problems:
        print("Version check FAILED:")
        for p in problems:
            print("  -", p)
        return 1
    print(f"Version check OK: {version}")
    return 0


def write_everywhere(new: str) -> None:
    VERSION_FILE.write_text(new + "\n")
    for path, pattern, _ in TARGETS:
        text = path.read_text()
        # Replace only the captured group, keep everything around it.
        text = re.sub(pattern, lambda m: m.group(0).replace(m.group(1), new, 1), text)
        path.write_text(text)


def bump(part: str) -> int:
    major, minor, patch = (int(x) for x in read_version().split("."))
    if part == "major":
        major, minor, patch = major + 1, 0, 0
    elif part == "minor":
        minor, patch = minor + 1, 0
    elif part == "patch":
        patch += 1
    else:
        sys.exit("bump needs one of: major, minor, patch")
    new = f"{major}.{minor}.{patch}"
    write_everywhere(new)

    today = dt.date.today().isoformat()
    section = (
        f"## [{new}] - {today}\n\n"
        "### Added\n\n### Changed\n\n### Fixed\n\n### Security\n\n### Removed\n\n"
    )
    text = CHANGELOG.read_text()
    marker = "## [Unreleased]\n"
    if marker in text:
        text = text.replace(marker, marker + "\n" + section, 1)
    else:
        text += "\n" + section
    CHANGELOG.write_text(text)
    print(f"Bumped to {new}. Fill in the CHANGELOG.md section, then commit and tag v{new}.")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "check":
        return check()
    if len(argv) >= 2 and argv[1] == "show":
        print(read_version())
        return 0
    if len(argv) == 3 and argv[1] == "bump":
        return bump(argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
