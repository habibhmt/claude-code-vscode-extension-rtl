# تعریف ۵۹ — دفترِ فایل‌های بیرونِ گیت

> حبیب ۹ دسامبر ۲۰۲۶ ۲۳:۲۶: «نه یه فایل تعریف جدا باید باشه که الان بگی اونا رو از سابقه دراوردی و ذکر کنی که از این به بعد باید توی این تعریف ثبت بشن».
> این دفتر مستقل است: **هر فایلی که بیرونِ گیت است و ایجنتی ویرایشش می‌کند، اینجا ثبت می‌شود.**
> نقشهٔ سیم‌کشیِ Asari در هارنس‌ها جای دیگری است: [تعریف ۵۸](58_tarif_asari_dar_harnessha_v1.md).

## ۱ · قانونِ ثبت (از این به بعد)

۱) **پیش از** هر ویرایشِ فایلِ بیرونِ گیت، یک بکاپِ نام‌دار کنارش: `<نام>.bak-YYYY-MM-DD` (یا دلیل‌دار: `.bak-pish-az-<کار>-<تاریخ>`).
۲) **بعد از** ویرایش، در جدولِ بخش ۳ یک ردیف اضافه یا به‌روز کن: مسیر، تاریخ، چه چیزی عوض شد، بکاپ.
۳) فایل‌های **درونِ گیت** اینجا نمی‌آیند؛ تاریخشان همان `git log` است.
۴) رونوشتِ چت‌ها (`~/.claude/projects/*`) دادهٔ خام‌اند، نه کانفیگ؛ ثبت نمی‌شوند.
۵) ثبت، **گزارش** است نه اجازه — پول، رمز و اقدامِ بیرونی همچنان با «بله»ی حبیب است.

## ۲ · این جدول از کجا درآمد

حبیب ۹ دسامبر ۲۳:۱۸: «دایره سرچت رو بزار روی کل چت‌ها و ترمینال … قبلاً چه فایل‌هایی بیرون از گیت ادیت شده که اونا رو هم تاریخچشون رو در بیاری».
استخراج در ۲۳:۲۶ از دیتابیسِ حافظهٔ همهٔ چت‌های حبیب (`/Users/habib/1-MY-WORK/205th-day-mother-of-all-agent/natije/hafeze_hame.db`، ۲۶۸٬۸۱۳ ردیف) — نه از حافظهٔ مدل و نه از «رممبر».
ویرایش‌های مستقیم با عبارتِ ثبت‌شدهٔ «ایجنت فایل را عوض کرد» شمرده شد؛ ویرایش‌های Bash (`sed -i`، `cat >`، `tee`، `cp`) در ستونِ «اضافه» آمده‌اند. دایرهٔ سرچ همان روز روی `hame` تنظیم شد.

## ۳ · دفتر

| فایل | ویرایشِ مستقیم | بازهٔ واقعی | چه چیزی عوض شده | بکاپِ موجود |
|---|---|---|---|---|
| `~/.claude/settings.json` | ۶ | 2025-10-06 .. 2026-12-08 | مجوزها، هوک‌ها، مدلِ پیش‌فرض، پلاگین‌ها | ۲۰+ فایل `settings.json.bak-*` |
| `~/.claude/CLAUDE.md` | ۱۰ | 2026-08-01 .. 2026-11-24 | دستورهای سراسری، مدل‌ها، قاعده‌های کار | `CLAUDE.md.bak-131726` |
| `~/.claude/claude_env.sh` | ۲ (+Bash) | 2026-11-16 .. 2026-12-09 | مسیر/مدلِ دروازه و کلیدِ OpenRouter | `claude_env.sh.bak-pish-az-harness-20261125` |
| `~/.claude/claude_terminal.zsh` | ۱۳ | 2026-11-04 .. 2026-11-26 | قفلِ Agent/Workflow در ترمینال، RTL | `bak-161644` · `bak-20261116-153448` |
| `~/.zshrc` | ۱ (+دو `cat >>` با Bash) | 2024-10-12 .. 2026-12-09 | PATH، تابعِ `codex`، تنظیم‌های پوسته | `zshrc.bak-2026-12-09` |
| `~/.dsh/.env` | ۲ | 2026-11-14 · 2026-12-09 | `OPENROUTER_API_KEY` (۱۴ نوامبر)، `ASARI_API_KEY` (۹ دسامبر) | ندارد — با `umask 077` ساخته شد |
| `~/.dsh/profiles/desktop/cordis.patch.yml` | ۱ (+۵ `cp` با Bash) | 2026-11-25 .. 2026-12-09 | پرووایدرِ دروازه (۲۵ نوامبر)، بلوکِ asari (۹ دسامبر) | ۱۰+ بکاپِ `*.bak-*` در همان پوشه |
| `~/.dsh/profiles/headless/cordis.patch.yml` | ۰ (با `cat >` در ۹ دسامبر) | 2026-12-09 | بلوکِ asari برای `dsh headless` | `cordis.patch.yml.bak-2026-12-09` |
| `~/.dsh/AGENTS.md` | ۵ | 2026-11-23 | سندِ مستقلِ DSH | `AGENTS.md.bak-porsesh-20261115` |
| `~/.hermes/config.yaml` | ۱ (+۳ `cp` با Bash) | 2026-11-25 .. 2026-12-09 | پرووایدرِ `darvaze`، مدلِ asari | سه بکاپِ `bak-pish-az-*` + `bak-2026-12-09` |
| `~/.hermes/provider_models_cache.json` | ۰ (بازنویسی با Python در ۹ دسامبر) | 2026-12-09 | لیستِ مدل‌های دروازه از ۴۰۰/۴۰۲ به ۴۱۷ (شاملِ asari) | `provider_models_cache.json.bak-2026-12-09` |
| `~/.hermes/provider_models_cache.json` | **خودکار** (`sync_harness_models.py`، ۱۰ دسامبر) | 2026-12-10 | فقط کلیدهای `127.0.0.1:50990`؛ `models` = شناسه‌های فهرستِ دروازه، `at` = زمان؛ فقط وقتی فرق دارد می‌نویسد | `provider_models_cache.json.bak-YYYYMMDD` (فقط در روزِ تغییر) |
| `~/Library/LaunchAgents/com.habib.darvaze-catalog.plist` | فایلِ نو (۱۰ دسامبر) | 2026-12-10 | jobِ ۶ساعتهٔ `refresh_catalog.sh`؛ `StartInterval 21600` · `RunAtLoad false` | — (در مخزن: `abzar/darvaze/com.habib.darvaze-catalog.plist`) |
| `~/.codex/config.toml` | ۳ | 2026-12-09 | `[model_providers.asari]` و `wire_api=responses` | `config.toml.bak-2026-12-09` |
| `~/.codex/asari.config.toml` | فایلِ نو | 2026-12-09 | پروفایلِ Asari + `web_search=disabled` | — (قبلاً نبود) |
| `~/.config/opencode/opencode.json` | ۵ (همه `cat >` با Bash) | 2026-11-25 .. 2026-12-09 | پرووایدرِ `darvaze`، بعد پرووایدرِ `asari` | `opencode.json.bak-2026-12-09` |
| `~/.local/bin/opencode` | ۳ | 2026-11-24 .. 2026-12-09 | مدلِ پیش‌فرض، `OPENCODE_MODEL`، شرطِ کلید | `opencode.bak-2026-12-09` |
| `~/.vscode/extensions/anthropic.claude-code-2.1.332/extension.js` | ۴۵ ارجاع/ویرایش | 2026-09-18 .. 2026-11-26 | پچِ منوی مدل و پیامِ پین (project216) | `extension.js.backup` (همان پوشه) |
| `~/.windsurf/extensions/anthropic.claude-code-2.1.332/extension.js` | همان پچ | 2026-11-26 | همان منو برای Windsurf | `extension.js.backup` |
| `~/.local/share/harness2/bin/launch` · `harness2-here` | ۱ هرکدام | 2026-11-18 | رَپرهای هارنس۲ | — |
| `~/.claude/skills/**` (browser، hafeze، workflow-rayegan، …) | ده‌ها فایل | 2026-08-04 .. 2026-12-08 | اسکیل‌های سراسریِ ایجنت | بکاپِ نام‌دار ندارد؛ نسخه در حافظه/چت |
| `~/.claude/plugins-local/remember-habib/**` | ۷+ | 2026-09-22 .. 2026-11-23 | پلاگینِ Remember (پچ‌های فارسی، هوک‌ها) | بکاپِ نام‌دار پیدا نشد |
| `~/.claude.json` | ۱۰۱ ارجاع | 2026-08-01 .. 2026-12-03 | MCP، مدلِ پیش‌فرض، پروژه‌ها | `bak-20261122-075649` و چند `bak-*-20261122-*` |
| بقیهٔ فایل‌های خانه (در کلِ جست‌وجو **۳۹** فایل با ویرایشِ مستقیم بود) | هر کدام ۱–۲ | 2026-08-15 .. 2026-12-08 | `~/.remember/config.json` · `.remember/my-handoff-hook.sh` · `.claude/agents/{Explore,log-reader}.md` · پلن‌های `.claude/plans/*` · `skills/synced/*` · هوک‌های `plugins-local/remember-habib/scripts/*` · `claude_abzar_kam.sh` | بیشترشان بکاپِ نام‌دار ندارند |
| `~/Library/LaunchAgents/*.plist` | چند مورد | 2026-04-29 .. 2026-12-07 | سرویس‌های launchd (دروازه، نگهبان، تونل) | بکاپِ `*.bak*` پیدا نشد — فایلِ plist خودش در همان جا |
| `~/.ssh/config` | ۷ ارجاع (بیشتر خواندن) | 2026-10-16 .. 2026-11-30 | میزبانِ مک‌بوک | ندارد |
| `~/Applications/ClaudeUsage.app` | بازسازیِ کامل با `apps/claude-usage/swift/build.sh` | 2026-12-10 ۱۶:۰۵ | نصب از `/Applications` به `~/Applications` منتقل شد (قیدِ اجرای macOS فقط در `/Applications` اولین spawnِ باینریِ تازه را می‌کشت) | — (هر بار از منبع بازسازی می‌شود) |
| `~/Library/LaunchAgents/com.habib.ClaudeUsage.plist` | ویرایشِ مسیر با PlistBuddy | 2026-12-10 ۱۶:۰۵ | `ProgramArguments[0]` از `/Applications/...` به `~/Applications/...` | `com.habib.ClaudeUsage.plist.bak-2026-12-10` |
| `@anthropic-ai/claude-code` (نصبِ npmِ سراسری در `/opt/homebrew`) | `npm install -g …@2.1.339` | 2026-12-10 ۱۵:۵۵ | هم‌ترازی با نسخهٔ فعالِ `~/.local/bin/claude` (۲٫۱٫۳۳۹)؛ قبلاً ۲٫۱٫۳۳۲ بود و با PATHِ homebrew-اول، آزمونِ لانچر را قرمز می‌کرد | — (بازنصب با npm برمی‌گردد) |

| `~/.config/opencode/opencode.json` | ۱ | 2026-12-12 | مدلِ `asari/deepseek-v4.1-flash-1017-flex` کنارِ مدلِ پایه در بلوکِ asari | `opencode.json.bak-2026-12-12` |
| `~/.dsh/profiles/desktop/cordis.patch.yml` | ۱ | 2026-12-12 | همان مدلِ فلکس در `models` ِ بلوکِ asari | `cordis.patch.yml.bak-2026-12-12` |
| `~/.dsh/profiles/headless/cordis.patch.yml` | ۱ | 2026-12-12 | همان تغییر در پروفایلِ headless | `cordis.patch.yml.bak-2026-12-12` |
| `~/.hermes/config.yaml` | ۱ | 2026-12-12 | کلیدِ `asari/deepseek-v4.1-flash-1017-flex` زیرِ `providers.darvaze.models` | `config.yaml.bak-2026-12-12` |
| `~/.codex/asari-flex.config.toml` | فایلِ نو | 2026-12-12 | پروفایلِ `asari-flex` (`codex --profile asari-flex`) با همان کلیدِ Keychain | — (فایلِ نو) |
| `~/.claude.json` (کشِ `additionalModelOptionsCache`) | خودکار | 2026-12-12 | بازنویسی با ۴۱۳ مدل؛ ردیفِ فلکسِ Asari هم آمد | `<file>.bak-picker-*` (خودکارِ `opencode_picker.py`) |

| `~/.config/opencode/opencode.json` | ۱ | 2026-12-14 | سه مدلِ Asari با نامِ نسخه‌دار (`… 1017 · Asari` · `… 1017 Flex · Asari` · `… 1214 · Asari`) | `opencode.json.bak-2026-12-14` |
| `~/.config/opencode/opencode.json` | ۱ (برگرداندن) | 2026-12-14 ۲۲:۱۴ | برگرداندن به نسخهٔ قبل از تغییرِ من (حبیب ۲۲:۱۰: «اون تغییراتی که دادی رو برای اوپن کد بردار خودم اساری رو به عنوان پرووایدر اضافه کردم تووی تنظیمات»); نسخهٔ تغییرکرده در `opencode.json.bak-2026-12-14-before-revert` | `opencode.json.bak-2026-12-14` |
| `~/.config/opencode/opencode.json` | ۱ (حذفِ بلوک‌ها) | 2026-12-14 ۲۲:۴۲ | حذفِ بلوک‌های `provider.darvaze` و `provider.asari` (هر دو روی `127.0.0.1:50990/v1`) به دستورِ حبیب «کلا این دروازه کیری رو حذفش کن» ← گزینهٔ «فقط از OpenCode»؛ `provider` الان `{}` و ۲۴ سرورِ MCP دست‌نخورده؛ دروازه برای کلود کد و هرمس روشن ماند | `opencode.json.bak-2026-12-14-before-hazf-darvaze` |
| `~/.config/opencode/opencode.json` | ۱ (افزودنِ asariِ مستقیم) | 2026-12-14 ۲۲:۵۶ | به انتخابِ حبیب «اساری مستقیم و بدون دروازه»: بلوکِ `provider.asari` با `@ai-sdk/openai-compatible` و `baseURL: https://api.asari.ai/api/v1/serving` و سه مدل (`deepseek-v4.1-flash-1017` · `…-1017-flex` · `…-1214`)؛ کلیدِ API از Keychain داخلِ `options.apiKey` (فایل `600`، در گزارش چاپ نشد) | `opencode.json.bak-2026-12-14-before-asari-mostaghim` |
| `~/.dsh/profiles/desktop/cordis.patch.yml` | ۱ | 2026-12-14 | همان سه مدل در بلوکِ `asari` | `cordis.patch.yml.bak-2026-12-14` |
| `~/.dsh/profiles/headless/cordis.patch.yml` | ۱ | 2026-12-14 | همان سه مدل | `cordis.patch.yml.bak-2026-12-14` |
| `~/.hermes/config.yaml` | ۱ | 2026-12-14 | کلیدِ `asari/deepseek-v4.1-flash-1214` زیرِ `providers.darvaze.models` | `config.yaml.bak-2026-12-14` |
| `~/.codex/asari-1214.config.toml` | فایلِ نو | 2026-12-14 | پروفایلِ `asari-1214` (`codex --profile asari-1214`) با مدلِ `deepseek-v4.1-flash-1214` و `web_search=disabled` | — (فایلِ نو) |
| `~/.hermes/provider_models_cache.json` | خودکار (`sync_harness_models.py`) | 2026-12-14 | فهرستِ ۴۱۷ شناسه با سه ردیفِ Asari؛ + نوتیفِ مک برای `asari/deepseek-v4.1-flash-1214` | `provider_models_cache.json.bak-20261214` |
| `~/.claude.json` (کشِ `additionalModelOptionsCache`) | خودکار (`opencode_picker.py`) | 2026-12-14 | بازنویسی با ۴۱۷ مدل؛ سه ردیفِ Asari با نامِ نسخه‌دار | `<file>.bak-picker-*` (خودکار) |
## ۴ · محدودیت‌ها

| محدودیت | معنی |
|---|---|
| چت‌های Codex در حافظه نیستند | تاریخچهٔ آن‌ها از این منبع درنمی‌آید |
| چت‌های اپ‌ها دو بار در روز تازه می‌شوند (۰۳:۰۰ و ۱۸:۰۰) | ردیف‌های چند ساعتِ اخیر فقط با کلمهٔ دقیق پیدا می‌شوند |
| عددِ «ویرایشِ مستقیم» فقط ابزارِ فایل را می‌شمارد | ویرایش‌های Bash جدا شمرده شده‌اند، ولی ممکن است بیشتر باشند |

▪ باطل می‌شود اگر: حبیب بگوید «فایلِ بیرونِ گیتی ویرایش شد و در دفتر نیست» ⇐ همان جست‌وجو با عبارتِ ثبت‌شده:
```
sqlite3 /Users/habib/1-MY-WORK/205th-day-mother-of-all-agent/natije/hafeze_hame.db \
 "select count(*) from items where kind='kar_agent' and instr(text,'ایجنت فایل را عوض کرد')>0 and instr(text,'<مسیرِ فایل>')>0"
```
▪ باطل می‌شود اگر: حبیب بگوید «بی‌بکاپ ویرایش شد» ⇐ `ls <فایل>.bak-*` باید حداقل یک نسخه بدهد، و برای فایل‌های امروز `ls ~/.dsh/profiles/*/cordis.patch.yml.bak-2026-12-09 ~/.codex/config.toml.bak-2026-12-09 ~/.zshrc.bak-2026-12-09`.
