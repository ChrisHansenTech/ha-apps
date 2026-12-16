#!/usr/bin/env python3
"""Unit tests for scripts/check_testing_sync.py."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_testing_sync as sync_check  # noqa: E402


class TestSemVerComparison(unittest.TestCase):
    def test_stable_beats_prerelease_of_same_version(self) -> None:
        self.assertEqual(sync_check.compare_versions("0.3.1", "0.3.1-rc.2"), 1)
        self.assertEqual(sync_check.compare_versions("0.3.1-rc.2", "0.3.1"), -1)

    def test_patch_and_minor_bumps(self) -> None:
        self.assertEqual(sync_check.compare_versions("0.3.2", "0.3.1"), 1)
        self.assertEqual(sync_check.compare_versions("0.4.0", "0.3.9"), 1)
        self.assertEqual(sync_check.compare_versions("1.0.0", "0.99.99"), 1)

    def test_newer_minor_prerelease_beats_older_patch(self) -> None:
        self.assertEqual(sync_check.compare_versions("0.3.2", "0.4.0-rc.1"), -1)
        self.assertEqual(sync_check.compare_versions("0.4.0-rc.1", "0.3.2"), 1)
        self.assertEqual(sync_check.compare_versions("1.0.0-alpha.1", "0.9.9"), 1)

    def test_numeric_prerelease_identifiers_sorted_numerically(self) -> None:
        self.assertEqual(sync_check.compare_versions("0.3.1-rc.10", "0.3.1-rc.2"), 1)
        self.assertEqual(sync_check.compare_versions("0.3.1-rc.2", "0.3.1-rc.10"), -1)

    def test_alphanumeric_prerelease_and_build_metadata(self) -> None:
        self.assertEqual(sync_check.compare_versions("0.3.1-beta.1", "0.3.1-alpha.2"), 1)
        self.assertEqual(sync_check.compare_versions("0.3.1+build.1", "0.3.1+build.2"), 0)
        self.assertEqual(sync_check.compare_versions("0.3.1", "0.3.1"), 0)

    def test_invalid_versions_raise_value_error(self) -> None:
        for bad in ("", "v0.3.1", "0.3", "0.3.1-rc.01", "not-a-version"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    sync_check.SemVer.parse(bad)


class TestEvaluateSync(unittest.TestCase):
    def test_allows_sync_when_stable_beats_rc(self) -> None:
        decision = sync_check.evaluate_sync(
            {"doorbell-mqtt-unifi": "0.3.1"},
            {"doorbell-mqtt-unifi": "0.3.1-rc.2"},
        )
        self.assertTrue(decision.should_sync)
        self.assertEqual(decision.reason, "main_ahead")
        self.assertEqual(decision.comparisons[0].status, "main_ahead")

    def test_allows_sync_when_main_has_newer_patch(self) -> None:
        decision = sync_check.evaluate_sync(
            {"doorbell-mqtt-unifi": "0.3.2"},
            {"doorbell-mqtt-unifi": "0.3.1"},
        )
        self.assertTrue(decision.should_sync)
        self.assertEqual(decision.reason, "main_ahead")

    def test_blocks_sync_when_testing_is_ahead_on_newer_rc(self) -> None:
        decision = sync_check.evaluate_sync(
            {"doorbell-mqtt-unifi": "0.3.2"},
            {"doorbell-mqtt-unifi": "0.4.0-rc.1"},
        )
        self.assertFalse(decision.should_sync)
        self.assertEqual(decision.reason, "testing_ahead")
        self.assertEqual(decision.comparisons[0].status, "testing_ahead")

    def test_skips_sync_when_versions_are_equal(self) -> None:
        decision = sync_check.evaluate_sync(
            {"doorbell-mqtt-unifi": "0.3.1"},
            {"doorbell-mqtt-unifi": "0.3.1"},
        )
        self.assertFalse(decision.should_sync)
        self.assertEqual(decision.reason, "up_to_date")
        self.assertEqual(decision.comparisons[0].status, "equal")

    def test_multi_app_blocks_if_any_app_is_ahead_on_testing(self) -> None:
        decision = sync_check.evaluate_sync(
            {"app-a": "0.3.2", "app-b": "1.0.1"},
            {"app-a": "0.3.1", "app-b": "1.1.0-rc.1"},
        )
        self.assertFalse(decision.should_sync)
        self.assertEqual(decision.reason, "testing_ahead")

    def test_multi_app_allows_new_app_on_main_and_preserves_unreleased_testing_app(self) -> None:
        decision = sync_check.evaluate_sync(
            {"app-a": "0.3.2", "app-new": "0.1.0"},
            {"app-a": "0.3.1", "app-experimental": "0.1.0-rc.1"},
        )
        self.assertTrue(decision.should_sync)
        self.assertEqual(decision.reason, "main_ahead")
        statuses = {c.app: c.status for c in decision.comparisons}
        self.assertEqual(statuses["app-a"], "main_ahead")
        self.assertEqual(statuses["app-new"], "new_on_main")
        self.assertEqual(statuses["app-experimental"], "unreleased_on_testing")


class TestGitRefCli(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="ha-apps-sync-test-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _git(self, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(self.tmp), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def _init_repo(self, main_ver: str, testing_ver: str) -> None:
        self._git("init", "-b", "main")
        self._git("config", "user.name", "Test")
        self._git("config", "user.email", "test@example.com")
        app_dir = self.tmp / "doorbell-mqtt-unifi"
        app_dir.mkdir()
        (app_dir / "config.yaml").write_text(f'name: "Test"\nversion: "{main_ver}"\n', encoding="utf-8")
        self._git("add", ".")
        self._git("commit", "-m", f"main {main_ver}")

        self._git("checkout", "-b", "testing")
        (app_dir / "config.yaml").write_text(f'name: "Test"\nversion: "{testing_ver}"\n', encoding="utf-8")
        self._git("add", ".")
        self._git("commit", "-m", f"testing {testing_ver}")

    def test_cli_writes_outputs_for_sync_allowed(self) -> None:
        self._init_repo("0.3.1", "0.3.1-rc.2")
        out_file = self.tmp / "github_output.txt"
        sum_file = self.tmp / "summary.md"

        rc = sync_check.main(
            [
                "--repo", str(self.tmp),
                "--main-ref", "main",
                "--testing-ref", "testing",
                "--github-output", str(out_file),
                "--summary-file", str(sum_file),
            ]
        )
        self.assertEqual(rc, 0)
        out_text = out_file.read_text(encoding="utf-8")
        self.assertIn("should_sync=true\n", out_text)
        self.assertIn("reason=main_ahead\n", out_text)
        self.assertIn("apps_summary=doorbell-mqtt-unifi:0.3.1-rc.2->0.3.1\n", out_text)
        self.assertIn("`main_ahead`", sum_file.read_text(encoding="utf-8"))

    def test_cli_writes_outputs_for_testing_ahead_skip(self) -> None:
        self._init_repo("0.3.2", "0.4.0-rc.1")
        out_file = self.tmp / "github_output.txt"
        sum_file = self.tmp / "summary.md"

        rc = sync_check.main(
            [
                "--repo", str(self.tmp),
                "--main-ref", "main",
                "--testing-ref", "testing",
                "--github-output", str(out_file),
                "--summary-file", str(sum_file),
            ]
        )
        self.assertEqual(rc, 0)
        out_text = out_file.read_text(encoding="utf-8")
        self.assertIn("should_sync=false\n", out_text)
        self.assertIn("reason=testing_ahead\n", out_text)
        self.assertIn("Skipped sync because `testing` is already ahead", sum_file.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
