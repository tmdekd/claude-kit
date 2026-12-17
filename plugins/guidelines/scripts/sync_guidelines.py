"""CLAUDE.md 안의 표시 구역만 guidelines.md 내용으로 맞춘다. 구역 밖은 바꾸지 않는다."""

import json
import os
import sys
from pathlib import Path

START = "<!-- claude-kit:guidelines start -->"
END = "<!-- claude-kit:guidelines end -->"


def sync_text(current: str, body: str) -> str:
    nl = "\r\n" if "\r\n" in current else "\n"
    block = nl.join([START, *body.strip().splitlines(), END, ""])
    counts = (current.count(START), current.count(END))
    if counts == (0, 0):
        if not current:
            return block
        gap = "" if current.endswith(nl * 2) else nl if current.endswith(nl) else nl * 2
        return current + gap + block
    start, end = current.find(START), current.find(END)
    if counts != (1, 1) or end < start:
        raise ValueError("표시 구역의 시작과 끝이 맞지 않음")
    return current[:start] + block + current[end + len(END):].removeprefix(nl)


def warn(reason: str) -> None:
    """사용자 화면에 보이는 훅 출력. 그냥 출력하면 Claude에게만 전달된다."""
    print(json.dumps({"systemMessage": f"claude-kit 지침을 넣지 못함: {reason}"}, ensure_ascii=False))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    target = (config / "CLAUDE.md").resolve()
    tmp = target.with_name(f"CLAUDE.md.{os.getpid()}.tmp")
    try:
        body = (Path(__file__).resolve().parents[1] / "guidelines.md").read_text(encoding="utf-8")
        current = target.read_bytes().decode("utf-8") if target.exists() else ""
        updated = sync_text(current, body)
        if updated != current:
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_bytes(updated.encode("utf-8"))
            os.replace(tmp, target)
    except UnicodeDecodeError:
        warn(f"{target} 파일이 UTF-8이 아님")
    except (OSError, ValueError) as error:
        tmp.unlink(missing_ok=True)
        warn(f"{error} ({target})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
