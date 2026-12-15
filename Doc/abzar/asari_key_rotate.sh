#!/bin/bash
# چرخاندنِ کلیدِ Asari — کلید از stdin می‌آید، هیچ‌جا چاپ نمی‌شود.
# استفاده:  printf '%s' "$NEW_KEY" | Doc/abzar/asari_key_rotate.sh
# آزمونِ خشک: printf '%s' "dummy-key-at-least-20-chars" | Doc/abzar/asari_key_rotate.sh --khoshk
# نکته: `security ... -w "$new"` برای یک لحظه کلید را در argv می‌گذارد (تنها
# راهِ رسمیِ همین دستور است). مقدار نه در فایلِ موقت می‌نشیند نه در لاگ.
set -euo pipefail

new="$(cat)"
if [ "${#new}" -lt 20 ]; then
  echo "کلید کوتاه است (کمتر از ۲۰ نویسه) — چیزی عوض نشد." >&2
  exit 1
fi
case "$new" in
  *[[:space:]]*)
    echo "کلید فاصله/خطِ تازه دارد — چیزی عوض نشد." >&2
    exit 1
    ;;
esac

if [ "${1:-}" = "--khoshk" ]; then
  echo "خشک: کلید معتبر است؛ Keychain و ~/.dsh/.env دست‌نخورده ماندند."
  exit 0
fi

security add-generic-password -U -s habib-claude-asari -a default-vscode -w "$new" >/dev/null

# ~/.dsh/.env: فقط خطِ ASARI_API_KEY عوض می‌شود؛ بقیهٔ خط‌ها دست‌نخورده.
# کد از `-c` می‌آید و کلید از stdin؛ پس کلید در argv نمی‌نشیند.
printf '%s' "$new" | python3 -c '
import os
import pathlib
import sys

key = sys.stdin.read().strip()
p = pathlib.Path.home() / ".dsh/.env"
lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
lines = [line for line in lines if not line.startswith("ASARI_API_KEY=")]
lines.append("ASARI_API_KEY=" + key)
# اتمیک + 0600: قطع‌شدنِ وسطِ نوشتن نباید .env (با کلیدِ OpenRouter) را خراب کند
# و فایلِ تازه هم نباید مجوزِ پیش‌فرض بگیرد (سنجیده ۱۰ دسامبر ۲۰۲۶).
tmp = p.with_name(".env.tmp")
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # از لحظهٔ ساخت 0600
with os.fdopen(fd, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
os.replace(tmp, p)
'

unset new
echo "چرخید: Keychain و ~/.dsh/.env به‌روز شدند (مقدار چاپ نشد)."
