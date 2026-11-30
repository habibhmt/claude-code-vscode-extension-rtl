# همهٔ پرومپت‌های من — نسخهٔ کامل (2026-11-28)

این پوشه، **متنِ بیت‌به‌بیتِ همان پرومپتی** است که همین حالا در این نشست به مدل می‌رود؛ نه بازنویسی، نه خلاصه.

| قلم | مقدار |
|---|---:|
| کلِ پرومپتِ سیستمی | **20,676 کاراکتر** ≈ 5,170 توکن |
| تعداد لایه | 14 |
| شِمای ابزارها (`tools`) | 19 ابزار — 38,707 بایت JSON |
| نشستِ مرجع | `local-9810233a…001f346e90` — cwd `/Users/habib/1-MY-WORK/136th-day-fix-rtl-claude` |
| مدل / سرویس | `deepseek/deepseek-v4.1-flash-1017` / `custom` (سطح: desktop، منبع: gui) |
| محلِ ذخیره در Hermes | `~/.hermes/state.db` → جدولِ `system_prompts`، هشِ `6ac312f013e40747742ee2e660d92bd3a7b7b29dddf8bcb563afecc5f4894f29` |

## فایل‌های این پوشه

| فایل | چیست |
|---|---|
| [`01_system_prompt_kamel.txt`](01_system_prompt_kamel.txt) | پرومپتِ سیستمی، کامل و دست‌نخورده (20,676 کاراکتر) |
| [`05_laye_bandi.md`](05_laye_bandi.md) | همان متن، بریده‌شده به ۱۴ لایه با ارجاعِ منبع |
| `laye_ha/` | ۱۴ فایلِ لایه، هر کدام مستقل و قابل‌خواندن |
| [`02_abzar_tools.json`](02_abzar_tools.json) | شِماهای کاملِ ۱۹ ابزار (این‌ها هم بخشی از پرومپت‌اند) |
| [`04_context_project.md`](04_context_project.md) | AGENTS.md و CLAUDE.md پروژه عیناً، با توضیحِ اینکه چرا وارد پرومپت نشدند |

## لایه‌ها

| # | لایه | کاراکتر | منبع در کد/دیسک | درونمایه | متن |
|---:|---|---:|---|---|---|
| 0 | هویت پایه (SOUL.md) | 1,065 | `/Users/habib/.hermes/SOUL.md` + `agent/prompt_builder.py:160` `DEFAULT_AGENT_IDENTITY` | متنِ آغازینِ شخصیت: مستقیم‌بودن، بی‌فیلر، عمقِ به‌اندازهٔ پرسش | [متن](laye_ha/00_hoviyat_SOUL.txt) |
| 1 | Finishing the job | 771 | `agent/prompt_builder.py:383` `TASK_COMPLETION_GUIDANCE` | «کار تمام‌شده» = خروجیِ واقعیِ ابزار، نه توصیفِ آن | [متن](laye_ha/01_payan_kar.txt) |
| 2 | Parallel tool calls | 1,746 | `agent/prompt_builder.py:411` `PARALLEL_TOOL_CALL_GUIDANCE` | کدام فراخوانی‌ها هم‌زمان، کدام‌ها سریالی | [متن](laye_ha/02_darkhast_movazi.txt) |
| 3 | Mid-turn user steering | 773 | `agent/prompt_builder.py:595` `STEER_CHANNEL_NOTE` | قاعدهٔ پیامِ میان‌کار و مرزِ OUT-OF-BAND | [متن](laye_ha/03_hedayat_miane_kar.txt) |
| 4 | Tool-use enforcement | 826 | `agent/prompt_builder.py:344` `TOOL_USE_ENFORCEMENT_GUIDANCE` | ممنوعیتِ جواب از حافظه برای ریاضی/تاریخ/فایل/وضعیتِ سیستم | [متن](laye_ha/04_ijbar_abzar.txt) |
| 5 | Execution discipline | 3,954 | `agent/prompt_builder.py:376` `EXECUTION_GUIDANCE_MODELS` | تداومِ ابزار، تأییدِ پیش‌نیاز، اعتبارسنجیِ ادعا، حفظِ مقادیرِ تحت‌اللفظی | [متن](laye_ha/05_entezam_ejra.txt) |
| 6 | دستورِ عاملِ کدنویس | 2,832 | `agent/coding_context.py:85` | گردآوریِ زمینه پیش از ویرایش، ویرایش با ابزار نه چت، تست/بیلد قبل از ادعا | [متن](laye_ha/06_dastur_coding.txt) |
| 7 | Project Context | 2,222 | `agent/prompt_builder.py:1770-1803` | AGENTS/CLAUDE + snapshot گیت — **AGENTS.md بلاک شده** | [متن](laye_ha/07_zamine_proje.txt) |
| 8 | فهرست مهارت‌ها | 2,871 | `~/.hermes/skills` (+`optional-skills`)، رندر در هر نشست | ۲۴ مهارت با نام و توضیح | [متن](laye_ha/08_fehrset_skill.txt) |
| 9 | MEMORY | 1,330 | `/Users/habib/.hermes/memories/MEMORY.md` | ۵۳٪ پُر — 1,179 از 2,200 کاراکتر | [متن](laye_ha/09_hafez_man.txt) |
| 10 | USER PROFILE | 1,438 | `/Users/habib/.hermes/memories/USER.md` | ۹۶٪ پُر — 1,332 از 1,375 کاراکتر | [متن](laye_ha/10_profile_karbar.txt) |
| 11 | خطِ پروفایلِ فعال | 323 | `agent/system_prompt.py` | جداسازیِ پروفایل‌ها (`default`) | [متن](laye_ha/11_profile_faal.txt) |
| 12 | Conversation started | 144 | `agent/system_prompt.py` | زمان، مدل، سرویس‌دهنده، پلتفرم | [متن](laye_ha/12_zaman_shoru.txt) |
| 13 | محیطِ اجرا | 381 | `agent/system_prompt.py` (env block) | میزبان، home، cwd، پوشهٔ scratch | [متن](laye_ha/13_mohit_ejra.txt) |

جمعِ ستون: 20,676 کاراکتر.

## چطور ساخته می‌شود

`agent/system_prompt.py` سه لایه را با `\n\n` به هم می‌چسباند و **یک‌بار در شروعِ نشست** می‌سازد تا کرِ پیشوندیِ سرویس‌دهنده گرم بماند (فقط فشرده‌سازیِ متن باعث بازسازی می‌شود):

| لایهٔ درونی | محتوا |
|---|---|
| `stable` | هویت (SOUL.md)، راهنماها، اشاره‌های محیط، دستورِ کدنویس، اشاره‌های پلتفرم |
| `context` | snapshot ورک‌اسپیس، پیامِ سیستمیِ فراخوان، فایل‌های زمینه (AGENTS/CLAUDE) |
| `volatile` | فهرست مهارت‌ها، MEMORY، USER.md، حافظهٔ بیرونی، خطِ زمان |

## دو ایرادِ واقعی که در این بازبینی درآمد

| # | ایراد | شاهد | اثر |
|---:|---|---|---|
| ۱ | **AGENTS.md هرگز بارگذاری نمی‌شود** — اسکنرِ تزریق، `U+200C` (نیم‌فاصله) را «یونیکدِ نامرئی» می‌شمارد و فایل را بلاک می‌کند | `tools/threat_patterns.py:157-160` (`\u200c` داخلِ `INVISIBLE_CHARS`) + `agent/prompt_builder.py:84-110` (بلاک، نه هشدار) | AGENTS.md این پروژه ۴ نیم‌فاصله دارد → کلِ فایل بلاک؛ همین‌طور SOUL.md اگر نیم‌فاصله داشت |
| ۲ | **CLAUDE.md حتی خوانده نمی‌شود** — قانونِ «اولین‌یافته برنده»: `.hermes.md` → AGENTS.md → CLAUDE.md → .cursorrules | `agent/prompt_builder.py:1795` (`A or B or C`) | 5,320 کاراکتر قاعدهٔ پروژه (۵۴ نیم‌فاصله) هیچ‌وقت به مدل نمی‌رسد؛ حتی اگر AGENTS.md نبود، CLAUDE.md هم با همان دلیلِ #۱ بلاک می‌شد |

نتیجه: **هیچ فایلِ زمینهٔ فارسی نمی‌تواند وارد پرومپت شود** تا وقتی این دو حل شود.

### راهِ حل

| راه | چطور | هزینه |
|---|---|---|
| **الف) اصلاحِ اسکنر (درست)** | در `threat_patterns.py`، `U+200C`/`U+200D` وقتی بین دو حرفِ عربی/فارسی نشسته باشند استثنا شوند (نیم‌فاصله کاربردِ مشروعِ فارسی است) | پچِ ~۱۵ خطی + تست؛ با هر آپدیتِ Hermes باید دوباره بررسی شود |
| **ب) فایلِ راهنما (سریع، امروز)** | AGENTS.md به یک خطِ انگلیسیِ بدونِ نیم‌فاصله تبدیل شود: «Read CLAUDE.md in the repo root first» — من با `read_file` می‌خوانمش | ۲ دقیقه؛ ولی قاعده غیرمستقیم می‌شود |
| **ج) انگلیسی‌نویسیِ قواعد** | قواعد در AGENTS.md انگلیسیِ خالص (بدونِ نیم‌فاصله) | متنِ فارسیِ دوزبانه از دست می‌رود |

## نکتهٔ دیگر: حافظه‌ها

| حافظه | مصرف | معنا |
|---|---:|---|
| USER PROFILE | ۹۶٪ (1,332/1,375) | هر افزودنِ تازه جای حذف‌کردن می‌خواهد |
| MEMORY | ۵۳٪ (1,179/2,200) | جا هست، ولی محدود |

---
منبع: `~/.hermes/state.db` → `system_prompts` (هشِ `6ac312f0…f4894f29`)؛ ابزارها از `~/.hermes/sessions/request_dump_local-7bdc7f1b…_20261128_100724_821626.json` (همان مجموعهٔ ۱۹ ابزارِ این نشست).
