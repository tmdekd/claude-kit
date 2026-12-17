"""레포 전체 검사: 묶음 목록, 복사한 스킬, 개인 정보."""

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / "plugins"


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, encoding="utf-8").stdout


OWN = ["guidelines", "settings", "statusline", "eli5", "ui-ux-pro-max", "progress-panel"]
KIT_CORE = OWN + [
    "superpowers@superpowers-marketplace",
    "andrej-karpathy-skills@karpathy-skills",
    "mattpocock-skills@claude-plugins-official",
    "frontend-design@claude-plugins-official",
    "commit-commands@claude-plugins-official",
    "security-guidance@claude-plugins-official",
]
KIT = ["kit-core"] + [f"{name}@knowledge-work-plugins" for name in
                      ("engineering", "data", "design", "productivity", "cowork-plugin-management")]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class MarketplaceTest(unittest.TestCase):
    def test_bundles(self):
        for name, expected in (("kit-core", KIT_CORE), ("kit", KIT)):
            manifest = read_json(PLUGINS / name / ".claude-plugin" / "plugin.json")
            self.assertCountEqual(manifest["dependencies"], expected)

    def test_marketplace(self):
        market = read_json(ROOT / ".claude-plugin" / "marketplace.json")
        self.assertEqual(market["name"], "claude-kit")
        self.assertCountEqual(market["allowCrossMarketplaceDependenciesOn"], [
            "superpowers-marketplace", "karpathy-skills", "claude-plugins-official", "knowledge-work-plugins"])
        sources = {p["name"]: p["source"] for p in market["plugins"]}
        expected = {p.name: f"./plugins/{p.name}" for p in PLUGINS.iterdir()}
        expected["progress-panel"] = {"source": "github", "repo": "tmdekd/cc-progress-panel"}
        self.assertEqual(sources, expected)
        self.assertCountEqual(sources, OWN + ["kit-core", "kit"])

    def test_no_version(self):
        for manifest in PLUGINS.glob("*/.claude-plugin/plugin.json"):
            self.assertNotIn("version", read_json(manifest), manifest)


class UiUxProMaxTest(unittest.TestCase):
    def test_ui_search_runs(self):
        done = subprocess.run([sys.executable, "scripts/search.py", "keyboard focus modal", "--domain", "ux"],
                              cwd=PLUGINS / "ui-ux-pro-max" / "skills" / "ui-ux-pro-max",
                              env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.strip())

    def test_ui_license(self):
        self.assertIn("MIT License", (PLUGINS / "ui-ux-pro-max" / "LICENSE").read_text(encoding="utf-8"))


class PrivateInfoTest(unittest.TestCase):
    def test_no_private_info(self):
        names = [n for n in (os.environ.get("USERNAME"), git("config", "user.email").strip()) if n]
        name = re.compile("|".join(map(re.escape, names)) or r"(?!)", re.IGNORECASE)
        path = re.compile(r"[a-z]:[\\/]+users[\\/]+\w", re.IGNORECASE)
        # 외부 스킬의 예시 코드에 든 가짜 경로
        stacks = "plugins/ui-ux-pro-max/skills/ui-ux-pro-max/data/stacks/"
        examples = {stacks + "avalonia.csv", stacks + "javafx.csv"}
        found = []
        for file in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0"):
            if file and (ROOT / file).is_file():
                text = (ROOT / file).read_text(encoding="utf-8", errors="ignore")
                if name.search(text) or (file not in examples and path.search(text)):
                    found.append(file)
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
