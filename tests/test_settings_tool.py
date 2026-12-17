"""설정 도우미 테스트. 임시 설정 폴더만 쓴다."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "plugins" / "settings" / "scripts" / "settings_tool.py"
IDS = ["model", "effortLevel", "modelSettings", "advisorModel", "autoUpdate:claude-kit",
       "autoUpdate:superpowers-marketplace", "autoUpdate:karpathy-skills", "statusLine"]


class SettingsToolTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.config = Path(tmp.name)
        self.file = self.config / "settings.json"

    def run_tool(self, *args):
        env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.config))
        return subprocess.run([sys.executable, str(TOOL), *args], env=env, capture_output=True, encoding="utf-8")

    def write(self, data):
        self.file.write_text(json.dumps(data), encoding="utf-8")

    def apply(self, *ids):
        done = self.run_tool("apply", *ids)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        return json.loads(self.file.read_text(encoding="utf-8"))

    def assert_refused(self, *args):
        before = self.file.read_bytes()
        done = self.run_tool(*args)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.file.read_bytes(), before)
        self.assertNotIn("Traceback", done.stderr)
        return done.stderr

    def test_list_does_not_write(self):
        items = json.loads(self.run_tool("list").stdout)
        self.assertEqual([i["id"] for i in items], IDS)
        self.assertEqual(set(items[0]), {"id", "label", "current", "recommended", "same"})
        self.assertFalse(any(i["same"] for i in items))
        self.assertFalse(self.file.exists())

    def test_list_shows_current_and_same(self):
        self.write({"model": "sonnet", "effortLevel": "low"})
        model, effort = json.loads(self.run_tool("list").stdout)[:2]
        self.assertEqual((model["current"], model["same"]), ("sonnet", True))
        self.assertEqual((effort["current"], effort["recommended"], effort["same"]), ("low", "xhigh", False))

    def test_apply_only_chosen(self):
        before = {"model": "opus", "theme": "light", "env": {"A": "1"}}
        self.write(before)
        self.assertEqual(self.apply("effortLevel"), {**before, "effortLevel": "xhigh"})

    def test_apply_creates_file(self):
        self.assertEqual(self.apply("model", "advisorModel"), {"model": "sonnet", "advisorModel": "opus"})

    def test_model_settings_merge(self):
        mine = {"effortLevel": "low"}
        self.write({"modelSettings": {"my-model": mine, "claude-opus-5-5": {**mine, "maxEffortLevel": "high"}}})
        result = self.apply("modelSettings")["modelSettings"]
        self.assertEqual(result["my-model"], mine)
        self.assertEqual(result["claude-opus-5-5"],
                         {"effortLevel": "high", "maxEffortLevel": "high", "autoCompactWindow": 400000})
        self.assertEqual(result["claude-fable-5-2"], {"effortLevel": "xhigh", "autoCompactWindow": "auto"})
        self.assertEqual(result["claude-sonnet-5-5"], {"effortLevel": "xhigh", "autoCompactWindow": 400000})

    def test_auto_update_keeps_source(self):
        mine = {"source": {"source": "directory", "path": "D:/kit"}}
        self.write({"extraKnownMarketplaces": {"claude-kit": mine, "other": mine}})
        result = self.apply("autoUpdate:claude-kit", "autoUpdate:karpathy-skills")["extraKnownMarketplaces"]
        self.assertEqual(result, {
            "claude-kit": {**mine, "autoUpdate": True},
            "other": mine,
            "karpathy-skills": {
                "source": {"source": "github", "repo": "forrestchang/andrej-karpathy-skills"},
                "autoUpdate": True,
            },
        })

    def test_statusline(self):
        script = self.config / "plugins" / "data" / "statusline-claude-kit" / "statusline-command.sh"
        script.parent.mkdir(parents=True)
        script.write_text("exit 0\n")
        self.assertEqual(self.apply("statusLine")["statusLine"], {
            "type": "command", "command": f'bash "{script.as_posix()}"', "refreshInterval": 30,
        })

    def test_statusline_default_config_dir(self):
        home = self.config / "home"
        script = home / ".claude" / "plugins" / "data" / "statusline-claude-kit" / "statusline-command.sh"
        script.parent.mkdir(parents=True)
        script.write_text("exit 0\n")
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        env.update(HOME=str(home), USERPROFILE=str(home))
        subprocess.run([sys.executable, str(TOOL), "apply", "statusLine"], env=env, check=True, capture_output=True)
        settings = json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["statusLine"]["command"],
                         'bash "$HOME/.claude/plugins/data/statusline-claude-kit/statusline-command.sh"')

    def test_statusline_missing_script(self):
        self.write({"model": "opus"})
        self.assertIn("새 세션", self.assert_refused("apply", "model", "statusLine"))

    def test_broken_json(self):
        for text in ("{", "[]", '{"modelSettings": "x"}', '{"modelSettings": {"claude-opus-5-5": 1}}',
                     '{"extraKnownMarketplaces": {"claude-kit": null}}'):
            self.file.write_text(text)
            with self.subTest(text=text):
                self.assert_refused("list")
                self.assert_refused("apply", "modelSettings")

    def test_unknown_id(self):
        self.write({})
        self.assertIn("nope", self.assert_refused("apply", "model", "nope"))

    def test_backup(self):
        self.write({"model": "opus"})
        before = self.file.read_bytes()
        self.apply("model")
        self.assertEqual((self.config / "settings.json.claude-kit.bak").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
