#!/bin/bash
# Build, sign and install ClaudeUsage.app — one command, end to end.
set -euo pipefail
cd "$(dirname "$0")"
APP="${1:-/Applications/ClaudeUsage.app}"
BUILD="$(mktemp -d)/ClaudeUsage.app"

mkdir -p "$BUILD/Contents/MacOS" "$BUILD/Contents/Resources"

swiftc -O -parse-as-library -o "$BUILD/Contents/MacOS/ClaudeUsage" \
  Sources/Usage.swift Sources/Transcript.swift Sources/Rules.swift Sources/Alarms.swift \
  Sources/OpenCode.swift Sources/OpenRouter.swift Sources/Calls.swift Sources/Asari.swift Sources/PanelView.swift Sources/Panel.swift Sources/App.swift \
  -framework AppKit -framework SwiftUI -framework UserNotifications \
  -target arm64-apple-macos14.0

cat > "$BUILD/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleExecutable</key><string>ClaudeUsage</string>
  <key>CFBundleIdentifier</key><string>com.habib.ClaudeUsage.v5</string>
  <key>CFBundleName</key><string>ClaudeUsage</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>2.0.0</string>
  <key>CFBundleVersion</key><string>2.0.0</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>LSUIElement</key><true/>
  <key>LSMinimumSystemVersion</key><string>14.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST

[ -f ../menubar/AppIcon.icns ] && cp ../menubar/AppIcon.icns "$BUILD/Contents/Resources/AppIcon.icns"
# The two alarms' own sounds (tools/notify/), never the system ones.
[ -f ~/Library/Sounds/ClaudeReply.aiff ] || python3 ../tools/notify/make-sound.py
[ -f ~/Library/Sounds/ClaudeCache.aiff ] || python3 ../tools/notify/make-sounds-app.py
mkdir -p "$BUILD/Contents/Library/Sounds"
for s in ClaudeReply ClaudeCache; do
  cp ~/Library/Sounds/$s.aiff "$BUILD/Contents/Resources/"
  cp ~/Library/Sounds/$s.aiff "$BUILD/Contents/Library/Sounds/"
done

# امضا: با گواهیِ self-signedِ موردِ اعتماد، نه ad-hoc.
# سنجیدهٔ ۱۰ دسامبر ۲۰۲۶ روی macOS 27.2.1:
#   • ad-hoc + refreshِ lsregister ⇒ اولین اجرا با «SIGKILL (Code Signature
#     Invalid) / Launch Constraint Violation» کشته شد.
#   • گواهیِ ثابت (Local Signing) ⇒ دو بیلدِ پشتِ‌سرهم، صفر کرش.
#   • تغییرِ هویت (ad-hoc ⟷ گواهی) یک‌بار کرش می‌دهد و بعد ثابت است.
# دلیل: cdhash هر بیلد عوض می‌شود و ad-hoc شرطِ اجرای ثابتی ندارد؛ با گواهی،
# designated requirement ثابت می‌ماند. همان الگوی `abzar/dsh-fork.sh`.
# با `SIGN_ID=` (تهی) می‌توان عمداً ad-hoc ساخت تا همین نگهبان آزموده شود.
SIGN_ID="${SIGN_ID-$(security find-identity -v -p codesigning 2>/dev/null \
  | awk '/Local Signing/ && !/REVOKED/ {print $2; exit}' || true)}"
if [ -n "$SIGN_ID" ]; then
  codesign --force --sign "$SIGN_ID" --identifier com.habib.ClaudeUsage.v5 "$BUILD"
  echo "signed with local identity $SIGN_ID"
else
  echo "⚠️ گواهیِ Local Signing پیدا نشد؛ ad-hoc می‌ماند و ممکن است اولین اجرا کشته شود." >&2
  codesign --force --sign - --identifier com.habib.ClaudeUsage.v5 "$BUILD"
fi

pkill -x ClaudeUsage 2>/dev/null || true
rm -rf "$APP"
cp -R "$BUILD" "$APP"
xattr -cr "$APP" 2>/dev/null || true
# refreshِ رجیستریِ LaunchServices: بهداشتِ اضافی، نه علتِ اصلی.
# آزموده شد که ad-hoc + همین refresh باز هم کشته می‌شود (پس refreshِ تنها کافی نیست)؛
# با گواهیِ ثابت + همین refresh صفر کرش بود. ضرری هم ندارد.
LSR=/System/Library/Frameworks/CoreServices.framework/Versions/A/Frameworks/LaunchServices.framework/Versions/A/Support/lsregister
[ -x "$LSR" ] && "$LSR" -u "$APP" >/dev/null 2>&1 || true
[ -x "$LSR" ] && "$LSR" -f "$APP" >/dev/null 2>&1 || true
echo "installed → $APP"
# بالا آوردن: اگر LaunchAgent هست، با kickstart (بی‌واسطهٔ `open`)؛ وگرنه open.
# با `open` گاهی LaunchServices وسطِ جای‌گزینی گله می‌کند و `-600` می‌دهد.
JOB=com.habib.ClaudeUsage
if launchctl print "gui/$(id -u)/$JOB" >/dev/null 2>&1; then
  launchctl kickstart -k "gui/$(id -u)/$JOB" || open "$APP" || true
else
  open "$APP" 2>/dev/null || { sleep 2; open "$APP" 2>/dev/null || true; }
fi
