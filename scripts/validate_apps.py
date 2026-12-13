#!/usr/bin/env python3
"""Validate Home Assistant App repository structure, manifests, translations, and assets."""

from __future__ import annotations

import re
import struct
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$")
REQUIRED_APP_FILES = ("config.yaml", "README.md", "DOCS.md", "CHANGELOG.md", "icon.png", "logo.png")
VALID_ARCHES = {"amd64", "aarch64", "armv7", "armhf", "i386"}


def read_png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a valid PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate_schema_vs_options(schema: dict[str, Any], options: dict[str, Any], prefix: str, errors: list[str]) -> None:
    for key, opt_val in options.items():
        if key not in schema:
            errors.append(f"{prefix}: option '{key}' is not declared in schema")
            continue
        sch_val = schema[key]
        if isinstance(opt_val, dict) and isinstance(sch_val, dict):
            validate_schema_vs_options(sch_val, opt_val, f"{prefix}.{key}", errors)

    for key, sch_val in schema.items():
        if isinstance(sch_val, str) and not sch_val.endswith("?") and key not in options:
            errors.append(f"{prefix}: required schema key '{key}' is missing from options")


def validate_translations(schema: dict[str, Any], translations: dict[str, Any], prefix: str, errors: list[str]) -> None:
    for key, sch_val in schema.items():
        if key not in translations:
            errors.append(f"{prefix}: schema key '{key}' is missing from translations/en.yaml")
            continue
        entry = translations[key]
        if not isinstance(entry, dict) or not entry.get("name") or not entry.get("description"):
            errors.append(f"{prefix}.{key}: translation entry must define non-empty 'name' and 'description'")
            continue
        if isinstance(sch_val, dict):
            fields = entry.get("fields")
            if not isinstance(fields, dict):
                errors.append(f"{prefix}.{key}: nested object schema requires 'fields' in translations/en.yaml")
            else:
                validate_translations(sch_val, fields, f"{prefix}.{key}", errors)
        elif isinstance(sch_val, list) and sch_val and isinstance(sch_val[0], dict):
            fields = entry.get("fields")
            if not isinstance(fields, dict):
                errors.append(f"{prefix}.{key}: list-of-objects schema requires 'fields' in translations/en.yaml")
            else:
                validate_translations(sch_val[0], fields, f"{prefix}.{key}[]", errors)


def validate_repository() -> list[str]:
    errors: list[str] = []

    repo_yaml = REPO_ROOT / "repository.yaml"
    if not repo_yaml.is_file():
        return ["Missing repository.yaml at repository root"]

    repo_data = yaml.safe_load(repo_yaml.read_text(encoding="utf-8"))
    if not isinstance(repo_data, dict):
        return ["repository.yaml must be a YAML mapping"]

    for req in ("name", "url", "maintainer"):
        if not isinstance(repo_data.get(req), str) or not repo_data[req].strip():
            errors.append(f"repository.yaml: missing or empty required field '{req}'")

    app_dirs = sorted(
        p for p in REPO_ROOT.iterdir()
        if p.is_dir() and not p.name.startswith(".") and (p / "config.yaml").is_file()
    )
    if not app_dirs:
        errors.append("No Home Assistant App directories containing config.yaml found")
        return errors

    for app_dir in app_dirs:
        rel = app_dir.name
        for fname in REQUIRED_APP_FILES:
            if not (app_dir / fname).is_file():
                errors.append(f"{rel}: missing required file '{fname}'")

        cfg = yaml.safe_load((app_dir / "config.yaml").read_text(encoding="utf-8"))
        if not isinstance(cfg, dict):
            errors.append(f"{rel}/config.yaml: must be a YAML mapping")
            continue

        for req in ("name", "version", "slug", "description", "arch", "image"):
            if req not in cfg or not cfg[req]:
                errors.append(f"{rel}/config.yaml: missing required field '{req}'")

        version = str(cfg.get("version", ""))
        if not SEMVER_RE.match(version):
            errors.append(f"{rel}/config.yaml: version '{version}' is not a valid semantic version")

        image = str(cfg.get("image", ""))
        if ":" in image:
            errors.append(f"{rel}/config.yaml: image '{image}' must not hardcode a tag (Supervisor appends :version)")

        arches = cfg.get("arch", [])
        if not isinstance(arches, list) or not arches or any(a not in VALID_ARCHES for a in arches):
            errors.append(f"{rel}/config.yaml: invalid arch list {arches!r}")

        if isinstance(cfg.get("schema"), dict) and isinstance(cfg.get("options"), dict):
            validate_schema_vs_options(cfg["schema"], cfg["options"], f"{rel}/config.yaml", errors)

        en_yaml = app_dir / "translations" / "en.yaml"
        if en_yaml.is_file() and isinstance(cfg.get("schema"), dict):
            tr = yaml.safe_load(en_yaml.read_text(encoding="utf-8"))
            if not isinstance(tr, dict) or not isinstance(tr.get("configuration"), dict):
                errors.append(f"{rel}/translations/en.yaml: must contain a top-level 'configuration' mapping")
            else:
                validate_translations(cfg["schema"], tr["configuration"], f"{rel}/translations/en.yaml", errors)

        for img_name, expect_square in (("icon.png", True), ("logo.png", False)):
            img_path = app_dir / img_name
            if img_path.is_file():
                try:
                    w, h = read_png_dimensions(img_path)
                    if expect_square and w != h:
                        errors.append(f"{rel}/{img_name}: expected square PNG, got {w}x{h}")
                    if w < 64 or h < 64:
                        errors.append(f"{rel}/{img_name}: dimensions too small ({w}x{h})")
                except ValueError as exc:
                    errors.append(str(exc))

        changelog = app_dir / "CHANGELOG.md"
        if changelog.is_file() and version and f"## {version}" not in changelog.read_text(encoding="utf-8"):
            errors.append(f"{rel}/CHANGELOG.md: missing section heading '## {version}'")

    return errors


def main() -> int:
    errors = validate_repository()
    if errors:
        print("Home Assistant App repository validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("Home Assistant App repository validation PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
