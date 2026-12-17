"""임시 설정 폴더에 묶음을 실제로 설치해 본다. 네트워크를 쓰고 몇 분 걸린다.

python tests/slow/install_check.py [--source tmdekd/claude-kit]
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tests.test_repo import KIT, KIT_CORE  # noqa: E402

CLAUDE = shutil.which("claude")
CORE_MARKETS = ["obra/superpowers-marketplace", "forrestchang/andrej-karpathy-skills",
                "anthropics/claude-plugins-official"]


def claude(*args, config=None):
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_PLUGIN_DIRS"}
    if config:
        env["CLAUDE_CONFIG_DIR"] = config
    done = subprocess.run([CLAUDE, "plugin", *args], env=env, capture_output=True, encoding="utf-8")
    if done.returncode:
        sys.exit(f"실패: claude plugin {' '.join(args)}\n{done.stdout}{done.stderr}")
    return done.stdout


def full(names):
    return {n if "@" in n else f"{n}@claude-kit" for n in names}


def check_install(bundle, markets, expected):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as config:
        for market in markets:
            claude("marketplace", "add", market, config=config)
        claude("install", f"{bundle}@claude-kit", config=config)
        rows = [p for p in json.loads(claude("list", "--json", config=config))
                if not p["id"].endswith(("@inline", "@builtin", "@synced"))]
    ids = {p["id"] for p in rows}
    bad = [p for p in rows if not p.get("enabled") or p.get("errors")]
    if ids != expected or bad:
        sys.exit(f"실패: {bundle}\n빠짐 {sorted(expected - ids)}\n더 있음 {sorted(ids - expected)}\n오류 {bad}")
    print(f"통과: {bundle} (묶음 포함 {len(ids)}개)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=str(ROOT))
    source = parser.parse_args().source
    for path in [ROOT, *sorted((ROOT / "plugins").iterdir())]:
        claude("validate", str(path))
    print("통과: validate")
    core = full(KIT_CORE) | {"kit-core@claude-kit"}
    check_install("kit-core", [*CORE_MARKETS, source], core)
    check_install("kit", [*CORE_MARKETS, "anthropics/knowledge-work-plugins", source],
                  core | full(KIT) | {"kit@claude-kit"})


if __name__ == "__main__":
    main()
