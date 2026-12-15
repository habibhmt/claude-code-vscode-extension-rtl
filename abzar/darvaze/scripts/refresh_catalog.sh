#!/bin/bash
# تازه‌سازیِ زنجیرهٔ فهرستِ مدل — فقط داده می‌سازد، هیچ کلیدی چاپ نمی‌کند.
# ۱) دروازه را مجبور به merge می‌کند (منبع: providers.toml)
# ۲) کاتالوگِ ایستای OpenRouter را نو می‌کند (همان اسکریپتِ رسمی، بی‌کلید)
# ۳) caps کرکرهٔ VS Code را از نو می‌سازد
# ۴) کشِ هارنس‌ها را هم‌گام و برای مدلِ تازه نوتیفِ مک می‌زند
# ۵) کشِ انتخابگرِ Claude Code را تازه می‌کند
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
LOG="$HOME/Library/Logs/darvaze-catalog.log"
mkdir -p "$(dirname "$LOG")"

say() { echo "$(date '+%Y-%m-%dT%H:%M:%S') $*" >>"$LOG"; }

say "شروع"
code=$(curl -fsS --max-time 25 -o /tmp/darvaze-models.json \
  -w '%{http_code}' http://127.0.0.1:50990/local/models.json 2>/dev/null || echo 000)
say "دروازه: $code"
[ "$code" = "200" ] || say "هشدار: دروازه جواب نداد؛ با فهرستِ روی دیسک ادامه می‌دهم"

python3 "$ROOT/abzar/darvaze/scripts/refresh_openrouter_catalog.py" >>"$LOG" 2>&1
say "کاتالوگِ OpenRouter: خروج $?"
python3 "$ROOT/abzar/darvaze/scripts/saz_model_caps_picker.py" >>"$LOG" 2>&1
say "caps: خروج $?"
python3 "$ROOT/abzar/darvaze/scripts/saz_pricing.py" >>"$LOG" 2>&1
say "قیمت‌ها: خروج $?"
python3 "$ROOT/abzar/darvaze/scripts/sync_harness_models.py" >>"$LOG" 2>&1
say "هارنس‌ها: خروج $?"
python3 "$ROOT/abzar/darvaze/scripts/opencode_picker.py" >>"$LOG" 2>&1
say "انتخابگرِ Claude Code: خروج $?"

size=$(stat -f%z "$LOG" 2>/dev/null || echo 0)
if [ "$size" -gt 5242880 ]; then mv "$LOG" "$LOG.1"; fi
say "پایان"
