#!/bin/bash
# پچ راست‌چین و دکمه‌های نوار برای پنل چت کپایلوت داخل وی‌اس‌کد.
# فایل‌ها کنار workbench.html می‌نشینند چون صفحه فقط فایل خودش را بار می‌کند.
# --revert برمی‌گرداند به نسخه پیش از پچ.

set -u
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WB="${COPILOT_WB:-/Applications/Visual Studio Code.app/Contents/Resources/app/out/vs/code/electron-browser/workbench}"
APP="/Applications/Visual Studio Code.app"
REAL=0
case "$WB" in
  "$APP"/*) REAL=1 ;;
esac
REVERT=0
if [ "${1:-}" = "--revert" ]; then REVERT=1; fi

LOCK_DIR="${TMPDIR:-/tmp}/crtl-copilot-patch.lock"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  echo "قفل: یک اجرای دیگر در جریان است" >&2
  exit 75
fi
echo $$ > "$LOCK_DIR/pid"
trap "rm -rf \"$LOCK_DIR\"" EXIT

HTML="$WB/workbench.html"
BACKUP="$WB/workbench.html.backup-pish-az-copilot"
CSS_DST="$WB/copilot-rtl.css"
JS_DST="$WB/copilot-rtl.js"

if [ ! -f "$HTML" ]; then
  echo "workbench.html پیدا نشد: $HTML" >&2
  exit 1
fi

sign_app() {
  [ "$REAL" = 1 ] || return 0
  codesign --force --sign - --preserve-metadata=identifier,entitlements,flags,runtime "$APP"
}

if [ "$REVERT" = 1 ]; then
  if [ -f "$BACKUP" ]; then cp "$BACKUP" "$HTML"; fi
  rm -f "$CSS_DST" "$JS_DST"
  if [ "$REAL" = 1 ]; then
    if ! sign_app; then
      echo "برگرداندن فایل‌ها شد، ولی امضای دوباره برنامه خطا داد" >&2
      exit 1
    fi
  fi
  echo "برگردانده شد: $WB"
  exit 0
fi

changed=0
if [ ! -f "$BACKUP" ]; then
  cp "$HTML" "$BACKUP"
fi
if ! cmp -s "$REPO_DIR/copilot-rtl.css" "$CSS_DST"; then
  cp "$REPO_DIR/copilot-rtl.css" "$CSS_DST"
  changed=1
fi
if ! cmp -s "$REPO_DIR/copilot-rtl.js" "$JS_DST"; then
  cp "$REPO_DIR/copilot-rtl.js" "$JS_DST"
  changed=1
fi

python3 - "$HTML" << 'HTMLPATCH'
import sys
p = sys.argv[1]
html = open(p, encoding="utf-8").read()
orig = html
css = "\t\t<link rel=\"stylesheet\" href=\"./copilot-rtl.css\">"
js = "\t<script src=\"./copilot-rtl.js\"></script>"
anchor_css = "<link rel=\"stylesheet\" href=\"../../../workbench/workbench.desktop.main.css\">"
anchor_js = "<script src=\"./workbench.js\" type=\"module\"></script>"
if "./copilot-rtl.css" not in html:
    if anchor_css not in html:
        sys.stderr.write("لنگر css در workbench.html نیست\n")
        sys.exit(1)
    html = html.replace(anchor_css, anchor_css + "\n" + css, 1)
if "./copilot-rtl.js" not in html:
    if anchor_js not in html:
        sys.stderr.write("لنگر js در workbench.html نیست\n")
        sys.exit(1)
    html = html.replace(anchor_js, anchor_js + "\n" + js, 1)
if html != orig:
    open(p, "w", encoding="utf-8").write(html)
    sys.exit(10)
sys.exit(0)
HTMLPATCH
rc=$?
if [ "$rc" = 10 ]; then
  changed=1
elif [ "$rc" != 0 ]; then
  echo "وصله html خطا داد" >&2
  exit "$rc"
fi

if [ "$changed" = 0 ]; then
  echo "قبلاً زده شده بود: $WB"
  exit 0
fi

if [ "$REAL" = 1 ]; then
  if ! sign_app; then
    echo "امضا خطا داد — فایل html را برمی‌گردانم تا برنامه باز بماند" >&2
    cp "$BACKUP" "$HTML"
    rm -f "$CSS_DST" "$JS_DST"
    exit 1
  fi
fi
echo "زده شد: $WB"
exit 0
