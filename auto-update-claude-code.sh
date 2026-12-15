#!/bin/bash
# Keep the Claude Code extension current in every installed IDE, then re-apply
# the RTL patch. Driven by com.habib.claude-code-autoupdate.plist, which runs
# this at login and every few hours.
#
#   ./auto-update-claude-code.sh            check, install what is behind, patch
#   ./auto-update-claude-code.sh --dry-run  report only, change nothing
#   ./auto-update-claude-code.sh --force    re-install even when already current
#
# Two traps this script exists to avoid, both hit by hand before:
#   * /usr/local/bin/code on this machine is Cursor's CLI, not VSCode's, so
#     every IDE is addressed by its full path inside the .app bundle.
#   * Devin's own marketplace serves a years-old build and "upgrading" through
#     it silently downgrades, so IDEs that cannot be trusted to resolve the
#     extension themselves are fed the official .vsix from Open VSX instead.

set -e

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="$REPO_DIR/autoupdate.log"
LOG_MAX_BYTES=524288
DRY_RUN=false
FORCE=false

for arg in "$@"; do
    case $arg in
        --dry-run) DRY_RUN=true ;;
        --force)   FORCE=true ;;
        --help|-h)
            echo "Usage: ./auto-update-claude-code.sh [--dry-run] [--force]"
            exit 0 ;;
    esac
done

# Keep the log from growing without bound; truncate in place so launchd's open
# handle keeps working.
if [ -f "$LOG_FILE" ] && [ "$(wc -c < "$LOG_FILE" | tr -d ' ')" -gt "$LOG_MAX_BYTES" ]; then
    : > "$LOG_FILE"
fi

say() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }

# One run at a time. The patch script has its own lock; this one guards the
# download-and-install stretch, which is much longer.
LOCK_DIR="${TMPDIR:-/tmp}/crtl-autoupdate.lock"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    if [ -n "$(find "$LOCK_DIR" -maxdepth 0 -mmin +30 2>/dev/null)" ]; then
        rmdir "$LOCK_DIR" 2>/dev/null || true
        mkdir "$LOCK_DIR" 2>/dev/null || exit 0
    else
        exit 0
    fi
fi
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/crtl-au.XXXXXX")"
trap 'rmdir "$LOCK_DIR" 2>/dev/null; rm -rf "$TMP_DIR"' EXIT

# ---------------------------------------------------------------- IDE table
# name | extensions dir | CLI that can resolve the extension itself ("" = vsix)
IDES="
VSCode|$HOME/.vscode|/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code
VSCode Insiders|$HOME/.vscode-insiders|/Applications/Visual Studio Code - Insiders.app/Contents/Resources/app/bin/code-insiders
Cursor|$HOME/.cursor|/Applications/Cursor.app/Contents/Resources/app/bin/cursor
Windsurf|$HOME/.windsurf|
Windsurf Next|$HOME/.windsurf-next|
Devin|$HOME/.devin|
"

cli_for() {   # the binary used for a vsix install, even when the CLI cannot resolve by id
    case "$1" in
        "VSCode")          echo "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code" ;;
        "VSCode Insiders") echo "/Applications/Visual Studio Code - Insiders.app/Contents/Resources/app/bin/code-insiders" ;;
        "Cursor")          echo "/Applications/Cursor.app/Contents/Resources/app/bin/cursor" ;;
        "Windsurf")        echo "$HOME/.codeium/windsurf/bin/windsurf" ;;
        "Windsurf Next")   echo "/Applications/Windsurf - Next.app/Contents/Resources/app/bin/windsurf-next" ;;
        "Devin")           echo "/Applications/Devin.app/Contents/Resources/app/bin/devin-desktop" ;;
    esac
}

# Highest installed version in an extensions dir, empty when none.
installed_version() {
    local dir="$1" v best=""
    for d in "$dir"/extensions/anthropic.claude-code-*; do
        [ -d "$d" ] || continue
        v="${d##*claude-code-}"
        v="${v%%-*}"
        if [ -z "$best" ] || [ "$(printf '%s\n%s\n' "$best" "$v" | sort -V | tail -1)" = "$v" ]; then
            best="$v"
        fi
    done
    echo "$best"
}

newer_than() {   # newer_than A B -> true when A is strictly newer than B
    [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$1" ]
}

# launchd's PATH starts with /usr/bin, whose python3 is Apple's stub: after a macOS update it refuses
# to run until the Xcode licence is accepted, and every check then read as "offline" (MacBook, 6-7 Nov).
[ -d /opt/homebrew/bin ] && PATH="/opt/homebrew/bin:$PATH" && export PATH

# ---------------------------------------------------------------- latest
LATEST="$(curl -fsS --max-time 30 https://open-vsx.org/api/anthropic/claude-code 2>/dev/null \
          | python3 -c 'import sys,json; print(json.load(sys.stdin).get("version",""))' 2>/dev/null || true)"

if ! printf '%s' "$LATEST" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    say "could not read the official version (offline?) — nothing done"
    exit 0
fi

VSIX=""
fetch_vsix() {
    [ -n "$VSIX" ] && return 0
    local arch url
    case "$(uname -m)" in
        arm64) arch="darwin-arm64" ;;
        x86_64) arch="darwin-x64" ;;
        *) arch="darwin-arm64" ;;
    esac
    url="https://open-vsx.org/api/Anthropic/claude-code/$arch/$LATEST/file/Anthropic.claude-code-$LATEST@$arch.vsix"
    if curl -fsSL --max-time 600 -o "$TMP_DIR/cc.vsix" "$url" && [ -s "$TMP_DIR/cc.vsix" ]; then
        VSIX="$TMP_DIR/cc.vsix"
        return 0
    fi
    say "could not download the vsix for $LATEST"
    return 1
}

# ---------------------------------------------------------------- پیش‌پروازِ لنگر
# پیش از هر نصب، پچ‌ها روی همان vsixِ دانلودنشده خشک زده می‌شوند (حبیب ۲۵ نوامبر
# ۲۰۲۶: مواظب باشیم آپدیت، پچ را نصفه نشکند). قرمز ⇒ هیچ چیز نصب نمی‌شود.
PREFLIGHT="$REPO_DIR/abzar/chek_langar_pish_az_nasb.py"
if [ "$DRY_RUN" != true ] && [ -f "$PREFLIGHT" ]; then
    behind=false
    while IFS='|' read -r name dir by_id; do
        [ -z "$name" ] && continue
        [ -d "$dir/extensions" ] || continue
        bin="$(cli_for "$name")"
        [ -x "$bin" ] || [ -x "$by_id" ] || continue
        newer_than "$LATEST" "$(installed_version "$dir")" && behind=true
    done <<< "$IDES"
    if [ "$behind" = true ]; then
        fetch_vsix || exit 1
        if python3 "$PREFLIGHT" --vsix "$VSIX" --version "$LATEST" > "$TMP_DIR/preflight.md" 2>&1; then
            say "پیش‌پروازِ لنگر سبز: $LATEST با پچ‌های فعلی می‌نشیند"
        else
            say "⛔ پیش‌پروازِ لنگر قرمز شد — $LATEST نصب نشد. گزارش:"
            sed 's/^/    /' "$TMP_DIR/preflight.md" >> "$LOG_FILE"
            exit 1
        fi
    fi
fi

# ---------------------------------------------------------------- work
updated=0
checked=0
behind_only=0

while IFS='|' read -r name dir by_id; do
    [ -z "$name" ] && continue
    [ -d "$dir/extensions" ] || continue
    # An uninstalled IDE can leave its extensions folder behind. Without this
    # the run would try, fail and report a failure on every single tick.
    bin="$(cli_for "$name")"
    if [ ! -x "$bin" ] && [ ! -x "$by_id" ]; then
        continue
    fi
    checked=$((checked + 1))
    have="$(installed_version "$dir")"
    if [ -n "$have" ] && [ "$FORCE" != true ] && ! newer_than "$LATEST" "$have"; then
        continue
    fi
    behind_only=$((behind_only + 1))
    say "$name: $have -> $LATEST"
    if [ "$DRY_RUN" = true ]; then
        continue
    fi

    ok=false
    if [ -n "$by_id" ] && [ -x "$by_id" ]; then
        if "$by_id" --install-extension anthropic.claude-code --force >/dev/null 2>&1; then
            ok=true
        fi
    fi
    if [ "$ok" != true ]; then
        bin="$(cli_for "$name")"
        if [ -x "$bin" ] && fetch_vsix; then
            "$bin" --install-extension "$VSIX" --force >/dev/null 2>&1 && ok=true
        fi
    fi

    # Devin's own installer can hang or install nothing (7 Nov: FAILED, still on 2.1.318), and the
    # Open VSX download can drop. VS Code's copy of the same version is the same build, so it is
    # copied in as is, with the RTL patch taken off again (the patch step below puts it back).
    # Only while Devin is closed (Habib, 7 Nov: «بله»), so nothing changes under an open window.
    if [ "$ok" != true ] && [ "$name" = "Devin" ] && ! pgrep -x Devin >/dev/null 2>&1; then
        src="$(ls -d "$HOME"/.vscode/extensions/anthropic.claude-code-"$LATEST"-* 2>/dev/null | head -1)"
        dst="$dir/extensions/anthropic.claude-code-$LATEST"
        if [ -n "$src" ] && [ ! -e "$dst" ] && ditto "$src" "$dst"; then
            for f in webview/index.css webview/index.js extension.js; do
                [ -f "$dst/$f.backup" ] && mv -f "$dst/$f.backup" "$dst/$f"
            done
            python3 - "$dir/extensions/extensions.json" "$LATEST" <<'PYEOF' && ok=true
import json, sys
path, ver = sys.argv[1], sys.argv[2]
data = json.load(open(path))
base = path.rsplit('/', 1)[0] + '/anthropic.claude-code-' + ver
hit = False
for e in data:
    if e.get('identifier', {}).get('id', '').lower() == 'anthropic.claude-code':
        e['version'] = ver
        e['relativeLocation'] = base.rsplit('/', 1)[1]
        e.setdefault('location', {}).update(fsPath=base, path=base, external='file://' + base, scheme='file')
        hit = True
if not hit:
    sys.exit(1)
json.dump(data, open(path, 'w'))
PYEOF
            [ "$ok" = true ] && say "$name: copied $LATEST from VS Code"
        fi
    fi

    # Trust the folder, not the installer's exit code: Devin's marketplace
    # reports success while installing an older build.
    now="$(installed_version "$dir")"
    if [ "$now" = "$LATEST" ]; then
        say "$name: now on $LATEST"
        updated=$((updated + 1))
    else
        say "$name: FAILED, still on ${now:-none}"
    fi
done <<< "$IDES"

# ---------------------------------------------------------------- CLI
# The terminal `claude` is a separate npm install with its own version and its
# own updater (switched off in ~/.claude.json), so it drifts behind the
# extensions unless this keeps it in step. launchd has no nvm in PATH, so the
# binary is found by path; npm is the one next to it, never a global guess.
# ۲۵ نوامبر ۲۰۲۶: نصبِ اصلی «native» است (~/.local/bin/claude) و npmِ Homebrew هم
# سرِ جایش مانده (پروژهٔ ۲۰۱ با مسیرِ /opt/homebrew/bin/claude صدایش می‌زند). پس
# هر دو هم‌نسخه نگه داشته می‌شوند: native با `claude update`، npm با npm خودش.
# دلیلِ این‌که این‌جا فقط npm نبود: `claude --version` عوض نمی‌شد و نسخه‌ها جدا می‌افتادند.
update_cli() {
    local bin dir now rc=0 native=false npm_cli npm_dir
    # مسیرِ native را صریح می‌سنجیم: این اسکریپت /opt/homebrew/bin را اولِ PATH
    # می‌گذارد، پس `command -v claude` همان npmِ Homebrew را برمی‌گرداند و نصبِ
    # اصلی هرگز به‌روز نمی‌شد (۲۵ نوامبر ۲۰۲۶).
    for bin in "$HOME/.local/bin/claude" "$(command -v claude 2>/dev/null || true)"; do
        [ -n "$bin" ] && [ -L "$bin" ] || continue
        case "$(readlink "$bin")" in *".local/share/claude/versions/"*) native=true; break ;; esac
    done
    if [ "$native" = true ]; then
        now="$("$bin" --version 2>/dev/null | awk '{print $1}')"
        if newer_than "$LATEST" "$now"; then
            if [ "$DRY_RUN" = true ]; then
                say "CLI (native): behind (${now:-none} -> $LATEST)"
            else
                say "CLI (native): updating ${now:-none} -> $LATEST"
                before="$now"
                "$bin" update >/dev/null 2>&1 || true
                now="$("$bin" --version 2>/dev/null | awk '{print $1}')"
                # موفقیت = نسخهٔ CLI جلو رفت؛ نه برابر شدن با نسخهٔ Open VSX (CLI ممکن است زودتر منتشر شود)
                if [ -n "$now" ] && newer_than "$now" "$before"; then say "CLI (native): now on $now"; else say "CLI (native): FAILED, still on ${now:-none}"; rc=1; fi
            fi
        else
            say "CLI (native): already on ${now:-?}"
        fi
    fi
    # npm side (Homebrew's node on this machine)
    npm_cli="$(ls -1 "$HOME"/.nvm/versions/node/*/bin/claude 2>/dev/null | sort -V | tail -1)"
    [ -z "$npm_cli" ] && [ -x "${CLAUDE_HOMEBREW_BIN:-/opt/homebrew/bin}/claude" ] && npm_cli="${CLAUDE_HOMEBREW_BIN:-/opt/homebrew/bin}/claude"
    if [ -z "$npm_cli" ]; then
        [ "$native" = true ] || say "CLI: FAILED, claude not found (native, ~/.nvm or /opt/homebrew/bin)"
        return 0
    fi
    npm_dir="$(dirname "$npm_cli")"
    now="$(PATH="$npm_dir:$PATH" "$npm_cli" --version 2>/dev/null | awk '{print $1}')"
    if ! newer_than "$LATEST" "$now"; then say "CLI (npm): already on ${now:-?}"; return 0; fi
    if [ "$DRY_RUN" = true ]; then say "CLI (npm): behind (${now:-none} -> $LATEST)"; return 0; fi
    say "CLI (npm): updating ${now:-none} -> $LATEST"
    before="$now"
    PATH="$npm_dir:$PATH" "$npm_dir/npm" install -g "@anthropic-ai/claude-code@$LATEST" >/dev/null 2>&1 || true
    now="$(PATH="$npm_dir:$PATH" "$npm_cli" --version 2>/dev/null | awk '{print $1}')"
    if [ -n "$now" ] && newer_than "$now" "$before"; then say "CLI (npm): now on $now"; else say "CLI (npm): FAILED, still on ${now:-none}"; rc=1; fi
}
update_cli

if [ "$DRY_RUN" = true ]; then
    say "dry run: $behind_only of $checked IDE(s) behind $LATEST"
    exit 0
fi

if [ "$behind_only" -eq 0 ] && [ "$FORCE" != true ]; then
    # One quiet line so the log proves the agent is alive; without it a silent
    # run and a dead agent look exactly the same.
    say "all $checked IDE(s) already on $LATEST"
fi

if [ "$updated" -gt 0 ] || [ "$FORCE" = true ]; then
    say "re-applying the RTL patch"
    # --with-font matches what the patch agent uses, so both produce the same CSS
    rc=0
    out="$("$REPO_DIR/fix-rtl-claude.sh" --with-font --no-reload 2>&1)" || rc=$?
    printf '%s\n' "$out" | sed 's/^/    /'
    # exit 75 = another patch run held the lock the whole wait; say it in the
    # summary instead of letting it vanish behind the pipe
    [ "$rc" -eq 75 ] && say "patch NOT applied: another patch run held the lock — it will be re-applied on the next run"
    say "done: $updated IDE(s) updated to $LATEST"
fi
