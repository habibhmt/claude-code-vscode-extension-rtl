#!/bin/bash
# RTL Fix for Claude Code Extension
# Supports: VSCode, VSCode Insiders, Cursor, Windsurf, Windsurf Next, Devin
# Works on: macOS and Linux

set -e

# launchd runs with a minimal PATH; the Homebrew node is what the model-list patches need.
if [ -x /opt/homebrew/bin/node ]; then export PATH="/opt/homebrew/bin:$PATH"; fi

# Log rotation: keep autofix.log under 1MB, keep one previous copy
LOG_FILE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/autofix.log"
LOG_MAX_BYTES=1048576
if [ -f "$LOG_FILE" ]; then
    log_size=$(wc -c < "$LOG_FILE" | tr -d ' ')
    if [ "$log_size" -gt "$LOG_MAX_BYTES" ]; then
        cp "$LOG_FILE" "$LOG_FILE.1"
        : > "$LOG_FILE"   # truncate in place so launchd's open handle keeps working
    fi
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUTTONS_JS="$REPO_DIR/claude-ui-buttons.js"
# the top-row buttons, taken from the iMac (Habib 30 Oct: «رفرنس ایمک باشه چون به روزه»)
DOKME_FILE="$REPO_DIR/dokme_ha.json"
TANZIMAT_FA_FILE="$REPO_DIR/claude-tanzimat-fa.json"
TANZIMAT_TOZIH_FILE="$REPO_DIR/claude-tanzimat-tozih.json"
HOST_HOOK_JS="$REPO_DIR/claude-host-hook.js"

# Scratch space for the CSS handed to python. A private directory keeps the
# predictable /tmp path out of everyone else's reach.
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/crtl.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT

# Only one run at a time. The launchd agent watches the extensions folder, so
# this script's own writes wake it up and a second copy starts patching the
# same files mid-write — which showed up as random self-test failures and
# rolled-back IDEs. mkdir is atomic, so it makes a usable lock.
LOCK_DIR="${TMPDIR:-/tmp}/crtl-patch.lock"
# A busy lock used to mean a silent exit 0 — a run that looked done but had
# patched nothing. Now it waits for the other run, then does its own work, and
# if the lock is still held after CRTL_LOCK_WAIT seconds it says so and exits
# 75 ("try again"). Safe for launchd: a run with nothing to change writes no
# file under extensions (checked), so the waiting run never re-wakes it.
LOCK_WAIT="${CRTL_LOCK_WAIT:-60}"
lock_owner() { cat "$LOCK_DIR/pid" 2>/dev/null || true; }
lock_stale() {
    local owner; owner="$(lock_owner)"
    if [ -n "$owner" ]; then
        ! kill -0 "$owner" 2>/dev/null           # its process is gone
    else
        # no pid file: left by an older version of this script
        [ -n "$(find "$LOCK_DIR" -maxdepth 0 -mmin +5 2>/dev/null)" ]
    fi
}
waited=0
until mkdir "$LOCK_DIR" 2>/dev/null; do
    if lock_stale; then rm -rf "$LOCK_DIR"; continue; fi
    if [ "$waited" -eq 0 ]; then
        echo "[WAIT] اجرای دیگری (pid $(lock_owner)) در حال پچ است — تا ${LOCK_WAIT} ثانیه صبر می‌کنم…" >&2
    fi
    if [ "$waited" -ge "$LOCK_WAIT" ]; then
        echo "[WAIT] بعد از ${LOCK_WAIT} ثانیه هنوز اجرای دیگری (pid $(lock_owner)) در کار است — هیچ پچی نزدم؛ دوباره اجرا کن" >&2
        rm -rf "$TMP_DIR"
        exit 75
    fi
    sleep 1
    waited=$((waited + 1))
done
echo $$ > "$LOCK_DIR/pid"
trap 'rm -rf "$LOCK_DIR" "$TMP_DIR"' EXIT

# python3 does the extension.js rewrite. Without it the patch still applies —
# index.css plus the buttons appended to index.js — so warn instead of dying.
if command -v python3 >/dev/null 2>&1; then HAVE_PYTHON=true; else HAVE_PYTHON=false; fi

# ============================================================
#  تنظیمات اندازه — این عددها را خودت عوض کن و اسکریپت را دوباره اجرا کن
# ============================================================
# Settings written by the panel's "sav" button override the defaults below.
SIZES_FILE="${SIZES_FILE:-$HOME/.claude-rtl-sizes.json}"

CHAT_FONT_SIZE="${CHAT_FONT_SIZE:-15px}"     # اندازه متن اصلی گفتگو
CHAT_LINE_HEIGHT="${CHAT_LINE_HEIGHT:-1.6}"  # فاصله خطوط متن گفتگو
CODE_FONT_SIZE="${CODE_FONT_SIZE:-12px}"     # اندازه متن کد و جدول
USER_MSG_LINES="${USER_MSG_LINES:-1}"        # پیام خودت چند خط دیده شود (0 = بدون محدودیت)
SIDE_BTN_FONT="${SIDE_BTN_FONT:-9px}"        # اندازه دکمه‌های کناری
CHROME_FONT_SIZE="${CHROME_FONT_SIZE:-10px}" # اندازه حواشی: هدر، نوار پایین، برچسب‌ها

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Parse arguments
WITH_FONT=false
REVERT=false
KILL_ZOMBIES=false
FORCE=false
IMPORT_SETTINGS=false
# Reload the IDE window only on an interactive run; the launchd agent must not
# yank the window out from under whatever is running.
if [ -t 1 ]; then RELOAD=true; else RELOAD=false; fi
for arg in "$@"; do
    case $arg in
        --with-font)
            WITH_FONT=true
            shift
            ;;
        --revert)
            REVERT=true
            shift
            ;;
        --kill-zombies)
            KILL_ZOMBIES=true
            shift
            ;;
        --force)
            FORCE=true
            shift
            ;;
        --import-clipboard|--import-settings)
            IMPORT_SETTINGS=true
            shift
            ;;
        --reload)
            RELOAD=true
            shift
            ;;
        --no-reload)
            RELOAD=false
            shift
            ;;
        --help|-h)
            echo "Usage: ./fix-rtl-claude.sh [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --with-font    Include Vazirmatn font (for Persian/Arabic)"
            echo "  --revert       Restore every patched file from its .backup and exit"
            echo "  --force        Re-patch even when the stamp says nothing changed"
            echo "  --import-clipboard  Take the JSON on the clipboard (the panel's 'sav' button"
            echo "                 puts it there), store it as the shared settings file and"
            echo "                 re-patch every IDE, so profiles travel between them"
            echo "  --kill-zombies Also reap runaway claude native-binary processes"
            echo "  --reload       Reload the frontmost IDE window when done (default on a terminal run)"
            echo "  --no-reload    Never reload the IDE window"
            echo "  --help, -h     Show this help message"
            echo ""
            echo "Panel defaults are read from \$SIZES_FILE (default ~/.claude-rtl-sizes.json)."
            echo "Press 'sav' in the panel to copy the current settings in that shape;"
            echo "keep the file in your dotfiles and symlink it to share it across machines."
            echo "Editing that file is enough to trigger a re-patch on the next run."
            exit 0
            ;;
    esac
done

# Bring the clipboard JSON in as the shared settings file. The panel runs in a
# sandboxed webview and cannot write to disk, so this is the hand-off: press
# 'sav' there, run this here, and every IDE picks the profiles up on its next
# patch — which the launchd agent triggers by itself.
if [ "$IMPORT_SETTINGS" = true ]; then
    if command -v pbpaste >/dev/null 2>&1; then clip="$(pbpaste)"
    elif command -v wl-paste >/dev/null 2>&1; then clip="$(wl-paste)"
    elif command -v xclip >/dev/null 2>&1; then clip="$(xclip -o -selection clipboard)"
    else
        echo -e "${RED}No clipboard tool found (pbpaste / wl-paste / xclip).${NC}" >&2
        exit 1
    fi
    if ! printf '%s' "$clip" | python3 -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null; then
        echo -e "${RED}The clipboard does not hold valid JSON.${NC}" >&2
        echo "Press 'sav' in the panel first, then run this again." >&2
        exit 1
    fi
    printf '%s' "$clip" > "$SIZES_FILE"
    echo -e "${GREEN}Saved the clipboard settings to $SIZES_FILE${NC}"
    FORCE=true
fi

# INVARIANT — the composer is two stacked layers: .messageInput_ holds the real
# text but paints it transparent (color:#0000), and .mentionMirror_ is an
# absolutely positioned overlay that paints what you actually see. Anything set
# on one MUST be set identically on the other — font, size, line-height,
# padding, direction, bidi — or the text you see and the text you select drift
# apart and selections land in the wrong place. Simplest safe rule: do not
# style the composer subtree at all.

# RTL CSS without font
RTL_CSS_BASE='html,body{direction:rtl;text-align:right}
p:not([class*="diff"]):not([class*="Diff"]):not([class*="code"]):not([class*="Code"]),span:not([class*="diff"]):not([class*="Diff"]):not([class*="code"]):not([class*="Code"]):not([class*="messageInputContainer_"] *),div:not([class*="diff"]):not([class*="Diff"]):not([class*="code"]):not([class*="Code"]):not([class*="monaco"]):not([class*="messageInputContainer_"]):not([class*="messageInputContainer_"] *),li,ul,ol,input,textarea{direction:rtl;text-align:right;unicode-bidi:isolate}
table,thead,tbody,tr,td,th{direction:rtl!important;text-align:right!important;unicode-bidi:isolate!important}
td *,th *{unicode-bidi:normal!important}
pre,code,[class*="diff"],[class*="Diff"],[class*="code"],[class*="Code"],[class*="monaco"],[class*="editor"]{direction:ltr!important;text-align:left!important;unicode-bidi:isolate}
pre *,code *{direction:ltr!important;text-align:left!important}
[class*="messageInput_"],[class*="mentionMirror_"]{unicode-bidi:plaintext!important}
[class*="messageInput_"],[class*="mentionMirror_"]{max-height:6em!important}
'

# RTL CSS with Vazirmatn font
RTL_CSS_WITH_FONT='*{font-family:"Vazirmatn","SF Mono",Monaco,"Courier New",monospace!important}
pre,pre *,code,code *{font-family:"Vazir Code Hack","SF Mono",Monaco,"Courier New",monospace!important}
[class*="messageInputContainer_"],[class*="messageInputContainer_"] *{font-family:var(--vscode-chat-font-family)!important}
html,body{direction:rtl;text-align:right}
p:not([class*="diff"]):not([class*="Diff"]):not([class*="code"]):not([class*="Code"]),span:not([class*="diff"]):not([class*="Diff"]):not([class*="code"]):not([class*="Code"]):not([class*="messageInputContainer_"] *),div:not([class*="diff"]):not([class*="Diff"]):not([class*="code"]):not([class*="Code"]):not([class*="monaco"]):not([class*="messageInputContainer_"]):not([class*="messageInputContainer_"] *),li,ul,ol,input,textarea{direction:rtl;text-align:right;unicode-bidi:isolate}
table,thead,tbody,tr,td,th{direction:rtl!important;text-align:right!important;unicode-bidi:isolate!important}
td *,th *{unicode-bidi:normal!important}
pre,code,[class*="diff"],[class*="Diff"],[class*="code"],[class*="Code"],[class*="monaco"],[class*="editor"]{direction:ltr!important;text-align:left!important;unicode-bidi:isolate}
pre *,code *{direction:ltr!important;text-align:left!important}
[class*="messageInput_"],[class*="mentionMirror_"]{unicode-bidi:plaintext!important}
[class*="messageInput_"],[class*="mentionMirror_"]{max-height:6em!important}
'

# Choose CSS based on font flag
if [ "$WITH_FONT" = true ]; then
    RTL_CSS="$RTL_CSS_WITH_FONT"
    echo -e "${YELLOW}Using Vazirmatn font${NC}"
else
    RTL_CSS="$RTL_CSS_BASE"
fi

# UI compaction: thinner top header + thinner composer/attachment row
UI_COMPACT_CSS='[class*="header_"],[class*="titlebar"],[class*="TitleBar"]{min-height:24px!important;height:auto!important;padding-top:0!important;padding-bottom:0!important}
[class*="headerIcon"]{height:20px!important;width:18px!important;margin-left:4px!important}
[class*="headerIcon"] svg,[class*="headerIcon"] img{width:13px!important;height:13px!important}
[class*="headerTitle"]{font-size:11px!important;line-height:1.2!important}
[class*="attachedFilesContainer"] [class*="chip"],[class*="attachedFilesContainer"] [class*="Chip"],[class*="attachedFilesContainer"] [class*="pill"],[class*="attachedFilesContainer"] [class*="Pill"],[class*="header_"] [class*="chip"],[class*="header_"] [class*="Chip"]{font-size:9px!important;padding:0 4px!important;line-height:1.2!important;max-height:16px!important}
[class*="attachedFilesContainer"] img,[class*="attachedFilesContainer"] [class*="thumb"],[class*="attachedFilesContainer"] [class*="preview"] img{max-height:12px!important;max-width:12px!important}
'

# Text sizing: big conversation text, small chrome (all values from the settings block above)
if [ "$USER_MSG_LINES" = "0" ]; then
    USER_MSG_CLAMP=''
else
    # The text lives in .content_* inside .expandableContainer_*, and the app
    # sets that element's max-height inline, so the clamp has to land there and
    # beat the inline value. Clamping the outer .userMessage_ only counts one
    # block child, which is why "1 line" still rendered the app's own 2 lines.
    USER_MSG_CLAMP="[class*=\"userMessage_\"]{overflow:hidden!important}
[class*=\"userMessage_\"] [class*=\"content_\"]{display:-webkit-box!important;-webkit-line-clamp:${USER_MSG_LINES}!important;-webkit-box-orient:vertical!important;overflow:hidden!important;max-height:none!important}
[class*=\"userMessage_\"] [class*=\"truncationGradient\"]{display:none!important}
[class*=\"userMessage_\"].crtl-hovered [class*=\"content_\"]{-webkit-line-clamp:unset!important;display:block!important;max-height:none!important}"
fi

# ستارهٔ سنجاقِ منوی مدل (حبیب ۲۶ نوامبر ۲۰۲۶ ۰۱:۲۹: «ستاره‌ای که توپر بشه بره بالا …
# یه چیزِ قشنگ کدل مک او اس»). ستاره را خودِ patch_model_groups داخلِ ردیف می‌گذارد؛
# این‌جا فقط جا و رنگش است: تُهیِ خاکستری، توپرِ طلاییِ مک (همان زردِ Finder).
# ستارهٔ سنجاق: اول ۱۳px بود، بعد ۳۹px (حبیب ۰۲:۰۵: «۳ برابرش کن»)، و حالا
# حبیب ۰۲:۱۹: «فقط ستاره رو نصف کن اندازه‌اش» ⇒ ۲۰px. ستاره خودش شکلِ توپر/تُهی
# دارد، پس با همان فونت خوانا می‌شود بی‌آنکه آیکونِ جدا لازم باشد.
MODEL_STAR_CSS='[role="option"][id^="model-selector-list-option-"]{position:relative!important;padding-inline-end:48px!important}
.ccg-star{position:absolute;inset-inline-end:16px;top:50%;transform:translateY(-50%);font-size:20px;line-height:1;height:1em;display:flex;align-items:center;justify-content:center;overflow:visible;cursor:pointer;color:rgba(142,142,147,.55);transition:color .15s ease,transform .15s ease;user-select:none;-webkit-user-select:none}
.ccg-star:hover{color:rgba(174,174,178,1);transform:translateY(-50%) scale(1.1)}
.ccg-star.is-pinned{color:#ffcc00;text-shadow:0 0 12px rgba(255,204,0,.55)}'

# The button size is handed over as a CSS variable, not an !important rule:
# the panel's own slider writes that same variable, and an !important
# font-size here silently outranked it, so the slider did nothing.
# Headings and their margins are em-based upstream, so a bigger chat font blew
# the gaps up with it — especially around bold headings. Cap and tighten them.
UI_SIZE_CSS="[class*=\"messagesContainer_\"]{font-size:${CHAT_FONT_SIZE}!important;line-height:${CHAT_LINE_HEIGHT}!important}
[class*=\"messagesContainer_\"] p,[class*=\"messagesContainer_\"] li,[class*=\"messagesContainer_\"] [class*=\"markdown\"]{font-size:${CHAT_FONT_SIZE}!important;line-height:${CHAT_LINE_HEIGHT}!important}
[class*=\"messagesContainer_\"] pre,[class*=\"messagesContainer_\"] code,[class*=\"messagesContainer_\"] table{font-size:${CODE_FONT_SIZE}!important;line-height:1.5!important}
[class*=\"messagesContainer_\"] h1,[class*=\"messagesContainer_\"] h2,[class*=\"messagesContainer_\"] h3,[class*=\"messagesContainer_\"] h4,[class*=\"messagesContainer_\"] h5{font-size:calc(${CHAT_FONT_SIZE} + 2px)!important;line-height:1.35!important;margin:0.55em 0 0.25em!important;padding:0!important}
[class*=\"messagesContainer_\"] p,[class*=\"messagesContainer_\"] ul,[class*=\"messagesContainer_\"] ol{margin:0.3em 0!important}
[class*=\"messagesContainer_\"] li{margin:0.1em 0!important}
[class*=\"messagesContainer_\"] li>p{margin:0!important}
[class*=\"messagesContainer_\"] hr,[class*=\"messagesContainer_\"] blockquote,[class*=\"messagesContainer_\"] pre,[class*=\"messagesContainer_\"] table{margin:0.4em 0!important}
${USER_MSG_CLAMP}
[class*=\"headerTitle\"],[class*=\"header_\"],[class*=\"footer\"],[class*=\"Footer\"],[class*=\"statusBar\"],[class*=\"toolbar\"],[class*=\"Toolbar\"],[class*=\"badge\"],[class*=\"Badge\"],[class*=\"label_\"],[class*=\"meta\"]{font-size:${CHROME_FONT_SIZE}!important}
:root{--crtl-btn-size:${SIDE_BTN_FONT}}
"

# Revert mode: put every backup back and stop.
if [ "$REVERT" = true ]; then
    reverted=0
    for ext_dir in "$HOME"/.vscode/extensions/anthropic.claude-code-*/webview \
                   "$HOME"/.vscode-insiders/extensions/anthropic.claude-code-*/webview \
                   "$HOME"/.cursor/extensions/anthropic.claude-code-*/webview \
                   "$HOME"/.windsurf/extensions/anthropic.claude-code-*/webview \
                   "$HOME"/.windsurf-next/extensions/anthropic.claude-code-*/webview \
                   "$HOME"/.devin/extensions/anthropic.claude-code-*/webview; do
        [ -d "$ext_dir" ] || continue
        for f in "$ext_dir/index.css" "$ext_dir/index.js" "$(dirname "$ext_dir")/extension.js"; do
            if [ -f "$f.backup" ]; then
                cp "$f.backup" "$f"
                reverted=$((reverted + 1))
            fi
        done
        echo -e "${GREEN}[REVERT]${NC} $ext_dir"
    done
    echo -e "${GREEN}Restored $reverted file(s) from backup.${NC}"
    exit 0
fi

# Side effects run only after --help/--revert have had their say: a revert used
# to run the Markdown-preview and scroll patches first and then leave them behind.
# Built-in Markdown preview: RTL style + open .md as preview. Its own script so
# a failure there never blocks the Claude Code patch.
"$REPO_DIR/fix-rtl-md-preview.sh" || echo "[WARN] fix-rtl-md-preview.sh failed"

# Stop the chat from jumping to the bottom when a message is sent. Lives in
# each IDE's settings.json, so it is written here to reach every machine.
if [ "$HAVE_PYTHON" = true ]; then
    python3 "$REPO_DIR/ensure-scroll-setting.py" || echo "[WARN] ensure-scroll-setting.py failed"
fi

# Counter for patched IDEs
patched=0
MODEL_GROUPS_FAILED=0
skipped=0
# Buffered so a run that changed nothing stays out of the log.
OUT=""

# sha1 of stdin, whichever tool this machine happens to ship.
hash_stdin() {
    if command -v shasum >/dev/null 2>&1; then shasum
    elif command -v sha1sum >/dev/null 2>&1; then sha1sum
    elif command -v openssl >/dev/null 2>&1; then openssl dgst -sha1 | sed 's/^.*= //'
    else cksum
    fi | cut -d" " -f1
}

# One value that changes whenever the produced output would change. The seed
# file is part of it: editing ~/.claude-rtl-sizes.json must not be skipped as
# "nothing changed" the way it was before.
# کارت‌های شناسنامه دیگر این‌جا ساخته نمی‌شوند و در باندل پخته نمی‌شوند: هوکِ میزبان
# (`claude-host-hook.js` → `crtl-glossary`) موقعِ باز شدنِ هر چت، شناسنامهٔ همان پوشه
# (`doc/shenasname_motaghayerha.toml`) را با `build-glossary.py --cwd` می‌سازد، در حافظهٔ
# همان پنجره کش می‌کند و هر ساخت را در `~/.claude/crtl_gloss.log` می‌نویسد.
# این بلوک قبلاً ساختِ سراسری + `exit 1` داشت: بی پایتونِ tomllibدار کلِ پچ می‌خوابید،
# برای فایلی که هیچ‌کس نمی‌خواند (ناظر ۲۳ نوامبر).

# واژه‌نامه دیگر بخشی از stamp نیست: در باندل پخته نمی‌شود، پس تغییرش پچِ دوباره لازم
# ندارد (هوک هر بار از دیسکِ همان پوشه می‌خواند).
# خودِ پچِ سرتیترِ مدل‌پیکر هم بخشی از stamp است: ۲۶ نوامبر ۲۰۲۶ قاعدهٔ زیرسرتیتر
# عوض شد اما stamp عیناً همان ماند و بدونِ --force نسخهٔ کهنه سرِ جایش نشست.
stamp="$(printf '%s%s%s%s%s%s%s' "$RTL_CSS" "$UI_COMPACT_CSS" "$MODEL_STAR_CSS" "$UI_SIZE_CSS" \
    "$(cat "$BUTTONS_JS" 2>/dev/null)$(cat "$HOST_HOOK_JS" 2>/dev/null)" "$(cat "$SIZES_FILE" 2>/dev/null)$(cat "$DOKME_FILE" 2>/dev/null)$(cat "$TANZIMAT_FA_FILE" 2>/dev/null)$(cat "$TANZIMAT_TOZIH_FILE" 2>/dev/null)" \
    "$(cat "$REPO_DIR/abzar/darvaze/scripts/patch_model_groups.py" 2>/dev/null)$(cat "$REPO_DIR/abzar/darvaze/scripts/patch_model_pins.py" 2>/dev/null)" | hash_stdin)"

# The buttons live inline in extension.js; older runs also appended them to
# index.js, so accept either as proof that a webview folder is patched.
is_patched() {
    grep -q 'crtl-panel' "$(dirname "$1")/extension.js" 2>/dev/null && return 0
    grep -q 'CLAUDE-RTL-UI-BUTTONS' "$1/index.js" 2>/dev/null && return 0
    return 1
}

# آیا همین فایلِ index.js همان چیزی است که آخرین پچ ساخت؟
# `extension.js` و `index.js` جدا به‌روز می‌شوند: آپدیتِ افزونه `index.js` را با نسخهٔ
# دست‌نخورده عوض می‌کند و `extension.js` پچ‌شده می‌ماند؛ آن‌وقت `is_patched` درست بود و
# stamp هم عیناً همان، پس پچِ وب‌ویو هیچ‌وقت دوباره زده نمی‌شد (۲۸ نوامبر ۲۰۲۶: باندلِ
# ۲٫۱٫۳۳۲ بی `__ccg1` و بی ستارهٔ سنجاق ماند و سه آزمون قرمز شد).
# پس از هر پچِ موفق، هشِ همان فایلِ خروجی نوشته می‌شود و اسکیپ فقط وقتی است که
# فایلِ روی دیسک همان هش را داشته باشد.
js_patched() {
    [ -f "$1/.crtl-js-stamp" ] || return 1
    [ -f "$1/index.js" ] || return 1
    [ "$(cat "$1/.crtl-js-stamp" 2>/dev/null)" = "$(hash_stdin < "$1/index.js")" ]
}

# Function to patch an IDE
patch_ide() {
    local ide_name=$1
    local ext_pattern=$2

    for ext_dir in $ext_pattern; do
        # پوشهٔ افزونهٔ IDEی که اپش نصب نیست: پچ نکن و در چکِ مدل‌پیکر هم نشمار
        # (پوشهٔ ~/.cursor/extensions بعد از پاک‌شدنِ Cursor می‌ماند و FAIL می‌داد).
        ide_data=$(bash "$REPO_DIR/abzar/ide_data_name.sh" "$ext_dir")
        nasb_rc=0
        bash "$REPO_DIR/abzar/ide_nasb.sh" "$ide_data" || nasb_rc=$?
        if [ "$nasb_rc" -eq 1 ]; then
            echo "[SKIP] $ide_name: اپِ $ide_data نصب نیست — پوشهٔ تنهاماندهٔ افزونه پچ نشد" >&2
            skipped=$((skipped + 1))
            continue
        fi
        if [ -f "$ext_dir/index.css" ]; then
            # Skip work that would produce byte-identical output. The launchd
            # agent fires on every extensions-folder touch, and re-patching each
            # time only grew autofix.log.
            if [ "$FORCE" != true ] && [ -f "$ext_dir/.crtl-stamp" ] && \
               [ "$(cat "$ext_dir/.crtl-stamp" 2>/dev/null)" = "$stamp" ] && \
               is_patched "$ext_dir" && js_patched "$ext_dir"; then
                skipped=$((skipped + 1))
                continue
            fi
            # Create backup if not exists
            if [ ! -f "$ext_dir/index.css.backup" ]; then
                cp "$ext_dir/index.css" "$ext_dir/index.css.backup"
            fi
            # Apply RTL CSS + UI compaction
            { echo "$RTL_CSS"; echo "$UI_COMPACT_CSS"; echo "$MODEL_STAR_CSS"; echo "$UI_SIZE_CSS"; cat "$ext_dir/index.css.backup"; } > "$ext_dir/index.css"

            # Inject the same CSS into extension.js's inline <style> as well.
            # The webview's index.css URL has no cache-buster, so VSCode serves a
            # stale copy after a plain window reload; the inline <style> is built
            # fresh on every webview creation and is therefore never cached.
            ext_js="$(dirname "$ext_dir")/extension.js"
            inlined=false
            if [ -f "$ext_js" ] && [ "$HAVE_PYTHON" = true ]; then
                if [ ! -f "$ext_js.backup" ]; then
                    cp "$ext_js" "$ext_js.backup"
                fi
                css_tmp="$TMP_DIR/crtl-css.$$"
                printf '%s\n%s\n%s\n' "$RTL_CSS" "$UI_COMPACT_CSS" "$MODEL_STAR_CSS" > "$css_tmp"
                echo "$UI_SIZE_CSS" >> "$css_tmp"
                # `|| py_ok=false` keeps `set -e` from killing the run mid-patch:
                # a python failure must fall through to the rollback below.
                py_ok=true
                CRTL_CSS_FILE="$css_tmp" CRTL_EXT_JS="$ext_js" CRTL_BUTTONS_JS="$BUTTONS_JS" CRTL_HOST_HOOK_JS="$HOST_HOOK_JS" CRTL_SIZES_FILE="$SIZES_FILE" CRTL_DOKME_FILE="$DOKME_FILE" CRTL_TANZIMAT_FA_FILE="$TANZIMAT_FA_FILE" CRTL_TANZIMAT_TOZIH_FILE="$TANZIMAT_TOZIH_FILE" python3 - <<'PYEOF' || py_ok=false
import os, re
css = open(os.environ['CRTL_CSS_FILE'], encoding='utf-8').read()
path = os.environ['CRTL_EXT_JS']
src = open(path + '.backup', encoding='utf-8').read()

def esc(t):
    # the HTML lives in a JS template literal, so backslashes, backticks and ${ must be escaped
    return t.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')

def esc_js(t):
    # inside <script>…</script> the browser's HTML parser looks for "</script"
    # before the JS parser sees anything, so that sequence must never appear
    return esc(t).replace('</', '<\\/')

m = re.search(r'<link href="\$\{\w+\}" rel="stylesheet">', src)
if m:
    anchor = m.group(0)
    block = anchor + '<style>' + esc(css) + '</style>'
    # the buttons script must be inline too: index.js is cached by the webview,
    # while this HTML is rebuilt on every panel creation. CSP needs the nonce.
    js_path = os.environ.get('CRTL_BUTTONS_JS')
    seed = ''
    sizes_file = os.environ.get('CRTL_SIZES_FILE', '')
    if sizes_file and os.path.exists(sizes_file):
        try:
            import json
            seed = 'window.__CRTL_DEFAULTS=' + json.dumps(json.load(open(sizes_file, encoding='utf-8'))) + ';'
        except Exception:
            seed = ''
    dokme_file = os.environ.get('CRTL_DOKME_FILE', '')
    if dokme_file and os.path.exists(dokme_file):
        try:
            import json
            seed += 'window.__CRTL_DOKME=' + json.dumps(json.load(open(dokme_file, encoding='utf-8'))) + ';'
        except Exception:
            pass
    # the IDE's own URL scheme (windsurf://, cursor://…): the glossary card opens
    # a definition rendered through md-rtl-ext's handler at <scheme>://habib.markdown-rtl
    import glob, json as _j
    data_dir = path.split('/extensions/')[0].rsplit('/', 1)[-1]
    scheme = ''
    for prod in glob.glob('/Applications/*/Contents/Resources/app/product.json'):
        try:
            d = _j.load(open(prod, encoding='utf-8'))
        except Exception:
            continue
        if d.get('dataFolderName') == data_dir and d.get('urlProtocol'):
            scheme = d['urlProtocol']
            break
    seed += 'window.__CRTL_URL_SCHEME=' + _j.dumps(scheme) + ';'
    fa_file = os.environ.get('CRTL_TANZIMAT_FA_FILE', '')
    if fa_file and os.path.exists(fa_file):
        try:
            import json
            seed += 'window.__CRTL_TANZIMAT_FA=' + json.dumps(json.load(open(fa_file, encoding='utf-8')), ensure_ascii=False) + ';'
        except Exception:
            pass
    tozih_file = os.environ.get('CRTL_TANZIMAT_TOZIH_FILE', '')
    if tozih_file and os.path.exists(tozih_file):
        try:
            import json
            seed += 'window.__CRTL_TANZIMAT_TOZIH=' + json.dumps(json.load(open(tozih_file, encoding='utf-8')), ensure_ascii=False) + ';'
        except Exception:
            pass
    # کارت‌های شناسنامه دیگر در باندل پخته نمی‌شوند: هوک آن‌ها را به تفکیکِ پوشهٔ
    # همان چت می‌سازد (`crtl-glossary`). پختنشان یعنی ۷۰۰ کیلوبایت دادهٔ ۹۱ در
    # پنجرهٔ هر پروژه — همان چیزی که حبیب دید و گفت «هر پنجره مالِ فولدرِ خودش».
    n = re.search(r"script-src 'nonce-\$\{(\w+)\}'", src)
    if js_path and os.path.exists(js_path) and n:
        js = open(js_path, encoding='utf-8').read()
        # only the seed is escaped that hard — it is the one part that comes
        # from a file the script does not control, and "</" outside a string
        # would be legal JS in the bundle itself
        block += '<script nonce="${' + n.group(1) + '}">' + esc_js(seed) + esc(js) + '</script>'
    out = src.replace(anchor, block, 1)
    # the host hook answers the aA panel's "which session am I" — it has to run
    # before the bundle registers its webviews, so it goes at the very top
    hook_path = os.environ.get('CRTL_HOST_HOOK_JS', '')
    if hook_path and os.path.exists(hook_path):
        out = open(hook_path, encoding='utf-8').read() + '\n' + out
        # hooks in the chat: ask the CLI for hook events (the panel never does), and pass
        # each forwarded message through the host hook's __crtl_khat_hook, which turns a
        # hook's output into a line the page already draws. Either anchor missing (a new
        # bundle) leaves that part alone; the rest of the patch still applies.
        # identifiers: [\w$]+ — a minifier often names them with $ (channelId already is $)
        out = re.sub(r'if\(this\.options\.includeHookEvents\)([\w$]+)\.push\("--include-hook-events"\)',
                     r'\1.push("--include-hook-events")', out, count=1)
        out = re.sub(r'this\.send\(\{type:"io_message",channelId:([\w$]+),message:([\w$]+),done:!1,hostForwardedAt:Date\.now\(\)\}\)',
                     r'this.send({type:"io_message",channelId:\1,message:(globalThis.__crtl_khat_hook?globalThis.__crtl_khat_hook(\2):\2),done:!1,hostForwardedAt:Date.now()})',
                     out, count=1)
        # after a reload the page rebuilds the chat from the transcript and never the hook lines
        # (Habib, 25 Oct: «من چند بار چند بار ریلود میکنم … بعد اینو بکشه»): the reopened chat's
        # messages pass through __crtl_hook_tarikhche, which puts back each hook's line at its time
        out = re.sub(r'(readTrailingHookNotices\(([\w$]+),[\w$]+\)[\s\S]{0,600}?return\{type:"get_session_response",messages:this\.stampReplayedFrames\()\[\.\.\.([\w$]+),\.\.\.([\w$]+)\]\)',
                     r'\1(globalThis.__crtl_hook_tarikhche?globalThis.__crtl_hook_tarikhche([...\3,...\4],\2):[...\3,...\4]))',
                     out, count=1)
        # 2.1.347 merges trailing hook notices with Q3e(messages, notices, uuid) before lD()
        # maps them. Keep that merge and wrap its result; the old spread-array shape no
        # longer exists in this build.
        def _new_reload(m):
            pre, sid, merge, a, b, c, mapper = m.groups()
            merged = merge + '(' + a + ',' + b + ',' + c + ')'
            return (pre + '(globalThis.__crtl_hook_tarikhche?globalThis.__crtl_hook_tarikhche('
                    + merged + ',' + sid + '):' + merged + ').map(' + mapper + '())')
        out = re.sub(r'(readTrailingHookNotices\(([\w$]+),[\w$]+\)[\s\S]{0,1600}?return\{type:"get_session_response",messages:this\.stampReplayedFrames\()([\w$]+)\(([\w$]+),([\w$]+),([\w$]+)\)\.map\(([\w$]+)\(\)\)(?=\))',
                     _new_reload, out, count=1)
    # Remote Control at startup: the extension skips it for a chat that once came over from the
    # web (its file holds "teleported-from"), and no setting opens this; the manual click works on
    # such a chat. Habib, 4 Nov: «تو تنظیمات محکمش کن که ریموت کنترلش همیشه روشن باشه».
    out = re.sub(r'!\([\w$]+&&await\(await [\w$]+\.load\(this\.cwd,this\.logger\)\)\.isTeleportedSession\([\w$]+\)\)',
                 '!0', out, count=1)
    # The «تنظیمات کلود» tab (Habib, 5 Nov 02:34). Three places in the bundle, each one left alone when a new build moves it:
    #  · the launch takes the winning values: effort as --effort, model as --model, the rest as --settings
    #  · a new channel is announced, so the host can follow it when a save changes something
    #  · Claude's own effort and model menu changes this chat only, and never writes ~/.claude/settings.json
    # A scoped tool server may join only a trusted native workspace.
    trust = re.search(r'settingSources:\[\.\.\.([\w$]+)\.kind==="trusted"\?[^\]]+\],\.\.\.\1\.kind==="trusted"', out)
    trusted_tools = (trust.group(1) + '.kind==="trusted"') if trust else 'false'
    out = re.sub(r'(let [\w$]+="[\d.]+";if\(this\.output\.info\(`Spawning Claude with SDK query function - cwd: \$\{([\w$]+)\.cwd\}[^`]*?resume: \$\{([\w$]+)\}`\))',
                 lambda m: '{let crtlC=globalThis.__crtl_baz_shodan&&globalThis.__crtl_baz_shodan(' + m.group(3) + ',' + m.group(2) + '.cwd);if(crtlC){if(crtlC.effort)' + m.group(2) + '.effort=crtlC.effort;if(crtlC.model)' + m.group(2) + '.model=crtlC.model;if(crtlC.settings)' + m.group(2) + '.extraArgs={...' + m.group(2) + '.extraArgs,settings:JSON.stringify(crtlC.settings)}}}globalThis.__crtlHistoryLaunch?.(' + m.group(3) + ',' + m.group(2) + ',undefined,' + trusted_tools + ');' + m.group(1), out, count=1)
    out = re.sub(r'this\.channels\.set\(([\w$]+),([\w$]+)\),this\.pendingChannels\.delete\(\1\)',
                 lambda m: 'this.channels.set(' + m.group(1) + ',' + m.group(2) + '),globalThis.__crtl_kanal_taze&&globalThis.__crtl_kanal_taze(this,' + m.group(1) + ',' + m.group(2) + '),this.pendingChannels.delete(' + m.group(1) + ')', out, count=1)
    # ۲٫۱٫۳۳۲ یک پارامترِ پنجم به همین تابع داد؛ امضای چهارپارامتریِ سفت یعنی
    # لنگر بخورد و تبِ «تنظیمات کلود» بی‌صدا از کار بیفتد (۲۵ نوامبر ۲۰۲۶).
    # 2.1.347 added a sixth parameter (o,s); accept any number of extra parameters.
    out = re.sub(r'(?:async )?writeUserSettingsAndPush\(([\w$]+),([\w$]+),([\w$]+),([\w$]+)(?:,[\w$]+)*\)\{',
                 lambda m: m.group(0) + 'if(!' + m.group(3) + '&&' + m.group(4) + '!=="localSettings"&&globalThis.__crtl_menu_chat&&globalThis.__crtl_menu_chat(this,' + m.group(1) + ',' + m.group(2) + '))' + m.group(3) + '=!0;', out, count=1)
    open(path, 'w', encoding='utf-8').write(out)
PYEOF
                rm -f "$css_tmp"
                if [ "$py_ok" = true ] && grep -q 'CLAUDE-RTL-UI-BUTTONS' "$ext_js" 2>/dev/null; then
                    inlined=true
                else
                    # A failed rewrite leaves the previous run's copy in place;
                    # combined with the index.js fallback that would load the
                    # buttons twice, so put the pristine file back first.
                    cp "$ext_js.backup" "$ext_js"
                fi
            fi

            # The buttons only need to load once. When extension.js carries them
            # inline, index.js stays clean — appending them there too made the
            # whole script run twice in the same webview.
            if [ -f "$ext_dir/index.js" ] && [ -f "$BUTTONS_JS" ]; then
                if [ ! -f "$ext_dir/index.js.backup" ]; then
                    cp "$ext_dir/index.js" "$ext_dir/index.js.backup"
                fi
                if [ "$inlined" = true ]; then
                    cp "$ext_dir/index.js.backup" "$ext_dir/index.js"
                else
                    { cat "$ext_dir/index.js.backup"; echo ""; echo ";"; cat "$BUTTONS_JS"; } > "$ext_dir/index.js"
                fi
                # An AskUserQuestion (the question window) and its answer are never folded into
                # the focus view's «N tool calls» row: they stay in the chat whatever the focus
                # button says (Habib, 26 Oct 19:27: «یه کاری بکن که همیشه دیده بشه کاری به اون
                # دکمه فوکوس نداشته باش»). No match in a new build: the file is left as it is.
                python3 - "$ext_dir/index.js" <<'PYEOF' || true
import re, sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
_ask_add = r'\1\2.type==="assistant"&&\2.content.some(function(c){return c.content.type==="tool_use"&&c.content.name==="AskUserQuestion"})||\3'
# 2.1.332: the user branch is two calls; 2.1.347 (verified): three calls/checks.
s = re.sub(r'([\w$]+=([\w$]+)\.type==="user"\?[\w$]+\(\2\):[\w$]+\(\2\)\|\|)(\2\.type==="assistant"&&\(\2\.isSynthetic\?)',
           _ask_add, s, count=1)
s = re.sub(r'([\w$]+=([\w$]+)\.type==="user"\?[\w$]+\(\2\)\|\|[\w$]+\(\2\)\|\|[\w$]+\(\2,t\)!==void 0:[\w$]+\(\2\)\|\|)(\2\.type==="assistant"&&\(\2\.isSynthetic\?)',
           _ask_add, s, count=1)
# The question window's preview: the build draws it as markdown only when it holds a ``` line, so a
# table came out as raw text with | marks (Habib's picture, 4 Nov 22:40). Always markdown now.
s = re.sub(r'if\([\w$]+\.test\(([\w$]+)\)\)return \1;(let [\w$]+=Math\.max\(2,\.\.\.\(\1\.match\(/`\+/g\))',
           r'return \1;\2', s, count=1)
# A save in the «تنظیمات کلود» tab changes the running engine from the host: the page re-reads its own effort, model and
# ultracode labels through this list of its session objects. A new build without this anchor: labels catch up at the next change.
# 2.1.332 calls the callback directly; 2.1.347 (verified) calls it as this.follow(...).
s = re.sub(r'(\}\),)([\w$.]+\(\(\)=>\{let [\w$]+=this\.connection\.value\?\.config\.value,[\w$]+=[\w$]+\?\.claudeSettings\?\.applied)',
           r'\1(globalThis.__crtl_sessions||(globalThis.__crtl_sessions=new Set)).add(this),\2', s, count=1)
# After an answer, every option of the question window keeps its preview table, folded; the picked one open
# (Habib, 7 Nov 03:12 «اون جدول هم کنارشون بمونه بعد از سوال» ⇒ «جدولِ همهٔ گزینه‌ها»). All three anchors or none.
# نامِ تابعِ ساختِ عنصر (`m` تا ۲٫۱٫۳۲۸، `u` از ۲٫۱٫۳۳۲، `d` از ۲٫۱٫۳۴۷) دیگر ثابت نیست:
# مینیفایِر هر بیلد عوضش می‌کند و لنگرِ `m`ِ سفت روی ۲٫۱٫۳۳۲ نخورد (۲۵ نوامبر ۲۰۲۶). از همین‌جا هر
# لنگر نامِ تابع/متغیر را برمی‌دارد و همان را در کدِ تزریقی می‌نویسد. ۲۱٫۳۴۷ توضیحِ گزینه را با
# typeof سالمه می‌کند و نام‌ها عوض شده‌اند؛ الگو هر دو نسل را می‌گیرد.
_t = s
_mm = re.search(r'([\w$]+)\(([\w$]+),\{content:([\w$]+)\(([\w$]+)\),context:e,links:"text"\}\)', _t)
_n0 = re.search(r'([\w$]+)\(([\w$]+),\{multiSelect:[\w$.]+,label:([\w$]+)\.label,description:(.+?),\.\.\.([\w$]+)\(t,\3\.label\)\},([\w$]+)\)', _t)
_n1 = re.search(r'([\w$]+)=([\w$]+)\.length===0\?null:([\w$]+)\(([\w$]+),\{answered:', _t)
_n2 = re.search(r'function ([\w$]+)\(\{answered:e\}\)\{return ([\w$]+)\("div",\{className:([\w$]+)\.reviewBody', _t)
if _mm and _n0 and _n1 and _n2:
    _f, _comp, _lab, _desc, _helper, _key = _n0.groups()
    _md, _norm = _mm.group(2), _mm.group(3)
    _orig = _n0.group(0)
    _tail = '},' + _key + ')'
    if _orig.endswith(_tail):
        _head = _orig[:-len(_tail)]
        _inject = (
            ',children:typeof %s.preview==="string"&&%s.preview.trim()!==""&&'
            '%s("details",{className:"crtl-ans-preview",open:%s(t,%s.label).selected,onClick:(ev)=>ev.stopPropagation(),'
            'children:[%s("summary",{children:"جدول"}),%s("div",{children:%s(%s,{content:%s(%s.preview),context:__cx,links:"text"})})]})},%s)'
            % (_lab, _lab, _f, _helper, _lab, _f, _f, _f, _md, _norm, _lab, _key)
        )
        _t = _t[:_n0.start()] + _head + _inject + _t[_n0.end():]
        # این دو جایگزینی طولِ متن را عوض می‌کنند، پس باید بعد از برشِ بالا (که با اندیسِ
        # _n0 کار می‌کند) انجام شوند.
        _t = _t.replace(_n1.group(0), _n1.group(1) + '=' + _n1.group(2) + '.length===0?null:' + _n1.group(3) + '(' + _n1.group(4) + ',{crtlCtx:e,answered:')
        _t = _t.replace(_n2.group(0), 'function ' + _n2.group(1) + '({answered:e,crtlCtx:__cx}){return ' + _n2.group(2) + '("div",{className:' + _n2.group(3) + '.reviewBody')
        s = _t
open(path, 'w', encoding='utf-8').write(s)
PYEOF
                if [ "$ide_name" = "VSCode" ] && [ -f "$HOME/.claude/dsh-history/workspaces.json" ]; then
                    history_node="$(command -v node || true)"
                    for candidate in /opt/homebrew/bin/node /usr/local/bin/node; do
                        if [ -z "$history_node" ] && [ -x "$candidate" ]; then history_node="$candidate"; fi
                    done
                    if [ -n "$history_node" ]; then
                        "$history_node" "$REPO_DIR/dsh-claude-yeki/history-webview.mjs" "$ext_dir/index.js" || echo "[WARN] Claude history refresh is unavailable for $ext_dir" >&2
                    fi
                fi
                # Provider and family headers in the model picker. index.js is
                # rebuilt from its backup on every run, so this must come after
                # the rebuild. A drifted anchor only costs the headers — the
                # picker itself keeps working — hence a warning, not a failure.
                # افزونهٔ نسخهٔ کهنه (نه هم‌نسخه با بقیهٔ IDEها): لنگرش زورکی ساخته
                # نمی‌شود و در شمارشِ FAIL هم نمی‌آید — فقط پیام (حبیب ۲۳ نوامبر ۱۹:۰۷؛
                # نمونهٔ واقعی: Cursor با ۲٫۱٫۳۰۲ در برابرِ ۲٫۱٫۳۲۸ بقیه).
                ext_ver=$(basename "$(dirname "$ext_dir")" | sed 's/^anthropic\.claude-code-//; s/-darwin.*$//; s/-universal$//')
                if [ -n "${VARDE_MAX:-}" ] && [ "$ext_ver" != "$VARDE_MAX" ]; then
                    echo "[SKIP] Model picker: $ide_name نسخهٔ $ext_ver (نه $VARDE_MAX) ⇒ رد شد، لنگر ساخته نشد" >&2
                else
                MODEL_GROUPS_PATCH="$REPO_DIR/abzar/darvaze/scripts/patch_model_groups.py"
                if [ -f "$MODEL_GROUPS_PATCH" ] && command -v python3 >/dev/null 2>&1; then
                    if ! python3 "$MODEL_GROUPS_PATCH" "$ext_dir/index.js"; then
                        echo "[WARN] Model picker headers were not installed in $ext_dir" >&2
                        MODEL_GROUPS_FAILED=1
                    fi
                fi
                # Verify, don't assume: a run of an older copy of this script
                # rebuilt index.js once and quietly dropped the headers.
                if ! grep -q 'ccgh' "$ext_dir/index.js" 2>/dev/null; then
                    echo "[WARN] Model picker headers are missing from $ext_dir/index.js" >&2
                    MODEL_GROUPS_FAILED=1
                fi
                fi
            fi

            # Self-test: a broken injection would take the whole panel down,
            # so refuse to leave a file that no longer parses.
            ok=true
            if command -v node >/dev/null 2>&1; then
                node --check "$ext_dir/index.js" >/dev/null 2>&1 || ok=false
                # مرورگر باندل را ماژول بار می‌کند، ولی `node --check` روی `.js`
                # آن را CommonJS می‌خواند و خطای دستورِ ماژول را نمی‌بیند —
                # ۲۶ نوامبر ۲۰۲۶ همین شکاف یک `}` کم را رد کرد و پنل بالا نیامد.
                if LC_ALL=C grep -q 'import\.meta' "$ext_dir/index.js"; then
                    _dir="$(mktemp -d -t ccg-parse)"
                    cp "$ext_dir/index.js" "$_dir/index.mjs" 2>/dev/null \
                        && { node --check "$_dir/index.mjs" >/dev/null 2>&1 || ok=false; }
                    rm -rf "$_dir"
                fi
                node --check "$(dirname "$ext_dir")/extension.js" >/dev/null 2>&1 || ok=false
            fi
            is_patched "$ext_dir" || ok=false
            if [ "$ok" != true ]; then
                OUT="$OUT\n$(echo -e "${RED}[FAIL]${NC} self-test failed, rolling back: $ext_dir")"
                for f in "$ext_dir/index.css" "$ext_dir/index.js" "$(dirname "$ext_dir")/extension.js"; do
                    [ -f "$f.backup" ] && cp "$f.backup" "$f"
                done
                continue
            fi
            echo "$stamp" > "$ext_dir/.crtl-stamp"
            # هشِ خروجیِ همین پچ: اگر آپدیتِ بعدی index.js را عوض کند، js_patched
            # دیگر نمی‌خواند و پچ دوباره زده می‌شود.
            hash_stdin < "$ext_dir/index.js" > "$ext_dir/.crtl-js-stamp"

            ver="$(basename "$(dirname "$ext_dir")")"
            OUT="$OUT\n$(echo -e "${GREEN}[OK]${NC} Patched $ide_name ${ver#anthropic.claude-code-}: $ext_dir")"
            patched=$((patched + 1))
        fi
    done
}

START_MSG="
=== RTL Fix for Claude Code Extension === [$(date '+%Y-%m-%d %H:%M:%S')]
"

# بیشترین نسخهٔ افزونهٔ کلود بینِ همهٔ IDEها: ملاکِ «هم‌نسخه» برای پچِ مدل‌پیکر.
# افزونهٔ کهنه‌تر (مثلِ Cursor ۲٫۱٫۳۰۲ در برابرِ ۲٫۱٫۳۲۸) لنگرِ آن پچ را ندارد و
# نباید `[FAIL]` بدهد (حبیب ۲۳ نوامبر ۱۹:۰۷).
VARDE_MAX=""
for g in "$HOME"/.vscode/extensions/anthropic.claude-code-* \
         "$HOME"/.vscode-insiders/extensions/anthropic.claude-code-* \
         "$HOME"/.cursor/extensions/anthropic.claude-code-* \
         "$HOME"/.windsurf/extensions/anthropic.claude-code-* \
         "$HOME"/.windsurf-next/extensions/anthropic.claude-code-* \
         "$HOME"/.devin/extensions/anthropic.claude-code-*; do
    [ -d "$g" ] || continue
    v=$(basename "$g" | sed 's/^anthropic\.claude-code-//; s/-darwin.*$//; s/-universal$//')
    VARDE_MAX=$(printf '%s\n%s\n' "$VARDE_MAX" "$v" | sort -V | tail -1)
done

# Patch all supported IDEs
# NOTE: patterns are quoted so the glob expands inside patch_ide's own loop;
# unquoted patterns get expanded by the shell at the call site, and any match
# beyond the first is silently dropped since the function only reads $1/$2.
patch_ide "VSCode" "$HOME/.vscode/extensions/anthropic.claude-code-*/webview"
patch_ide "VSCode Insiders" "$HOME/.vscode-insiders/extensions/anthropic.claude-code-*/webview"
patch_ide "Cursor" "$HOME/.cursor/extensions/anthropic.claude-code-*/webview"
patch_ide "Windsurf" "$HOME/.windsurf/extensions/anthropic.claude-code-*/webview"
patch_ide "Windsurf Next" "$HOME/.windsurf-next/extensions/anthropic.claude-code-*/webview"
patch_ide "Devin" "$HOME/.devin/extensions/anthropic.claude-code-*/webview"

# The OpenRouter model selector overlay (migrated from project 216). Reapply
# after every RTL rebuild, including a stamp-only run. Anchor drift fails this install.
DEEPSEEK_MODEL_PATCH="$REPO_DIR/abzar/darvaze/scripts/patch_deepseek_models.py"
if [ -f "$DEEPSEEK_MODEL_PATCH" ] && [ "$HAVE_PYTHON" = true ]; then
    selector_ok=0
    for deepseek_ext in "$HOME"/.vscode/extensions/anthropic.claude-code-*/extension.js \
                        "$HOME"/.vscode-insiders/extensions/anthropic.claude-code-*/extension.js \
                        "$HOME"/.cursor/extensions/anthropic.claude-code-*/extension.js \
                        "$HOME"/.windsurf/extensions/anthropic.claude-code-*/extension.js \
                        "$HOME"/.windsurf-next/extensions/anthropic.claude-code-*/extension.js \
                        "$HOME"/.devin/extensions/anthropic.claude-code-*/extension.js; do
        [ -f "$deepseek_ext" ] || continue
        if python3 "$DEEPSEEK_MODEL_PATCH" "$deepseek_ext"; then
            selector_ok=$((selector_ok + 1))
        else
            # An obsolete copy must not stop the installer; the active one still counts.
            echo "[WARN] Could not install the model list in $deepseek_ext" >&2
        fi
    done
    # Only a total failure means no installed extension got the model list.
    if [ "$selector_ok" -eq 0 ]; then exit 1; fi
fi

# ستارهٔ سنجاقِ منوی مدل: پیامِ webview را به فایلِ سنجاق‌ها می‌نویسد (حبیب ۲۶ نوامبر
# ۰۱:۲۹). CSPِ webview هیچ connect-src ندارد، پس تنها راهِ نوشتن پیام به افزونه است.
# لنگرش یکتاست؛ نسخهٔ کهنه (Devin ۲٫۱٫۳۲۱/۳۲۲) فقط WARN می‌گیرد، مثلِ بقیه.
MODEL_PINS_PATCH="$REPO_DIR/abzar/darvaze/scripts/patch_model_pins.py"
if [ -f "$MODEL_PINS_PATCH" ] && [ "$HAVE_PYTHON" = true ]; then
    for pins_ext in "$HOME"/.vscode/extensions/anthropic.claude-code-*/extension.js \
                    "$HOME"/.vscode-insiders/extensions/anthropic.claude-code-*/extension.js \
                    "$HOME"/.cursor/extensions/anthropic.claude-code-*/extension.js \
                    "$HOME"/.windsurf/extensions/anthropic.claude-code-*/extension.js \
                    "$HOME"/.windsurf-next/extensions/anthropic.claude-code-*/extension.js \
                    "$HOME"/.devin/extensions/anthropic.claude-code-*/extension.js; do
        [ -f "$pins_ext" ] || continue
        python3 "$MODEL_PINS_PATCH" "$pins_ext" || \
            echo "[WARN] Could not install the model pin star in $pins_ext" >&2
    done
fi

if [ $patched -eq 0 ] && [ $skipped -gt 0 ]; then
    # everything already carries the current stamp; say nothing
    [ "$KILL_ZOMBIES" = true ] && "$REPO_DIR/kill-claude-zombies.sh" --yes
    exit 0
fi

echo "$START_MSG"
echo -e "$OUT"
if [ "$HAVE_PYTHON" != true ]; then
    echo -e "${YELLOW}[WARN]${NC} python3 not found — extension.js was left alone."
    echo "        The buttons fall back to index.js, which the webview caches;"
    echo "        install python3 for the cache-proof injection."
fi
if [ $patched -eq 0 ]; then
    echo -e "${RED}No Claude Code extensions found.${NC}"
    echo "Make sure Claude Code extension is installed in your IDE."
    exit 1
else
    echo -e "${GREEN}Patched $patched IDE(s) successfully.${NC}"
    echo ""
    echo "Restart your IDE to apply changes."

    # Drift check: an IDE update installs a fresh extension folder, which
    # silently drops the patch until the next run. Every supported IDE is
    # checked — warning only about VSCode left Windsurf and Cursor silent.
    for d in "$HOME"/.vscode/extensions/anthropic.claude-code-*/webview \
             "$HOME"/.vscode-insiders/extensions/anthropic.claude-code-*/webview \
             "$HOME"/.cursor/extensions/anthropic.claude-code-*/webview \
             "$HOME"/.windsurf/extensions/anthropic.claude-code-*/webview \
             "$HOME"/.windsurf-next/extensions/anthropic.claude-code-*/webview \
             "$HOME"/.devin/extensions/anthropic.claude-code-*/webview; do
        [ -d "$d" ] || continue
        if ! is_patched "$d"; then
            echo -e "${YELLOW}[WARN]${NC} unpatched extension version: $(basename "$(dirname "$d")")"
        fi
    done

    if [ "$KILL_ZOMBIES" = true ]; then
        "$REPO_DIR/kill-claude-zombies.sh" --yes
    fi

    if [ "$RELOAD" = true ]; then
        # Reload whichever supported IDE is in front, not always "Code".
        front="$(osascript -e 'tell application "System Events" to name of first process whose frontmost is true' 2>/dev/null || true)"
        case "$front" in
            Code|"Code - Insiders"|Cursor|Windsurf|"Windsurf Next"|Devin|Electron) ;;
            *) front="" ;;
        esac
        if [ -z "$front" ]; then
            echo -e "${YELLOW}No supported IDE in the foreground — press Cmd+R in the IDE yourself.${NC}"
        elif osascript -e "tell application \"System Events\" to tell process \"$front\" to keystroke \"r\" using command down" 2>/dev/null; then
            echo "Reloaded the $front window."
        else
            echo -e "${YELLOW}Could not auto-reload $front (needs Accessibility permission). Press Cmd+R.${NC}"
        fi
    fi
    if [ "${MODEL_GROUPS_FAILED:-0}" -ne 0 ]; then
        echo -e "${RED}[FAIL] Model picker headers are missing in at least one IDE.${NC}" >&2
        exit 1
    fi
fi
