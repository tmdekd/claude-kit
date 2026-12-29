"""guidelines 훅 테스트. 임시 설정 폴더만 쓴다."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "guidelines"
SCRIPT = PLUGIN / "scripts" / "sync_guidelines.py"
sys.path.insert(0, str(SCRIPT.parent))

from sync_guidelines import sync_text  # noqa: E402

START = "<!-- claude-kit:guidelines start -->"
END = "<!-- claude-kit:guidelines end -->"
BLOCK = f"{START}\n규칙\n{END}\n"


class SyncTextTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(sync_text("", "규칙\n"), BLOCK)

    def test_append(self):
        self.assertEqual(sync_text("내 글", "규칙\n"), "내 글\n\n" + BLOCK)

    def test_replace_only_block(self):
        self.assertEqual(sync_text(f"앞\n{START}\n옛것\n{END}\n뒤", "규칙\n"), f"앞\n{BLOCK}뒤")

    def test_same_is_noop(self):
        self.assertEqual(sync_text("앞\n" + BLOCK, "규칙\n"), "앞\n" + BLOCK)

    def test_broken_markers(self):
        for bad in (f"앞\n{START}\n글", f"글\n{END}", f"{END}\n{START}", BLOCK + BLOCK):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                sync_text(bad, "규칙\n")


class HookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name) / "CLAUDE.md"

    def run_hook(self):
        env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.target.parent), CLAUDE_PLUGIN_ROOT=str(PLUGIN))
        done = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        return done.stdout

    def test_run_creates_file(self):
        self.run_hook()
        body = (PLUGIN / "guidelines.md").read_text(encoding="utf-8")
        self.assertEqual(self.target.read_text(encoding="utf-8"), f"{START}\n{body.strip()}\n{END}\n")

    def test_run_keeps_crlf_and_bom(self):
        before = b"\xef\xbb\xbf" + "내 글\r\n".encode()
        self.target.write_bytes(before)
        self.run_hook()
        after = self.target.read_bytes()
        self.assertTrue(after.startswith(before))
        self.assertIn(END.encode(), after)
        self.assertNotIn(b"\n", after.replace(b"\r\n", b""))

    def test_run_replaces_block_in_mixed_endings(self):
        head, tail = "앞\n중간\r\n".encode(), "뒤\n끝\r\n".encode()
        self.target.write_bytes(head + f"{START}\r\n옛것\r\n{END}\r\n".encode() + tail)
        self.run_hook()
        after = self.target.read_bytes()
        self.assertTrue(after.startswith(head + START.encode()) and after.endswith(END.encode() + b"\r\n" + tail))
        self.assertNotIn("옛것".encode(), after)

    def test_run_twice_does_not_write(self):
        self.run_hook()
        first = self.target.stat().st_mtime_ns
        self.run_hook()
        self.assertEqual(self.target.stat().st_mtime_ns, first)

    def test_run_broken_marker_keeps_bytes(self):
        before = f"앞\n{START}\n글".encode()
        self.target.write_bytes(before)
        self.assertIn("표시 구역", json.loads(self.run_hook())["systemMessage"])
        self.assertEqual(self.target.read_bytes(), before)

    def test_run_not_utf8_keeps_bytes(self):
        before = "한글".encode("cp949")
        self.target.write_bytes(before)
        self.assertIn("UTF-8", json.loads(self.run_hook())["systemMessage"])
        self.assertEqual(self.target.read_bytes(), before)

    def test_skill_has_plugin_prefix(self):
        self.assertIn("`ui-ux-pro-max:ui-ux-pro-max`", (PLUGIN / "guidelines.md").read_text(encoding="utf-8"))

    def test_no_excluded_skills(self):
        body = (PLUGIN / "guidelines.md").read_text(encoding="utf-8")
        for name in ("autowork", "frontend-design", "karpathy"):
            self.assertNotIn(name, body)


if __name__ == "__main__":
    unittest.main()
