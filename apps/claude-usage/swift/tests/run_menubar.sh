#!/bin/bash
# آزمونِ خواندنِ منبعِ حقیقت و قاعدهٔ نوار — روی پوشهٔ موقت، هیچ‌وقت فایلِ زنده.
# کدِ سطحِ بالا فقط در فایلی به نامِ main.swift مجاز است، پس کپی می‌شود.
set -euo pipefail
cd "$(dirname "$0")/.."
TMP="$(mktemp -d)"
cp tests/test_menubar.swift "$TMP/main.swift"
swiftc -O Sources/OpenCode.swift Sources/OpenRouter.swift Sources/Calls.swift "$TMP/main.swift" -o "$TMP/test_menubar" 2>&1 | grep -v warning || true
[ -x "$TMP/test_menubar" ] || { echo "ساختِ آزمون شکست خورد"; exit 1; }
"$TMP/test_menubar"
