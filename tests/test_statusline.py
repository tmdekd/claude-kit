"""상태줄 스크립트의 사용량 공유와 복사 훅 테스트. HOME 을 임시 폴더로 바꿔 실제 공유 파일은 건드리지 않는다."""

import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "statusline"
SCRIPT = PLUGIN / "statusline-command.sh"
BASH = shutil.which("bash")


def rate_limits(p5, r5, p7, r7):
    return {
        "five_hour": {"used_percentage": p5, "resets_at": r5},
        "seven_day": {"used_percentage": p7, "resets_at": r7},
    }


class SharedRateLimitTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        (self.home / ".claude").mkdir()
        self.rl_file = self.home / ".claude" / "statusline-rate-limits"
        now = int(time.time())
        self.r5 = now + 4 * 3600
        self.r7 = now + 2 * 3600

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def run_script(self, file_row, limits):
        self.rl_file.write_bytes((file_row + "\n").encode())
        data = {"model": {"display_name": "M"}, "cwd": str(self.home)}
        if limits:
            data["rate_limits"] = limits
        env = dict(os.environ, HOME=str(self.home))
        out = subprocess.run([BASH, str(SCRIPT)], input=json.dumps(data), env=env,
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
        return out.splitlines()[1]

    def test_other_account_with_later_reset_is_ignored(self):
        # 다른 계정이 남긴 7d 99% (초기화가 16시간 늦음) 가 이 창의 15% 를 덮으면 안 된다
        line = self.run_script(f"17 {self.r5} 99 {self.r7 + 16 * 3600}",
                               rate_limits(17, self.r5, 15, self.r7))
        self.assertEqual(line, "5h 17%  ·  7d 15%")
        self.assertEqual(self.rl_file.read_text().split(), ["17", str(self.r5), "15", str(self.r7)])

    def test_other_account_with_earlier_reset_is_ignored(self):
        line = self.run_script(f"50 {self.r5} 90 {self.r7}",
                               rate_limits(10, self.r5, 20, self.r7 + 86400))
        self.assertEqual(line, "5h 10%  ·  7d 20%")

    def test_same_account_takes_newer_values(self):
        # 같은 계정의 응답 없는 창: 다른 창이 남긴 큰 값을 쓴다
        line = self.run_script(f"30 {self.r5} 40 {self.r7}",
                               rate_limits(10, self.r5, 10, self.r7))
        self.assertEqual(line, "5h 30%  ·  7d 40%")

    def test_same_account_expired_5h_uses_file(self):
        line = self.run_script(f"20 {self.r5} 10 {self.r7}",
                               rate_limits(80, int(time.time()) - 60, 10, self.r7))
        self.assertEqual(line, "5h 20%  ·  7d 10%")

    def test_file_without_7d_keeps_5h(self):
        # 파일에 7d 가 없으면 계정을 가릴 수 없으니 5h 는 그대로 나눠 쓴다
        line = self.run_script(f"60 {self.r5} - 0", rate_limits(10, self.r5, 10, self.r7))
        self.assertEqual(line, "5h 60%  ·  7d 10%")

    def test_no_own_values_uses_file(self):
        line = self.run_script(f"20 {self.r5} 40 {self.r7}", None)
        self.assertEqual(line, "5h 20%  ·  7d 40%")


class ConfigDirTest(unittest.TestCase):
    def test_reads_settings_in_config_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "settings.json").write_text('{"autoCompactWindow": 400000}')
            data = {"model": {"display_name": "M"}, "cwd": tmp, "context_window": {"total_input_tokens": 8200}}
            env = dict(os.environ, HOME=str(Path(tmp) / "home"), CLAUDE_CONFIG_DIR=tmp)
            out = subprocess.run([BASH, str(SCRIPT)], input=json.dumps(data), env=env,
                                 capture_output=True, text=True, encoding="utf-8", check=True).stdout
        self.assertIn("8k/400k", out)

    def test_model_alias(self):
        # 버전 이름의 값이 먼저이고, 없으면 별칭의 값을 쓴다
        cases = [
            ({"opus": {"autoCompactWindow": 300000}}, "8k/300k"),
            ({"opus": {"autoCompactWindow": 300000}, "claude-opus-5-6": {"effortLevel": "low"}}, "8k/300k"),
            ({"opus": {"autoCompactWindow": 300000}, "claude-opus-5-6": {"autoCompactWindow": "auto"}}, "8k/auto"),
            ({"sonnet": {"autoCompactWindow": 300000}}, "8k/auto"),
        ]
        for settings, expected in cases:
            with self.subTest(settings=settings), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "settings.json").write_text(json.dumps({"modelSettings": settings}))
                data = {"model": {"id": "claude-opus-5-6[1m]", "display_name": "M"}, "cwd": tmp,
                        "context_window": {"total_input_tokens": 8200}}
                env = dict(os.environ, HOME=str(Path(tmp) / "home"), CLAUDE_CONFIG_DIR=tmp)
                out = subprocess.run([BASH, str(SCRIPT)], input=json.dumps(data), env=env,
                                     capture_output=True, text=True, encoding="utf-8", check=True).stdout
                self.assertIn(expected, out)


class CopyHookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # 사용자 이름에 공백이 있는 PC
        self.root = Path(tmp.name) / "plugin root"
        self.data = Path(tmp.name) / "my data" / "statusline-claude-kit"
        shutil.copytree(PLUGIN, self.root)
        self.copy = self.data / "statusline-command.sh"

    def run_hook(self):
        hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        command = hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=str(self.root), CLAUDE_PLUGIN_DATA=str(self.data))
        subprocess.run([BASH, "-c", command], env=env, check=True)

    def test_hook_copies_script(self):
        self.run_hook()
        self.assertEqual(self.copy.read_bytes(), SCRIPT.read_bytes())

    def test_hook_keeps_same_copy(self):
        # 다른 창이 쓰는 중일 수 있으므로 같으면 건드리지 않는다
        self.run_hook()
        first = self.copy.stat().st_mtime_ns
        self.run_hook()
        self.assertEqual(self.copy.stat().st_mtime_ns, first)

    def test_hook_updates_old_copy(self):
        self.data.mkdir(parents=True)
        self.copy.write_text("old")
        old_file = self.copy.stat().st_ino
        self.run_hook()
        self.assertEqual(self.copy.read_bytes(), SCRIPT.read_bytes())
        self.assertNotEqual(self.copy.stat().st_ino, old_file)  # 제자리에 덮어쓰지 않고 바꿔치기
        self.assertEqual(list(self.data.iterdir()), [self.copy])


if __name__ == "__main__":
    unittest.main()
