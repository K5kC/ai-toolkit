# /// script
# requires-python = ">=3.9"
# ///
"""Feed protect.py sample events and check the answers: uv run test_protect.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("protect.py")


class ProtectTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("migrations/001.sql", "migrations/old/000.sql", "shop/orders.py"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("old")

    def run_hook(self, path, folders=("migrations",), raw=None, key="file_path"):
        event = {"cwd": str(self.root), "tool_input": {key: str(path)}}
        return subprocess.run(
            [sys.executable, str(HOOK), *folders],
            input=raw if raw is not None else json.dumps(event),
            env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)},
            capture_output=True, text=True,
        ).returncode

    def test_old_file_is_blocked(self):
        self.assertEqual(self.run_hook(self.root / "migrations/001.sql"), 2)

    def test_old_file_in_a_subfolder_is_blocked(self):
        self.assertEqual(self.run_hook(self.root / "migrations/old/000.sql"), 2)

    def test_new_file_is_allowed(self):
        self.assertEqual(self.run_hook(self.root / "migrations/002.sql"), 0)

    def test_new_file_in_a_new_subfolder_is_allowed(self):
        self.assertEqual(self.run_hook(self.root / "migrations/new/002.sql"), 0)

    def test_other_folder_is_allowed(self):
        self.assertEqual(self.run_hook(self.root / "shop/orders.py"), 0)

    def test_roundabout_and_relative_paths_are_blocked(self):
        self.assertEqual(self.run_hook(self.root / "shop/../migrations/001.sql"), 2)
        self.assertEqual(self.run_hook("migrations/001.sql"), 2)

    def test_link_to_an_old_file_is_blocked(self):
        link = self.root / "shortcut.sql"
        try:
            link.symlink_to(self.root / "migrations/001.sql")
        except OSError:
            self.skipTest("links are not allowed here")
        self.assertEqual(self.run_hook(link), 2)

    def test_notebook_is_blocked(self):
        path = self.root / "migrations/001.sql"
        self.assertEqual(self.run_hook(path, key="notebook_path"), 2)

    def test_second_folder_is_checked(self):
        path = self.root / "shop/orders.py"
        self.assertEqual(self.run_hook(path, folders=("migrations", "shop")), 2)

    def test_mistakes_block_instead_of_passing(self):
        new = self.root / "migrations/002.sql"
        self.assertEqual(self.run_hook(new, folders=()), 2)
        self.assertEqual(self.run_hook(new, folders=("migratons",)), 2)
        for raw in ("", "{", "[]", "{}", '{"tool_input": {}}'):
            self.assertEqual(self.run_hook(new, raw=raw), 2, raw)


if __name__ == "__main__":
    unittest.main()
