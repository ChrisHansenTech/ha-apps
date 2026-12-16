#!/usr/bin/env python3
"""Evaluate whether the ha-apps `testing` branch should be synced from `main`.

Compares Home Assistant App versions across `main` and `testing` using
Semantic Versioning 2.0.0 precedence (matching Home Assistant's version
ordering where e.g. `0.3.1 > 0.3.1-rc.2` and `0.4.0-rc.1 > 0.3.2`).

Never recommends a sync if any App on `testing` is ahead of `main`, preventing
downgrades or loss of unreleased release-candidate work.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

import yaml

SEMVER_PARSE_RE = re.compile(
    r"^(?P<major>0|[1-9][0-9]*)\.(?P<minor>0|[1-9][0-9]*)\.(?P<patch>0|[1-9][0-9]*)"
    r"(?:-(?P<prerelease>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


@dataclass(frozen=True)
class SemVer:
    major: int
    minor: int
    patch: int
    prerelease: tuple[int | str, ...]

    @classmethod
    def parse(cls, raw: str) -> "SemVer":
        text = str(raw).strip()
        match = SEMVER_PARSE_RE.match(text)
        if not match:
            raise ValueError(f"Invalid semantic version: {raw!r}")

        prerelease_raw = match.group("prerelease")
        prerelease_parts: list[int | str] = []
        if prerelease_raw:
            for ident in prerelease_raw.split("."):
                if ident.isdigit():
                    if len(ident) > 1 and ident.startswith("0"):
                        raise ValueError(
                            f"Invalid numeric pre-release identifier with leading zero in {raw!r}"
                        )
                    prerelease_parts.append(int(ident))
                else:
                    prerelease_parts.append(ident)

        return cls(
            major=int(match.group("major")),
            minor=int(match.group("minor")),
            patch=int(match.group("patch")),
            prerelease=tuple(prerelease_parts),
        )

    def _compare(self, other: "SemVer") -> int:
        core_self = (self.major, self.minor, self.patch)
        core_other = (other.major, other.minor, other.patch)
        if core_self != core_other:
            return -1 if core_self < core_other else 1

        # Per SemVer 2.0.0 §11.3: a normal release has higher precedence than a pre-release.
        if not self.prerelease and not other.prerelease:
            return 0
        if not self.prerelease:
            return 1
        if not other.prerelease:
            return -1

        for left, right in zip(self.prerelease, other.prerelease):
            if left == right:
                continue
            if isinstance(left, int) and isinstance(right, int):
                return -1 if left < right else 1
            if isinstance(left, int):
                return -1  # Numeric identifiers always have lower precedence than non-numeric.
            if isinstance(right, int):
                return 1
            return -1 if left < right else 1

        if len(self.prerelease) != len(other.prerelease):
            return -1 if len(self.prerelease) < len(other.prerelease) else 1
        return 0

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, SemVer):
            return NotImplemented
        return self._compare(other) < 0

    def __le__(self, other: object) -> bool:
        if not isinstance(other, SemVer):
            return NotImplemented
        return self._compare(other) <= 0

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, SemVer):
            return NotImplemented
        return self._compare(other) > 0

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, SemVer):
            return NotImplemented
        return self._compare(other) >= 0


@dataclass(frozen=True)
class AppComparison:
    app: str
    main_version: str | None
    testing_version: str | None
    status: str  # "main_ahead" | "equal" | "testing_ahead" | "new_on_main" | "unreleased_on_testing"


@dataclass(frozen=True)
class SyncDecision:
    should_sync: bool
    reason: str  # "main_ahead" | "testing_ahead" | "up_to_date"
    comparisons: tuple[AppComparison, ...]


def compare_versions(left: str, right: str) -> int:
    """Return -1 if left < right, 0 if equal, 1 if left > right."""
    return SemVer.parse(left)._compare(SemVer.parse(right))


def evaluate_sync(
    main_apps: dict[str, str],
    testing_apps: dict[str, str],
) -> SyncDecision:
    """Determine whether `testing` should be synced from `main`."""
    all_apps = sorted(set(main_apps) | set(testing_apps))
    comparisons: list[AppComparison] = []
    any_testing_ahead = False
    any_main_ahead = False

    for app in all_apps:
        main_ver = main_apps.get(app)
        testing_ver = testing_apps.get(app)

        if main_ver is not None and testing_ver is None:
            SemVer.parse(main_ver)
            comparisons.append(AppComparison(app, main_ver, None, "new_on_main"))
            any_main_ahead = True
        elif main_ver is None and testing_ver is not None:
            SemVer.parse(testing_ver)
            comparisons.append(AppComparison(app, None, testing_ver, "unreleased_on_testing"))
        else:
            assert main_ver is not None and testing_ver is not None
            cmp = compare_versions(main_ver, testing_ver)
            if cmp > 0:
                comparisons.append(AppComparison(app, main_ver, testing_ver, "main_ahead"))
                any_main_ahead = True
            elif cmp < 0:
                comparisons.append(AppComparison(app, main_ver, testing_ver, "testing_ahead"))
                any_testing_ahead = True
            else:
                comparisons.append(AppComparison(app, main_ver, testing_ver, "equal"))

    if any_testing_ahead:
        return SyncDecision(False, "testing_ahead", tuple(comparisons))
    if any_main_ahead:
        return SyncDecision(True, "main_ahead", tuple(comparisons))
    return SyncDecision(False, "up_to_date", tuple(comparisons))


def load_apps_from_git_ref(repo_root: Path, git_ref: str) -> dict[str, str]:
    """Read `<app>/config.yaml` versions directly from a Git ref without mutating the working tree."""
    tree_proc = subprocess.run(
        ["git", "-C", str(repo_root), "ls-tree", "-d", "--name-only", git_ref],
        capture_output=True,
        text=True,
        check=True,
    )
    apps: dict[str, str] = {}
    for entry in tree_proc.stdout.splitlines():
        name = entry.strip()
        if not name or name.startswith("."):
            continue
        cfg_spec = f"{git_ref}:{name}/config.yaml"
        show_proc = subprocess.run(
            ["git", "-C", str(repo_root), "show", cfg_spec],
            capture_output=True,
            text=True,
            check=False,
        )
        if show_proc.returncode != 0:
            continue
        cfg: Any = yaml.safe_load(show_proc.stdout)
        if not isinstance(cfg, dict) or not cfg.get("version"):
            raise ValueError(f"{cfg_spec}: missing or invalid 'version' field")
        apps[name] = str(cfg["version"]).strip()
    return apps


def format_summary_markdown(decision: SyncDecision, main_ref: str, testing_ref: str) -> str:
    lines = [
        "### Testing Branch Sync Check",
        "",
        f"- **Main ref:** `{main_ref}`",
        f"- **Testing ref:** `{testing_ref}`",
        f"- **Decision:** `should_sync={str(decision.should_sync).lower()}` (`{decision.reason}`)",
        "",
        "| App | `main` Version | `testing` Version | Status |",
        "| --- | --- | --- | --- |",
    ]
    for item in decision.comparisons:
        m_ver = f"`{item.main_version}`" if item.main_version else "*(none)*"
        t_ver = f"`{item.testing_version}`" if item.testing_version else "*(none)*"
        lines.append(f"| `{item.app}` | {m_ver} | {t_ver} | `{item.status}` |")

    if decision.reason == "testing_ahead":
        lines.extend(
            [
                "",
                "Skipped sync because `testing` is already ahead of `main` on at least one App. "
                "Unreleased release-candidate work on `testing` was preserved without downgrading.",
            ]
        )
    elif decision.reason == "up_to_date":
        lines.extend(
            [
                "",
                "Skipped sync because `testing` is already at or beyond every version on `main`.",
            ]
        )
    else:
        lines.extend(
            [
                "",
                "`main` has a newer stable release than `testing`; safe to open a merge PR targeting `testing`.",
            ]
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Path to git repository root (default: .)")
    parser.add_argument("--main-ref", default="origin/main", help="Git ref for stable main branch")
    parser.add_argument("--testing-ref", default="origin/testing", help="Git ref for testing branch")
    parser.add_argument("--github-output", default="", help="Optional path to $GITHUB_OUTPUT")
    parser.add_argument("--summary-file", default="", help="Optional path to $GITHUB_STEP_SUMMARY")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo).resolve()
    main_apps = load_apps_from_git_ref(repo_root, args.main_ref)
    testing_apps = load_apps_from_git_ref(repo_root, args.testing_ref)
    decision = evaluate_sync(main_apps, testing_apps)

    summary = format_summary_markdown(decision, args.main_ref, args.testing_ref)
    print(summary, end="")

    if args.summary_file:
        with open(args.summary_file, "a", encoding="utf-8") as fh:
            fh.write(summary)

    if args.github_output:
        apps_to_sync = ",".join(
            f"{c.app}:{c.testing_version or 'none'}->{c.main_version}"
            for c in decision.comparisons
            if c.status in ("main_ahead", "new_on_main")
        )
        with open(args.github_output, "a", encoding="utf-8") as fh:
            fh.write(f"should_sync={'true' if decision.should_sync else 'false'}\n")
            fh.write(f"reason={decision.reason}\n")
            fh.write(f"apps_summary={apps_to_sync}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
