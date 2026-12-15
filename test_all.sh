#!/bin/bash
# Run every test, even after a failure, then exit non-zero if any failed.
# The old `&&` chain stopped at the first red, so later tests were never seen.
set -u
cd "$(dirname "$0")"

pass=0
skip=0
fail=0
failed=()
skipped=()

run() {
  local name="$1"
  shift
  printf '\n=== %s ===\n' "$name"
  "$@"
  local rc=$?
  if [ "$rc" -eq 0 ]; then
    pass=$((pass + 1))
  elif [ "$rc" -eq 77 ]; then
    skip=$((skip + 1))
    skipped+=("$name")
  else
    fail=$((fail + 1))
    failed+=("$name")
  fi
}

run "wezterm" node --no-warnings --experimental-strip-types mods/rtl-wezterm/test_rtl_wezterm.mjs
run "chatgpt patch" python3 test_chatgpt_patch.py
run "chatgpt folder patch" python3 test_chatgpt_folder_patch.py
run "chatgpt folder filter" node test_chatgpt_folder_filter.cjs
# دو آزمونِ «chatgpt folder query» و «… query new» حذف شدند (۲۶ نوامبر ۲۰۲۶،
# حبیب: «گزینه ۳ رو بزن»): هر دو کدِ *نصب‌شدهٔ* افزونهٔ ChatGPT را لازم دارند و آن
# افزونه روی این مک در هیچ‌کدام از هفت پوشهٔ ادیتور نصب نیست ⇒ همیشه ۷۷ می‌دادند.
run "chatgpt history click" node test_chatgpt_history_click.cjs
run "chatgpt panel state" node test_chatgpt_panel_state.cjs
run "chatgpt font spacing" node test_chatgpt_font_spacing.cjs
run "chatgpt header" node test_chatgpt_header.cjs
run "chatgpt layout" node test_chatgpt_layout.cjs
run "chatgpt tabs" env NODE_PATH=node_modules node test_chatgpt_tabs.cjs
run "chatgpt tabs memory" env TABS_ROUTER=memory NODE_PATH=node_modules node test_chatgpt_tabs.cjs
run "claude top buttons" node test_claude_top_buttons.cjs
run "copilot rtl" node test_copilot_rtl.cjs
run "ja button" node test_ja_dokme.cjs
run "claude stamp" node test_claude_stamp.cjs
run "claude hooks in chat" node test_claude_hooks_in_chat.cjs
run "claude hads order" node test_claude_hads_tartib.cjs
run "hads" node mods/hads/test_hads.mjs
run "hads fekr dobare" node mods/hads/test_fekr_dobare.mjs
run "hermes pii" python3 Doc/abzar/chek_hermes_pii.py
run "claude translation" env NODE_PATH=node_modules node test_claude_tarjome.cjs
run "claude plugin prompt" node test_claude_plugin_prompt.cjs
run "claude top wait" env NODE_PATH=node_modules node test_claude_top_wait.cjs
run "claude ask visible" node test_claude_ask_visible.cjs
run "claude amar" node test_claude_amar.cjs
run "claude code rangi" env NODE_PATH=node_modules node test_claude_code_rangi.cjs
run "claude code ink" node test_claude_code_ink.cjs
run "claude hover open" env NODE_PATH=node_modules node test_claude_hover_baz.cjs
run "hover farsi" node Doc/abzar/test_hover_farsi.cjs
run "claude hover khattire" env NODE_PATH=node_modules node Doc/abzar/test_hover_khattire.cjs
run "payam bine seshni" env PYTHONDONTWRITEBYTECODE=1 python3 Doc/abzar/test_peer_send.py
run "claude ask width" node test_claude_ask_width.cjs
run "claude tanzimat" env NODE_PATH=node_modules node test_claude_tanzimat.cjs
run "usage xss" env NODE_PATH=node_modules node test_usage_xss.cjs
run "usage snap" node test_usage_snap.cjs
run "usage compact" env NODE_PATH=node_modules node test_usage_compact.cjs

# Root tests that were outside the old chain.
run "claude fekr shenavar" env NODE_PATH=node_modules node test_claude_fekr_shenavar.cjs
run "claude navar" env NODE_PATH=node_modules node test_claude_navar.cjs
run "claude tik ha" env NODE_PATH=node_modules node test_claude_tik_ha.cjs
run "codex tanzimat" env NODE_PATH=node_modules node test_codex_tanzimat.cjs
run "reset ha" node test_reset_ha.mjs
run "nam kohne" python3 Doc/abzar/chek_nam_kohne.py
run "service ha" python3 Doc/abzar/chek_service_ha.py
run "rename gate" bash Doc/abzar/rename_ba_check.sh --selftest
# پیامِ ناظر-۱۳۶ ۲۴ نوامبر ۱۸:۲۴ (تاییدِ حبیب): سازنده‌ها پیش از چکر، وگرنه
# «بلوک اضافه شد، جدول ساخته نشد» چکر را قرمزِ گمراه‌کننده می‌کند (دو بار در دو روز).
# تلهٔ شمارشِ پروسه: grep روی ps پوسته‌ها را هم می‌شمارد؛ برای شمردنِ آزمون از pgrep -f استفاده کن.
run "shenasname saz" python3 Doc/abzar/jadval_motaghayer.py
run "barge saz" python3 abzar/barge_saz.py
run "barge asari" python3 Doc/abzar/test_barge_asari.py
run "motaghayer" python3 Doc/abzar/chek_motaghayer.py
run "tatbigh" python3 Doc/abzar/tatbigh_opencode.py
# تعریف ۴۹: گیتِ سخت روی شمارنده‌هایی که بسته شدند (بی‌صاحب · بی‌provider) — اگر
# برگردند قرمزِ درست. بی‌قیمت و بی‌usage بدهیِ بازند و فقط گزارش می‌شوند تا قرمزِ
# همیشگی/سکوتِ همیشگی هیچ‌کدام پیش نیاید (ایرادِ ۷ ناظر-۱۳۶، ۲۵ نوامبر).
# `بی_قیمت_asari` هم بسته است (۹ دسامبر ۲۰۲۶): فقط ردیف‌های خطِ تازهٔ Asari را
# می‌بیند، پس بدهیِ کهنهٔ opencode/openrouter گیت را قرمز نمی‌کند.
run "log kamel" python3 Doc/abzar/chek_log_kamel.py --az 2026-11-25T02:20:00Z --gate بی_صاحب,بی_provider,بی_قیمت_asari
# «حدس کنسل شد» (حبیب ۲۵ نوامبر ۰۵:۵۴): هیچ عددِ دلاریِ تخمینی در تعریف‌ها نماند.
run "takhmin" python3 Doc/abzar/chek_takhmin.py
# هر هارنس باید سالم به دروازه برسد — نامِ رزروشده/آدرسِ نادرست/کلیدِ نبود (۲۵ نوامبر ۱۳:۲۵)
run "harness ha" python3 Doc/abzar/chek_harness_ha.py
# یک دروازه، همهٔ پرووایدرها از providers.toml — پرووایدرِ تازه = بلوکِ تازه، نه کد (۲۵ نوامبر ۱۹:۴۹)
run "darvaze pishfarz" python3 Doc/abzar/test_darvaze_pishfarz.py
run "gateway first byte" python3 abzar/darvaze/scripts/test_gateway_first_byte.py --quick
# کشفِ عمومیِ مدل: پرووایدرِ تازه فقط با TOML، بی عددِ ساختگی، کشِ خرابی (تعریف ۶۱)
run "auto model" python3 Doc/abzar/test_auto_model.py
run "remembr cache" python3 Doc/abzar/test_remembr_cache.py
# لانچر نباید به شمارهٔ نسخه گره خورده باشد — fallbackِ بی‌مسیر بی‌صدا کهنه اجرا می‌شد (۲۶ نوامبر)
run "lancher noskhe" python3 Doc/abzar/test_lancher_noskhe.py
# اسلایدرِ افورت و برچسبِ پرووایدر در منوی VS Code: فقط ردیفِ مدرک‌دار، و
# سرتیترِ پرووایدر نباید با نامِ خانواده یکی شود (حبیب ۲۶ نوامبر: «الف»)
run "caps saz" python3 abzar/darvaze/scripts/saz_model_caps_picker.py
run "caps asari" python3 Doc/abzar/test_caps_asari.py
run "model groups" node abzar/darvaze/scripts/test_model_groups.cjs
run "model providers" node abzar/darvaze/scripts/test_model_providers.cjs
run "model selector flow" node abzar/darvaze/scripts/test_model_selector_flow.cjs
# خطِ مشخصاتِ زیرِ هر مدل: قیمت/کانتکست از دفترچهٔ رسمی، بی جملهٔ تبلیغاتی (۲۶ نوامبر)
run "spec line" python3 Doc/abzar/test_spec_line.py
# ستارهٔ سنجاق: پیامِ webview ⇒ فایلِ سنجاق‌ها، و بلوکِ «★ سنجاق‌شده» اولِ فهرست (۲۶ نوامبر ۰۱:۲۹)
run "pin model" python3 Doc/abzar/test_pin_model.py
run "shomare yekta" python3 Doc/abzar/chek_shomare.py
run "ide nasb" bash test_ide_nasb.sh
# فورکِ کد مود بیرونِ مخزن نصب می‌شود (پوشهٔ روزشمار ممکن است عوض شود)؛ این دو
# خط می‌سنجند که نسخهٔ نصب‌شده با مخزن یکی است و پلِ MCP سالم است (۲۶ نوامبر ۲۰۲۶).
run "fork code nasb" bash abzar/code-mcp/nasb.sh --check
run "fork code pool" node abzar/code-mcp/test_pool.mjs
run "andaze codemode" python3 Doc/abzar/test_andaze_codemode.py
run "masraf jam" /opt/homebrew/bin/python3 Doc/abzar/test_masraf_jam.py
# منبعِ حقیقتِ واحد (پروپوزال ۵۳، فاز ۳): هیچ خواننده‌ای فایلِ قدیمی را نخواند؛
# اپ و نوارِ کنارِ چت هر دو از truth-summary.json بخوانند (۲۶ نوامبر ۲۰۲۶).
run "manba vahid" python3 Doc/abzar/test_manba_vahid.py
run "cost panel" node dsh-side-panel/test/cost.test.mjs
run "dsh yaml" python3 Doc/abzar/chek_dsh_yaml.py
run "dsh usage sync" /opt/homebrew/bin/python3 Doc/abzar/test_dsh_usage_sync.py
run "dsh atomic" /opt/homebrew/bin/python3 Doc/abzar/test_dsh_profile_atomic.py
run "usage menubar" bash apps/claude-usage/swift/tests/run_menubar.sh
run "asari tab" bash apps/claude-usage/swift/tests/run_asari.sh

printf '\n=== SUMMARY: %d passed, %d skipped, %d failed ===\n' "$pass" "$skip" "$fail"
if [ "${#skipped[@]}" -gt 0 ]; then
  for name in "${skipped[@]}"; do
    printf 'SKIPPED: %s\n' "$name"
  done
fi
if [ "${#failed[@]}" -gt 0 ]; then
  for name in "${failed[@]}"; do
    printf 'FAILED: %s\n' "$name"
  done
fi
[ "$fail" -eq 0 ]
