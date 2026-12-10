# تعریف ۵۸ — Asari در همهٔ هارنس‌ها (سیم‌کشیِ بیرونِ مخزن)

> حبیب ۹ دسامبر ۲۰۲۶ ۱۶:۰۶: «عین اوپن‌گت که همه‌جا هست، اینم باید همه‌جا باشه. تو همه‌چی باید باشه.»
> این سند فقط برای چیزهایی است که **در گیت نیستند**: کانفیگِ هارنس‌ها زیرِ `~` و Keychain.
> کد و کاتالوگِ داخلِ مخزن در تعریف‌های ۳۱–۳۸ و ردیفِ ۱۴۵ ِ `19_open_tasks.md` است.

## ۱ · چه چیزی، کجا، با چه پشتیبانی

| هارنس | فایل | چه شد | پشتیبان (همان پوشه) |
|---|---|---|---|
| OpenCode CLI/دسکتاپ | `~/.config/opencode/opencode.json` | پرووایدرِ `asari` با `@ai-sdk/anthropic` روی دروازه (`127.0.0.1:50990/v1`)، هدرِ `X-Harness: opencode`، مدل `asari/deepseek-v4.1-flash-1017` | `opencode.json.bak-2026-12-09` |
| OpenCode CLI | `~/.local/bin/opencode` | `OPENCODE_MODEL` جایگزینِ مدلِ پیش‌فرض شد؛ کلیدِ OpenRouter فقط وقتی مدل `openrouter/*` است اجباری می‌شود | `opencode.bak-2026-12-09` |
| DSH دسکتاپ | `~/.dsh/profiles/desktop/cordis.patch.yml` | بلوکِ `asari` زیرِ `llm-pi-ai.providers` با `api: openai-completions` و `baseURL: https://api.asari.ai/api/v1/serving` | `cordis.patch.yml.bak-2026-12-09` |
| DSH headless | `~/.dsh/profiles/headless/cordis.patch.yml` | همان بلوک، تا `dsh --profile headless` هم مدل را ببیند | `cordis.patch.yml.bak-2026-12-09` |
| DSH (کلید) | `~/.dsh/.env` | `ASARI_API_KEY` (مجوزِ ۶۰۰؛ مقدار هرگز چاپ نمی‌شود) | — (فقط یک خط اضافه شد؛ نسخهٔ قبلی در بکاپِ همان پوشه نیست) |
| Codex | `~/.codex/config.toml` | `[model_providers.asari]` با `wire_api = "responses"` (چت دیگر پشتیبانی نمی‌شود) و `env_key = "ASARI_API_KEY"` | `config.toml.bak-2026-12-09` |
| Codex | `~/.codex/asari.config.toml` | پروفایلِ تازه: `model`, `model_provider`, `web_search = "disabled"` (آساری ابزارِ `web_search` را ۴۰۰ می‌کند) | فایلِ نو — قبلاً نبود |
| Codex | `~/.zshrc` | تابعِ `codex` که کلید را **لحظهٔ اجرا** از Keychain (`habib-claude-asari`) می‌خواند و در هیچ فایلی نمی‌نویسد | `zshrc.bak-2026-12-09` |
| هرمس | `~/.hermes/config.yaml` | `asari/deepseek-v4.1-flash-1017` زیرِ `providers.darvaze.models` با `context_length: 1048576` | `config.yaml.bak-2026-12-09` |
| هرمس | `~/.hermes/provider_models_cache.json` | دو ورودیِ دروازه از `/local/models.json` تازه شد (۴۱۷ شناسه؛ قبلاً ۴۰۰/۴۰۲ و بدونِ asari) | `provider_models_cache.json.bak-2026-12-09` |
| Cursor | — | نصب نیست؛ `cursor-agent` هم آدرس/کلیدِ سفارشی نمی‌پذیرد ⇒ دستی و بیرون از این تعریف | — |

**Keychain:** `habib-claude-asari` (حساب `default-vscode`) تنها جای کلید برای دروازه/OpenCode/Codex است.
کلید یک بار در خروجیِ ترمینالِ ۹ دسامبر لو رفت ⇒ **پیش از استفادهٔ بلندمدت باید عوض شود**؛ بعد از تعویض فقط Keychain و خطِ `ASARI_API_KEY` در `~/.dsh/.env` عوض می‌شوند (بقیه خودکار است).

## ۲ · چرا با پشتیبان

همهٔ این فایل‌ها بیرونِ مخزن‌اند؛ اگر خراب شوند، گیت نجاتشان نمی‌دهد. هر تغییر در ۹ دسامبر ۲۰۲۶ یک نسخهٔ `*.bak-2026-12-09` کنارِ خودش دارد. **بازگشت:** همان بکاپ را روی فایلِ اصلی برگردان و سرویسِ مربوطه را ری‌استارت کن (DSH)، پنجره را Reload کن (IDE)، یا ترمینالِ تازه باز کن (`codex`).

## ۳ · سنجش (دو شرط)

**الف) هر هارنس asari دارد:**

```
python3 Doc/abzar/chek_harness_ha.py
```

باید برای «کلود کد CLI/اکستنشن»، «هرمس CLI/دسکتاپ»، «اوپن کد CLI/دسکتاپ»، «دیپ‌سیک هارنس» و «codex» ستونِ `asari=True` بدهد و «جمعِ ایرادها: ۰» باشد. (cursor عمداً بدونِ asari است.)
خرابکاریِ ثبت‌شده: حذفِ `asari` از `opencode.json` ⇒ ۲ قرمز (CLI و دسکتاپ).

**ب) افورت در کرکرهٔ IDE:**

```
node -e "const m=require('./abzar/darvaze/scripts/vscode_model_catalog.cjs');console.log(m.modelChoices().find(r=>r.value==='asari/deepseek-v4.1-flash-1017'))"
```

باید `supportsEffort: true` و `supportedEffortLevels: ['low','high','max']` بدهد. خرابکاریِ ثبت‌شده: خالی‌کردنِ `effort` در `merged-models.json` ⇒ ردیف از caps می‌رود.

▪ باطل می‌شود اگر: حبیب بگوید «Asari توی فلان هارنس نیست» یا «افورتش نیست» ⇐ همان دو فرمانِ بالا؛ اگر منبعِ خرابی بیرونِ مخزن بود (فایلِ `~`)، از بکاپِ ۹ دسامبر برگردانده و دوباره سنجیده می‌شود.
▪ باطل می‌شود اگر: حبیب بگوید «کلیدِ آساری عوض شد و جایی کار نکرد» ⇐ `security find-generic-password -s habib-claude-asari -w | wc -c` (فقط طول) و `grep -c '^ASARI_API_KEY=' ~/.dsh/.env` باید ۱ باشد.

**پ) از ۱۰ دسامبر ۲۰۲۶ کشِ هرمس خودکار است** (تعریف ۶۱): jobِ `com.habib.darvaze-catalog` هر ۶ ساعت `sync_harness_models.py` را اجرا می‌کند و فقط کلیدهای `127.0.0.1:50990` را بازنویسی می‌کند (بکاپِ روزانه، فقط در روزِ تغییر). مدلِ تازه ⇒ نوتیفِ مک. سنجش: `launchctl print gui/501/com.habib.darvaze-catalog | grep state` و `tail -5 ~/Library/Logs/darvaze-catalog.log`.

## ۴ · دفترِ فایل‌های بیرونِ گیت

هر ویرایشِ فایلِ بیرونِ گیت (کانفیگِ هارنس‌ها، `.env`، `zshrc`، plist، اسکیل‌ها) از این پس در [تعریف ۵۹](59_tarif_fail_haye_biron_az_git_v1.md) ثبت می‌شود؛ این تعریف فقط نقشهٔ سیم‌کشیِ Asari در هارنس‌هاست.
