"""Offline checks for the proximal iCloud Photos wrapper. No Apple account required."""
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import tempfile
import time
import unittest
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[1] / "hosts/proximal/config/icloud-photos/icloud-photos"


class ICloudPhotosTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.library = self.root / "library"
        self.library.mkdir()
        self.client = self.root / "client"
        self.account = {"username": "fixture@example.invalid", "adp": False}
        self.job = runpy.run_path(str(SOURCE))["copy"].__globals__
        self.job.update(STATE=self.root, LIBRARY=self.library, CLIENT=str(self.client),
                        enough_space=lambda: True)
        self.install_client('printf "%s\n" "$@" >"$0.args"')

    def install_client(self, script):
        self.client.write_text("#!/bin/sh\nset -eu\n" + script + "\n")
        self.client.chmod(0o700)

    def invoke(self):
        with patch("os.path.ismount", return_value=True):
            self.job["copy"](self.account)
        return (self.root / "client.args").read_text().splitlines()

    def test_copy_only_and_weekly_sweep(self):
        args = self.invoke()
        self.assertTrue((self.root / "last-success").exists())
        self.assertNotIn("--until-found", args)
        self.assertEqual(args[args.index("--directory") + 1], str(self.library))
        self.assertEqual(args[args.index("--password-provider") + 1], "parameter")
        self.assertEqual(args[args.index("--size") + 1], "original")
        forbidden = {"--password", "--delete-after-download", "--auto-delete",
                     "--prune-orphans", "--keep-icloud-recent-days", "--delete-list"}
        self.assertFalse(forbidden.intersection(args))
        self.assertIn("--until-found", self.invoke())
        then = time.time() - 8 * 86400
        os.utime(self.root / "last-full", (then, then))
        self.assertNotIn("--until-found", self.invoke())

    def test_failed_listing_never_enrolls(self):
        path = self.root / "account.json"
        with patch("sys.stdin.isatty", return_value=True), patch("sys.stdout.isatty", return_value=True), \
                patch("builtins.input", side_effect=[self.account["username"], "yes"]), \
                patch("os.umask"), patch("subprocess.call", side_effect=[0, 1]) as call:
            with self.assertRaisesRegex(SystemExit, "Could not list"):
                self.job["login"](path)
        self.assertFalse(path.exists())
        interactive, probe = (c.args[0] for c in call.call_args_list)
        self.assertIn("--auth-only", interactive)
        self.assertIn("--adp-web-access", interactive)
        self.assertIn("console", interactive)
        self.assertNotIn("keyring", interactive)
        self.assertIn("--only-print-filenames", probe)
        self.assertNotIn("console", probe)

    def test_login_error_is_actionable_without_raw_logs(self):
        self.install_client('echo "Cannot log in as private@example.invalid"; exit 1')
        logs = io.StringIO()
        with contextlib.redirect_stdout(logs), contextlib.redirect_stderr(logs):
            with self.assertRaisesRegex(SystemExit, "icloud-photos login") as failure:
                self.invoke()
        self.assertNotIn("private", logs.getvalue() + str(failure.exception))
        self.assertFalse((self.root / "last-full").exists())

    def test_zero_exit_with_asset_error_does_not_mark_complete(self):
        self.install_client('echo "2026-12-22 04:05:06 ERROR    Could not download private.jpg"')
        with self.assertRaisesRegex(SystemExit, "reported errors"):
            self.invoke()
        self.assertFalse((self.root / "last-success").exists())
        self.assertFalse((self.root / "last-full").exists())

    def test_no_copy_on_missing_mount_or_low_space(self):
        with self.assertRaisesRegex(SystemExit, "mount"):
            self.job["copy"](self.account)
        self.job["enough_space"] = lambda: False
        with self.assertRaisesRegex(SystemExit, "200 GiB"):
            self.invoke()
        self.assertFalse((self.root / "client.args").exists())

    def select_album(self, name="Test album", zone="SharedCollection-fixture"):
        (self.root / "shared-albums.json").write_text(json.dumps({name: zone}))

    def test_only_selected_collection_has_a_separate_flat_directory(self):
        self.select_album()
        self.install_client('printf "%s\\n" "$@" >>"$0.args"; echo END >>"$0.args"')
        self.invoke()
        (self.root / "client.args").unlink()
        args = self.invoke()
        shared, primary = args[:args.index("END")], args[args.index("END")+1:]
        self.assertEqual(shared[shared.index("--directory")+1],
                         str(self.library / "Shared Albums" / "Test album"))
        self.assertEqual(shared[shared.index("--library")+1], "SharedCollection-fixture")
        self.assertEqual(shared[shared.index("--folder-structure")+1], "none")
        self.assertNotIn("--until-found", shared)
        self.assertNotIn("--library", primary)
        self.assertIn("--until-found", primary)
        self.assertTrue((self.root / "last-shared").exists())
        self.assertFalse({"--auto-delete", "--prune-orphans", "--delete-after-download",
                          "--keep-icloud-recent-days", "--delete-list"}.intersection(args))

    def test_lost_share_reports_failure_and_still_copies_primary(self):
        self.select_album()
        self.install_client('case "$*" in *--library*) echo ACCESS_DENIED; exit 1;; esac')
        with self.assertRaisesRegex(SystemExit, "Shared album copy failed"):
            self.invoke()
        self.assertTrue((self.root / "last-full").exists())
        self.assertFalse((self.root / "last-shared").exists())
        self.assertFalse((self.root / "last-success").exists())

    def test_bad_album_paths_and_library_types_are_rejected(self):
        for name in ("../private", "..", ".", "x/y", "/tmp", "", "a\nb"):
            self.select_album(name)
            with self.assertRaisesRegex(SystemExit, "shared-albums.json"):
                self.invoke()
        for zone in ("PrimarySync", "SharedSync-other", "--auto-delete", "SharedCollection-"):
            self.select_album(zone=zone)
            with self.assertRaisesRegex(SystemExit, "shared-albums.json"):
                self.invoke()
        self.select_album()
        (self.library / "Shared Albums").symlink_to(self.root)
        with self.assertRaisesRegex(SystemExit, "shared-albums.json"):
            self.invoke()
        self.assertFalse((self.root / "client.args").exists())
