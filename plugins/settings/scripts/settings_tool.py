"""추천 설정을 보여 주고(list), 고른 항목만 settings.json에 쓴다(apply <id>...)."""

import json
import os
import shutil
import sys
from pathlib import Path

ITEMS = json.loads((Path(__file__).resolve().parents[1] / "recommended.json").read_text(encoding="utf-8"))
CONFIG = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
SETTINGS = (CONFIG / "settings.json").resolve()
STATUSLINE = "plugins/data/statusline-claude-kit/statusline-command.sh"


def load() -> dict:
    if not SETTINGS.exists():
        return {}
    data = json.loads(SETTINGS.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("맨 바깥이 객체가 아님")
    for key in ("modelSettings", "extraKnownMarketplaces"):
        if not isinstance(data.get(key, {}), dict):
            raise ValueError(f"{key} 값이 객체가 아님")
        for name, entry in data.get(key, {}).items():
            if not isinstance(entry, dict):
                raise ValueError(f"{key}의 {name} 값이 객체가 아님")
    return data


def target(settings: dict, item: dict) -> tuple[dict, str, object]:
    """항목이 쓸 곳(객체, 키)과 쓸 값. 객체는 settings 안의 것이라 그대로 고치면 된다."""
    item_id, value = item["id"], item["value"]
    if item_id.startswith("autoUpdate:"):
        name = item_id.partition(":")[2]
        source = {"source": {"source": "github", "repo": value}}
        entry = settings.setdefault("extraKnownMarketplaces", {}).setdefault(name, source)
        return entry, "autoUpdate", True
    if item_id == "modelSettings":
        mine = settings.get("modelSettings", {})
        value = {**mine, **{name: {**mine.get(name, {}), **new} for name, new in value.items()}}
    elif item_id == "statusLine":
        base = CONFIG.as_posix() if os.environ.get("CLAUDE_CONFIG_DIR") else "$HOME/.claude"
        value = {"type": "command", "command": f'bash "{base}/{STATUSLINE}"', "refreshInterval": 30}
    return settings, item_id, value


def list_items() -> None:
    rows = []
    for item in ITEMS:
        place, key, value = target(load(), item)
        current = place.get(key)
        rows.append({"id": item["id"], "label": item["label"], "current": current,
                     "recommended": value, "same": current == value})
    print(json.dumps(rows, ensure_ascii=False, indent=2))


def apply(ids: list[str]) -> None:
    items = {item["id"]: item for item in ITEMS}
    unknown = [i for i in ids if i not in items]
    if unknown or not ids:
        raise ValueError(f"목록에 없는 항목: {', '.join(unknown) or '(고른 항목 없음)'}")
    if "statusLine" in ids and not (CONFIG / STATUSLINE).exists():
        raise ValueError("상태줄 스크립트가 아직 없음. statusline 플러그인을 설치하고 새 세션을 연 뒤 다시 실행")
    settings = load()
    for item_id in ids:
        place, key, value = target(settings, items[item_id])
        place[key] = value
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    if SETTINGS.exists():
        shutil.copyfile(SETTINGS, SETTINGS.with_name("settings.json.claude-kit.bak"))
    tmp = SETTINGS.with_name(f"settings.json.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, SETTINGS)
    print(f"바꾼 항목: {', '.join(ids)}\n파일: {SETTINGS}")


def main(args: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        if args == ["list"]:
            list_items()
        elif args[:1] == ["apply"]:
            apply(args[1:])
        else:
            raise ValueError("사용법: settings_tool.py list | apply <id>...")
    except (OSError, ValueError) as error:
        print(f"settings.json을 바꾸지 않음: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
