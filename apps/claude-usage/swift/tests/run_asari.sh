#!/bin/bash
# آزمونِ تبِ Asari — روی پوشهٔ موقت، بی‌دست‌زدن به فایلِ زنده.
# کدِ سطحِ بالا فقط در main.swift مجاز است، پس تست کپی می‌شود.
set -euo pipefail
cd "$(dirname "$0")/.."
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# ۰) نگهبانِ سیمِ داده (۱۰ دسامبر ۲۰۲۶): خودِ تست فقط Asari.swift را می‌دید،
# پس حذفِ `asari:` از App.swift هم کامپایل می‌شد و تست ۱۰/۱۰ سبز می‌ماند.
# حالا کلِ اپ typecheck می‌شود و پارامترِ `asari` در Panel.swift پیش‌فرض ندارد؛
# پس فراموش‌کردنِ سیم، همین‌جا خطای کامپایل است.
if ! swiftc -typecheck -parse-as-library -target arm64-apple-macos14.0 \
    Sources/Usage.swift Sources/Transcript.swift Sources/Rules.swift Sources/Alarms.swift \
    Sources/OpenCode.swift Sources/OpenRouter.swift Sources/Calls.swift Sources/Asari.swift \
    Sources/PanelView.swift Sources/Panel.swift Sources/App.swift > "$TMP/typecheck.txt" 2>&1; then
  echo "نگهبانِ سیمِ داده قرمز شد — اپ کامپایل نمی‌شود (احتمالاً asari پاس داده نشده):"
  grep -m5 "error:" "$TMP/typecheck.txt" || tail -5 "$TMP/typecheck.txt"
  exit 1
fi

# ۱) آزمونِ خواندنِ داده و متنِ تب
cp tests/test_asari.swift "$TMP/main.swift"
swiftc -O Sources/OpenCode.swift Sources/OpenRouter.swift Sources/Calls.swift \
  Sources/Asari.swift "$TMP/main.swift" -o "$TMP/test_asari" 2>&1 | grep -v warning || true
[ -x "$TMP/test_asari" ] || { echo "ساختِ آزمونِ Asari شکست خورد"; exit 1; }
"$TMP/test_asari"
