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

## ۵ · سه مدلِ Asari و نامِ واحد (۱۴ دسامبر ۲۰۲۶)

> حبیب ۱۴ دسامبر ۲۱:۳۰: «اولا این مدل جدید اساری رو اضافه کن دوما چرا اسم دقیق نمینویسی؟» و بعد «همه شو بزن».

منبع: مستندِ خودِ Asari (`docs.asari.ai/models.md`) + فهرستِ زندهٔ `/api/v1/serving/models`؛ هر دو در ۱۴ دسامبر ۲۰۲۶ خوانده شدند.

| مدل | شناسه | ورودی · کش · خروجی (بر میلیون) | کانتکست / سقفِ خروجی | در کدام هارنس |
|---|---|---|---|---|
| DeepSeek V4.1 Flash 1017 · Asari | `deepseek-v4.1-flash-1017` | $0.35 · $0.007 · $1.40 | 1,048,576 / 393,216 | DSH · هرمس · Codex (نه OpenCode — بخشِ «برداشتنِ دروازه از OpenCode» پایین) |
| DeepSeek V4.1 Flash 1017 Flex · Asari | `deepseek-v4.1-flash-1017-flex` | $0.025 · $0.00125 · $0.245 | همان | DSH · هرمس · Codex |
| DeepSeek V4.1 Flash 1214 · Asari | `deepseek-v4.1-flash-1214` | $0.35 · $0.007 · $1.40 | همان | DSH · هرمس · Codex |

**قاعدهٔ نام (از این به بعد):** شمارهٔ نسخه همیشه در نام می‌آید و اسمِ پرووایدر آخر: `DeepSeek V4.1 Flash <نسخه> [Flex] · Asari`. این نام در `providers.toml` منبعِ حقیقت است و همان در OpenCode، DSH، هرمس و کشِ انتخابگرِ کلود کد می‌نشیند. پیش از این، همین مدل‌ها در جاهای مختلف «DeepSeek V4.1 Flash · Asari» و «DeepSeek V4.1 Flash · Asari Flex» بودند و نسخه در نام نبود.

| فایل | تغییرِ ۱۴ دسامبر | بکاپ |
|---|---|---|
| `~/.config/opencode/opencode.json` | **برگردانده شد** — حبیب ۱۴ دسامبر ۲۲:۱۰: «اون تغییراتی که دادی رو برای اوپن کد بردار خودم اساری رو به عنوان پرووایدر اضافه کردم تووی تنظیمات» | بازگشت به `opencode.json.bak-2026-12-14`؛ نسخهٔ تغییرکرده در `opencode.json.bak-2026-12-14-before-revert` |
| `~/.dsh/profiles/desktop/cordis.patch.yml` | همان سه مدل | `cordis.patch.yml.bak-2026-12-14` |
| `~/.dsh/profiles/headless/cordis.patch.yml` | همان سه مدل | `cordis.patch.yml.bak-2026-12-14` |
| `~/.hermes/config.yaml` | کلیدِ `asari/deepseek-v4.1-flash-1214` | `config.yaml.bak-2026-12-14` |
| `~/.codex/asari-1214.config.toml` | پروفایلِ نو ⇒ `codex --profile asari-1214` | — (فایلِ نو) |

**سنجش:** `python3 Doc/abzar/test_darvaze_pishfarz.py` (۴۹/۴۹) و `python3 Doc/abzar/chek_harness_ha.py` (جمعِ ایرادها ۰). خرابکاریِ ثبت‌شده: حذفِ بلوکِ ۱۲۱۴ از `providers.toml` ⇒ ۲ قرمز.

### برداشتنِ دروازه از OpenCode (۱۴ دسامبر ۲۲:۱۴ و ۲۲:۴۲)

> حبیب ۱۴ دسامبر ۲۲:۱۰: «اون تغییراتی که دادی رو برای اوپن کد بردار خودم اساری رو به عنوان پرووایدر اضافه کردم تووی تنظیمات».
> و ۲۲:۴۰: «کلا این دروازه کیری رو حذفش کن» ← در پاسخ به پرسشِ «تا کجا؟» گزینهٔ **«فقط از OpenCode»** را انتخاب کرد.

- **۲۲:۱۴ — برگرداندنِ اول:** `~/.config/opencode/opencode.json` به نسخهٔ `opencode.json.bak-2026-12-14` برگشت؛ آن بلوک دو مدلِ Asari با نامِ قدیمی داشت (که خودِ حبیب نوشته بود).
- **۲۲:۴۲ — حذفِ کاملِ دروازه از OpenCode:** هر دو بلوکِ `provider.darvaze` و `provider.asari` (هر دو با `baseURL: http://127.0.0.1:50990/v1`) از `~/.config/opencode/opencode.json` برداشته شد؛ الان `"provider": {}` و ۲۴ سرورِ MCP دست‌نخورده. بکاپ: `opencode.json.bak-2026-12-14-before-hazf-darvaze`. سنجش: `grep -c "50990\|darvaze" ~/.config/opencode/opencode.json` = ۰.
- **OpenCode (Rune) الان پرووایدرِ Asari را از تنظیماتِ بومیِ خودش می‌گیرد** (حبیب در تنظیمات integration با `integrationID=asari` ساخت — لاگ `credential created` ۲۱:۱۲:۵۳Z). دراپ‌منوی Rune گروهِ `asari` در حالتِ جمع‌شده (`collapsed`) بود که در `~/Library/Application Support/rune-opencode/opencode.sqlite` جدولِ `state` کلیدِ `settings-v2.models.providers` دیده می‌شود؛ برای دیدنِ مدل‌ها روی سرتیترِ Asari بزن تا باز شود.
- **دروازه برای بقیه روشن ماند** (به انتخابِ حبیب): کلود کد (`claude_env.sh` → `127.0.0.1:50990`)، هرمس (`darvaze` → `50990`، سه مدل Asari)، DSH (پروفایل‌ها با ۱۲۱۴). OpenCode دیگر در فهرستِ «هر چهار هارنس» برای ۱۲۱۴ نیست (OpenCode اصلاً پرووایدرِ دروازه‌ای ندارد؛ مدل‌هایش را از تنظیماتِ خودش می‌گیرد).
- **سنجش:** `chek_harness_ha` ۰ ایراد (چکِ OpenCode به‌روز شد: نبودِ دروازه در opencode.json را می‌سنجد؛ خرابکاریِ عمدی: افزودنِ `darvaze` با 50990 ⇒ ۲ قرمز، سپس بازگشت ⇒ ۰) · `test_darvaze_pishfarz` ۴۹/۴۹ · `curl -s 127.0.0.1:50990/local/models.json | grep -o '"id": "asari/[^"]*"' | wc -l` = ۳.

▪ باطل می‌شود اگر: حبیب بگوید «۱۲۱۴ توی فلان هارنس نیست» یا «اسمش باز نسخه ندارد» ⇐ `grep -c "1214" ~/.dsh/profiles/desktop/cordis.patch.yml ~/.dsh/profiles/headless/cordis.patch.yml ~/.hermes/config.yaml` باید برای هر فایل ≥۱ بدهد و `curl -s 127.0.0.1:50990/local/models.json | grep -o '"id": "asari/[^"]*"' | wc -l` عددِ ۳ · و اگر حبیب بگوید «چرا دروازه باز برگشت به OpenCode» ⇐ `grep -c "50990" ~/.config/opencode/opencode.json` باید ۰ باشد.

### Asari مستقیم در OpenCode، بدونِ دروازه (۱۴ دسامبر ۲۲:۵۶)

> حبیب ۲۲:۵۰: «چرا اساری دیگه تو لیست پرووایدر ها نیست؟» ← علت: پرووایدرِ Asari فقط از بلوکِ `provider.asari` در `opencode.json` می‌آمد و با حذفِ آن (۲۲:۴۲) از فهرست رفت؛ در تنظیماتِ Rune فقط کلید ذخیره شده بود (`credential` با `integrationID=asari` در `~/.local/share/opencode/opencode.db`، بدونِ تعریفِ پرووایدر). حبیب در پرسشِ گزینه‌ای انتخاب کرد: **«اساری مستقیم و بدون دروازه»**.

- `~/.config/opencode/opencode.json` (بکاپ: `opencode.json.bak-2026-12-14-before-asari-mostaghim`؛ مجوزِ فایل `600` چون کلیدِ API داخلش است): پرووایدرِ `asari` با `npm: @ai-sdk/openai-compatible` · `baseURL: https://api.asari.ai/api/v1/serving` (پروتکلِ OpenAI — هرگز به آداپتورِ Anthropic که باگِ round-trip داشت نمی‌رسد) · کلید از Keychain (`habib-claude-asari` / `default-vscode`) · سه مدل با شناسهٔ بدونِ پیشوند (`deepseek-v4.1-flash-1017` · `…-1017-flex` · `…-1214`) و نام‌های نسخه‌دار. بلوکِ `darvaze` برنگشت؛ دروازه از OpenCode بیرون است.
- **سنجشِ مستقیمِ API** (همان کلید، بدونِ دروازه): `POST https://api.asari.ai/api/v1/serving/chat/completions` با `deepseek-v4.1-flash-1214` ⇒ HTTP ۲۰۰ در ۰٫۶۳ ثانیه؛ `stream:true` ⇒ تکه‌های SSE با `chat.completion.chunk`؛ آزمونِ ابزار با `deepseek-v4.1-flash-1017` ⇒ `tool_calls` با نام و آرگومانِ درست.
- **چکِ `chek_harness_ha.py`** به‌روز شد: برای OpenCode هم نبودِ `darvaze`/`50990` و هم بودنِ `"asari"` + `api.asari.ai/api/v1/serving` را می‌سنجد. خرابکاریِ عمدی: برداشتنِ `asari` از `provider` ⇒ ۲ قرمز (`asari_mostaghim=False`)، بازگشت ⇒ ۰ ایراد.
- در Rune بعد از تغییرِ فایل، لاگ `config.updated`/«provider» را دیدم؛ اگر گروهِ Asari در فهرست نیامد، یک‌بار فهرستِ مدل‌ها را ببند و باز کن (یا Rune را نو کن).

▪ باطل می‌شود اگر: حبیب بگوید «اساری باز تو لیست OpenCode نیست» ⇐ `grep -c "api.asari.ai/api/v1/serving" ~/.config/opencode/opencode.json` باید ≥۱ بدهد و `grep -c "darvaze\|50990" ~/.config/opencode/opencode.json` باید ۰ باشد.