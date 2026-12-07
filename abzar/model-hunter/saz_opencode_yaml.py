#!/usr/bin/env python3
"""بلوکِ «opencode» را در پیکربندیِ دیپ‌سیک می‌سازد — ۳۷ مدلِ اوپن کد از خودِ دروازه.

حبیب، ۴ دسامبر ۲۰۲۶ ۰۳:۲۹: «بساز، ۳۷ مدل اوپن کد رو اضافه کن».

چرا این فایل: عدد و نام از فایلِ خودِ دروازه خوانده می‌شود
(`abzar/darvaze/.runtime/opencode-go/merged-models.json` — همان منبعی که `/v1/models`
از آن سرو می‌شود)، نه از حافظه. «عدد فقط در یک فایل» (CLAUDE.md پروژه).

کارِ فایل، سه چیز و فقط سه چیز:
  ۱) خواندنِ ردیف‌های `provider == "opencode"` از فایلِ دروازه؛
  ۲) ساختنِ متنِ بلوکِ YAML با همان تورفتگیِ بلوکِ `darvaze` در
     `~/.dsh/profiles/desktop/cordis.patch.yml`؛
  ۳) جای‌گذاریِ آن بلوک **اولِ `providers`** (پیش از `darvaze:`) — اگر بلوکِ
     قبلی هست، همان را کامل جایگزین می‌کند (اجرای دوباره، بلوکِ دوتایی نمی‌سازد).
     چرا اول: در باندلِ اپ `orderModelProviders` فقط `deepseek-account` و
     `deepseek-official` را جلو می‌برد و بقیه را به ترتیبِ خودشان می‌گذارد، پس
     جای بلوک در همین فایل، ترتیبِ منو است. تعریف ۳۵: «اوپن کد اولِ فهرست».

`--dry` متن را چاپ می‌کند و نمی‌نویسد؛ `--file` مسیرِ پیکربندی را عوض می‌کند (برای آزمون).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GATEWAY = REPO / "abzar/darvaze/.runtime/opencode-go/merged-models.json"
TARGET = Path(os.path.expanduser("~/.dsh/profiles/desktop/cordis.patch.yml"))

#: برچسبِ پرووایدر روی هر ردیف — همان چیزی که در کلود کدِ VS Code «OpenCode Go» است
#: (`vscode_model_catalog.cjs::PROVIDER_LABEL`). سرتیترِ گروه در منوی دیپ‌سیک از
#: کلیدِ همین بلوک می‌آید و جدا از این برچسب است.
LABEL = "OpenCode Go"

#: کلیدِ متغیرِ محیطیِ کلید — دروازه کلید نمی‌خواهد ولی هدرِ آن از این رشته ساخته می‌شود
#: (`~/.dsh/.env`، همان `HABIB_OPENCODE_KEY` که بلوکِ `darvaze` استفاده می‌کند).
API_KEY_ENV = "HABIB_OPENCODE_KEY"
BASE_URL = "http://127.0.0.1:50990/v1"

#: سطح‌هایی که دیپ‌سیک می‌شناسد (`picker.js::THINKING_LEVELS`).
LEVELS = ("off", "minimal", "low", "medium", "high", "xhigh", "max")


def gateway_rows(path: Path = GATEWAY) -> list[dict]:
    """ردیف‌های اوپن کد از فایلِ دروازه، به ترتیبِ همان فایل."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit(f"فایلِ دروازه فهرست نیست: {path}")
    rows = [r for r in data if isinstance(r, dict) and r.get("provider") == "opencode"]
    ids = [r.get("id") for r in rows]
    if len(set(ids)) != len(ids):
        raise SystemExit("شناسهٔ تکراری در فایلِ دروازه")
    return rows


def inputs_of(modality: str | None) -> list[str]:
    """`text/image/application->text` ⇒ [text, image] — فقط چیزهایی که دیپ‌سیک می‌شناسد."""
    left = str(modality or "").split("->")[0]
    parts = [p.strip() for p in left.split("/") if p.strip()]
    out = [p for p in ("text", "image") if p in parts]
    return out or ["text"]


def efforts_of(effort) -> dict[str, str]:
    """فهرستِ سطح‌های دروازه ⇒ نگاشتِ دیپ‌سیک؛ `none` همان `off` است."""
    out: dict[str, str] = {}
    for level in effort or []:
        if level == "none":
            out["off"] = "none"
        elif level in LEVELS:
            out[level] = level
    if not any(k != "off" for k in out):
        return {}
    return {k: out[k] for k in LEVELS if k in out}


def _q(text: str) -> str:
    """رشتهٔ YAML؛ فقط وقتی نقل‌قول لازم است."""
    if text and all(ch not in text for ch in ":#{}[]&*!|>'\"%@`"):
        return text
    return json.dumps(text, ensure_ascii=False)


def block(rows: list[dict], indent: str = "      ") -> str:
    """متنِ کاملِ بلوکِ `opencode:` با همان تورفتگیِ بلوک‌های همسایه."""
    lines = [
        f"{indent}opencode:",
        f"{indent}  apiKeyEnv: {API_KEY_ENV}",
        f"{indent}  api: openai-completions",
        f"{indent}  baseURL: {BASE_URL}",
        f"{indent}  models:",
    ]
    for row in rows:
        rid = str(row.get("id") or "").strip()
        name = str(row.get("name") or rid).strip()
        lines.append(f"{indent}    - id: {_q(rid)}")
        lines.append(f"{indent}      name: {_q(name + ' · ' + LABEL)}")
        ctx = row.get("context")
        if isinstance(ctx, (int, float)) and ctx > 0:
            lines.append(f"{indent}      contextWindow: {int(ctx)}")
        lines.append(f"{indent}      input:")
        for part in inputs_of(row.get("modality")):
            lines.append(f"{indent}        - {part}")
        efforts = efforts_of(row.get("effort"))
        if efforts:
            lines.append(f"{indent}      reasoningEfforts:")
            for key, value in efforts.items():
                lines.append(f"{indent}        {key}: {value}")
    return "\n".join(lines) + "\n"


def splice(text: str, new_block: str, key: str = "opencode", before: str = "      darvaze:") -> str:
    """بلوکِ `key` را جای بلوکِ قبلی می‌گذارد، وگرنه پیش از `before` می‌نشاند.

    مرزِ پایانِ بلوک: اولین خطی که با تورفتگیِ کمتر (یا هم‌تراز با کلید) شروع شود.
    اگر بلوکِ قبلی پیدا نشد و لنگرِ `before` هم نبود، خطا — نه نوشتنِ کورکورانه.
    """
    lines = text.splitlines(keepends=True)
    # ۱) بلوکِ قبلی کامل برداشته می‌شود (هرجا که باشد)
    start = None
    for i, line in enumerate(lines):
        if line.startswith("      " + key + ":"):
            start = i
            break
    if start is not None:
        end = len(lines)
        for j in range(start + 1, len(lines)):
            if not lines[j].strip():
                continue
            indent = len(lines[j]) - len(lines[j].lstrip(" "))
            if indent <= 6:
                end = j
                break
        lines = lines[:start] + lines[end:]
    # ۲) پیش از لنگر می‌نشیند — جای بلوک، ترتیبِ منو است
    for i, line in enumerate(lines):
        if line.startswith(before):
            return "".join(lines[:i]) + new_block + "".join(lines[i:])
    raise SystemExit(f"لنگرِ «{before.strip()}» نبود — دست نزدم")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="بلوکِ opencode برای دیپ‌سیک")
    ap.add_argument("--file", default=str(TARGET), help="مسیرِ cordis.patch.yml")
    ap.add_argument("--gateway", default=str(GATEWAY), help="مسیرِ merged-models.json")
    ap.add_argument("--dry", action="store_true", help="فقط چاپ کن، ننویس")
    args = ap.parse_args(argv)

    target = Path(args.file)
    if not target.exists():
        raise SystemExit(f"پیکربندی پیدا نشد: {target}")
    rows = gateway_rows(Path(args.gateway))
    new_block = block(rows)
    old = target.read_text(encoding="utf-8")
    updated = splice(old, new_block)
    if args.dry:
        sys.stdout.write(new_block)
        return 0
    if updated == old:
        print("بی تغییر — بلوک از قبل همین بود")
        return 0
    backup = target.with_name(target.name + ".bak-opencode-" + time.strftime("%Y%m%d-%H%M%S"))
    shutil.copy2(target, backup)
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text(updated, encoding="utf-8")
    tmp.replace(target)
    print(f"{len(rows)} مدل نوشته شد · پیش‌نویس: {backup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
