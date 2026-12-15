# واژه‌نامهٔ تابلو — آدرسِ هر متغیر در کد

حبیب ۲۳ نوامبر ۲۰۲۶ ۱۵:۴۸: «اگه راه اصولیش اینه انجام بدید» — آدرس‌ها از `jaye` ِ شناسنامه به این فایل آمدند، **بدونِ دست‌زدن به کد** (الگوی ۹۱).

| | |
|---|---|
| **آدرسِ تعریف** | `136th-day-fix-rtl-claude · Doc/vazhename_takhte.md` |
| **آدرسِ کد** | خواننده: `build-glossary.py` (تابعِ `locations`) ⇒ فیلدِ `loc` در همان JSON که کارتِ هاور می‌خواند |
| **آدرسِ داده** | منبع: `Doc/shenasname_motaghayerha.toml` (فیلدِ `jaye`) |

**قالب:** هر خطی که `☑` دارد خوانده می‌شود؛ بعد از `☑` اسمِ متغیر و بعد آدرس‌ها داخلِ بک‌تیک، با `؛` جدا. مسیرها **نسبت به ریشهٔ پروژه**‌اند و کارت خودش ریشه را جلویشان می‌گذارد.

**چرا این فایل جداست:** `jaye` در شناسنامه هم می‌ماند (منبعِ ساخت)، ولی کارت آن را نمی‌خواند؛ این فایل شکلِ استانداردِ ۹۱ را دارد. **دستی عوض نکن** — با `python3 Doc/abzar/jadval_motaghayer.py` ساخته می‌شود.

**مسیرها:** فایل‌های داخلِ مخزن نسبت به ریشه‌اند؛ فایل‌های بیرونِ مخزن (اپِ مصرف) **مطلق** نوشته می‌شوند، چون کارت مسیرِ مطلق را خودش می‌شناسد (کامیتِ `49a2385`).

| متغیر | یعنی | فایل:خط |
|---|---|---|
| `model_do_jomle_va_hads` | کجا: مودِ حدس · چیه: مدلی که «دو جمله» و حدسِ پشتیبان (وقتی fork نمی‌شود) با آن ساخته می‌شود · مثال: sonnet | ☑ model_do_jomle_va_hads: `mods/hads/hooks/register.js:7` |
| `hads_har_chand_javab` | کجا: آخرِ هر جواب · چیه: حدس و روند و نکرده و خودکار و کرون هر چند جواب یک بار ساخته شوند · مثال: هر 3 جواب یک fork | ☑ hads_har_chand_javab: `mods/hads/hooks/register.js:9` |
| `tedad_javab_har_chat` | چند جواب در هر چت دیده شده، از بالا آمدنِ همین پروسه؛ برای «هر چند جواب یک بار» | ☑ tedad_javab_har_chat: `mods/hads/hooks/register.js:11` |
| `hads_akhar` | آخرین حدس‌هایی که کادر نشان می‌دهد | ☑ hads_akhar: `mods/hads/hooks/register.js:14` |
| `nakarde_akhar` | آخرین «نکرده»‌ها (خواسته‌های حبیب که هنوز انجام نشده)، برای کادر | ☑ nakarde_akhar: `mods/hads/hooks/register.js:26` |
| `nakarde_ba_sanad_akhar` | «نکرده»‌هایی که سندشان (فایل یا commit) نشان داد انجام شده؛ در یک خطِ کوچک شمرده می‌شوند | ☑ nakarde_ba_sanad_akhar: `mods/hads/hooks/register.js:29` |
| `nakarde_ba_sanad_baz` | خطِ «با سند کنار رفت» باز است یا بسته | ☑ nakarde_ba_sanad_baz: `mods/hads/hooks/register.js:30` |
| `khodkar_akhar` | آخرین «خودکار»ها: کاری که ایجنت خودش با ابزارش می‌تواند بکند به‌جای پرسیدن از حبیب | ☑ khodkar_akhar: `mods/hads/hooks/register.js:34` |
| `cron_akhar` | آخرین «کرون‌جاب»‌ها: کارهای تکراری که حبیب گفت و به اجرای خودکار سرِ وقت می‌خورند | ☑ cron_akhar: `mods/hads/hooks/register.js:35` |
| `hads_baraye_chat` | حدس‌ها مالِ کدام چت‌اند؛ بعد از /clear (چتِ تازه) نشان داده نمی‌شوند | ☑ hads_baraye_chat: `mods/hads/hooks/register.js:37` |
| `do_jomle_fasele_ms` | کجا: وسطِ کار، بعد از هر ابزار · چیه: کمترین فاصلهٔ دو «دو جمله» · مثال: هر 60000 میلی‌ثانیه حداکثر یکی | ☑ do_jomle_fasele_ms: `mods/hads/hooks/register.js:41` |
| `had_fork_context_token` | کجا: آخرِ جواب · چیه: اگر چت از این بزرگ‌تر باشد fork گران است و Sonnet روی پیام‌های آخر کار می‌کند · مثال: بیش از 400000 توکن | ☑ had_fork_context_token: `mods/hads/hooks/register.js:43` |
| `cache_sard_ms` | کجا: «پرسش» · چیه: بیکاریِ بیش از این یعنی کشِ چت احتمالاً سرد شده و «پرسش» اول هشدار می‌دهد (کشِ یک‌ساعته) | ☑ cache_sard_ms: `mods/hads/hooks/register.js:45` |
| `cache_sard_5m_ms` | همان، وقتی کشِ چت پنج‌دقیقه‌ای است | ☑ cache_sard_5m_ms: `mods/hads/hooks/register.js:46` |
| `cache_sard_bad_az_ms` | کدام یک از دو بالایی الان به کار می‌رود (بسته به کشِ چت) | ☑ cache_sard_bad_az_ms: `mods/hads/hooks/register.js:47` |
| `prompt_system_do_jomle` | دستورِ Sonnet برای «دو جمله»: دو جملهٔ ساده که ایجنت الان چه می‌کند و منتظرِ چیست، با واژه‌نامهٔ حبیب | ☑ prompt_system_do_jomle: `mods/hads/hooks/register.js:48` |
| `do_jomle_akhar` | آخرین «دو جمله» و چتش | ☑ do_jomle_akhar: `mods/hads/hooks/register.js:53` |
| `do_jomle_dar_kar` | یک «دو جمله» در راه است | ☑ do_jomle_dar_kar: `mods/hads/hooks/register.js:54` |
| `do_jomle_dobare` | وقتی یکی در راه بود، یکی دیگر خواسته شد؛ بعدش ساخته می‌شود | ☑ do_jomle_dobare: `mods/hads/hooks/register.js:55` |
| `zaman_do_jomle_akhar` | ساعتِ آخرین «دو جمله»، برای فاصلهٔ 60000 | ☑ zaman_do_jomle_akhar: `mods/hads/hooks/register.js:56` |
| `zaman_akhar_javab` | ساعتِ آخرین پایانِ جواب؛ پایانِ جواب بر «دو جمله»ٔ وسطِ کار که دیرتر رسید می‌چربد | ☑ zaman_akhar_javab: `mods/hads/hooks/register.js:58` |
| `akhar_javab_dar_kar` | کارِ آخرِ جواب در راه است | ☑ akhar_javab_dar_kar: `mods/hads/hooks/register.js:59` |
| `akhar_javab_dobare` | جوابی وسطِ کارِ قبلی تمام شد؛ بعدش انجام می‌شود، گم نمی‌شود | ☑ akhar_javab_dobare: `mods/hads/hooks/register.js:61` |
| `zaman_akharin_kar` | آخرین باری که خودِ چت با مدل حرف زد؛ سنِ کش | ☑ zaman_akharin_kar: `mods/hads/hooks/register.js:63` |
| `cache_sard_shod` | Claude Code خودش بعد از resume گفت کش رفته | ☑ cache_sard_shod: `mods/hads/hooks/register.js:65` |
| `porsesh_montazer` | «پرسش»ی که پیش از آماده بودنِ fork آمد؛ آخرِ جوابِ بعدی خودش پرسیده می‌شود | ☑ porsesh_montazer: `mods/hads/hooks/register.js:68` |
| `javab_porsesh` | جوابِ آخرین «پرسش» (fork با کشِ گرم)؛ هرگز به چت نمی‌رود | ☑ javab_porsesh: `mods/hads/hooks/register.js:70` |
| `matn_porsesh` | متنی که حبیب در جعبهٔ «پرسش» نوشته | ☑ matn_porsesh: `mods/hads/hooks/register.js:71` |
| `prompt_ha` | پرومپت‌های ذخیره‌شدهٔ «پرسش» (همهٔ چت‌ها یکی، در فایل) | ☑ prompt_ha: `mods/hads/hooks/register.js:76` |
| `prompt_entekhab_har_chat` | کدام پرومپت در هر چت روشن است | ☑ prompt_entekhab_har_chat: `mods/hads/hooks/register.js:77` |
| `prompt_virayesh` | پرومپتی که الان با ✎ در حالِ ویرایش است | ☑ prompt_virayesh: `mods/hads/hooks/register.js:78` |
| `system_reminder_regex` | الگوی بخش‌های system-reminder که از متنِ پیام‌ها کنار گذاشته می‌شوند | ☑ system_reminder_regex: `mods/hads/hooks/register.js:93` |
| `matn_bi_harfe_habib` | وقتی نوبت با پیامِ خودِ حبیب شروع نشده (کار، چتِ دیگر، Continue)، به‌جای «خواستهٔ حبیب» این می‌آید | ☑ matn_bi_harfe_habib: `mods/hads/hooks/register.js:98` |
| `prompt_fork_do_jomle` | تکهٔ دستورِ fork برای «دو جمله»؛ فقط بخش‌های روشن خواسته می‌شوند | ☑ prompt_fork_do_jomle: `mods/hads/hooks/register.js:133` |
| `prompt_fork_hads` | تکهٔ دستورِ fork برای حدس | ☑ prompt_fork_hads: `mods/hads/hooks/register.js:134` |
| `abzar_ha_ye_claude_code` | فهرستِ کاملِ ابزارهای ایجنت در Claude Code، برای «خودکار» (از سندِ رسمی) | ☑ abzar_ha_ye_claude_code: `mods/hads/hooks/register.js:165` |
| `prompt_fork_khodkar` | تکهٔ دستورِ fork برای «خودکار» | ☑ prompt_fork_khodkar: `mods/hads/hooks/register.js:200` |
| `prompt_fork_cron` | تکهٔ دستورِ fork برای «کرون‌جاب» | ☑ prompt_fork_cron: `mods/hads/hooks/register.js:236` |
| `ghaede_cron` | قاعده‌های «کرون‌جاب» در دستورِ fork | ☑ ghaede_cron: `mods/hads/hooks/register.js:237` |
| `had_kamtarin_harf_sanad` | کجا: سندِ «نکرده» · چیه: متنِ سند کوتاه‌تر از این چک حساب نمی‌شود · مثال: کمتر از 8 حرف | ☑ had_kamtarin_harf_sanad: `mods/hads/hooks/register.js:262` |
| `nakarde_anjam_har_chat` | «نکرده»‌هایی که حبیب در هر چت خودش «✓ انجام شد» زد | ☑ nakarde_anjam_har_chat: `mods/hads/hooks/register.js:423` |
| `had_ghablia_tedad` | کجا: «قبلی‌ها» · چیه: چند «دو جمله»ٔ قبلی نگه داشته و نشان داده شود · مثال: 50 تای آخر | ☑ had_ghablia_tedad: `mods/hads/hooks/register.js:466` |
| `do_jomle_akhar_dar_daftar` | آخرین «دو جمله» که در دفتر نوشته شد، برای هر چت (یک پروسه چند چت می‌تواند داشته باشد) | ☑ do_jomle_akhar_dar_daftar: `mods/hads/hooks/register.js:498` |
| `hads_zade_shode` | حدس‌هایی که در کادرِ نوشتن گذاشته شدند، تا با Enter معلوم شود کدام رفت | ☑ hads_zade_shode: `mods/hads/hooks/register.js:500` |
| `do_jomle_ha_ye_nobat` | همهٔ «دو جمله»‌های نوبتِ در جریان، برای جمع‌بندیِ آخرِ جواب | ☑ do_jomle_ha_ye_nobat: `mods/hads/hooks/register.js:503` |
| `mah_miladi` | اسمِ کوتاهِ ماه‌های میلادی، مثلِ تاریخ‌نویسیِ حبیب («۲۴ اکت ۱۸:۵۷») | ☑ mah_miladi: `mods/hads/hooks/register.js:515` |
| `mah_shamsi` | اسمِ ماه‌های شمسی برای تاریخِ خطِ هوک‌ها (در مود و در وصلهٔ میزبان، دو جا) | ☑ mah_shamsi: `mods/hads/hooks/register.js:527`؛ `claude-host-hook.js:1011` |
| `had_do_jomle_harf` | کجا: «دو جمله» · چیه: بیشترین حرف · مثال: بلندتر از 300 حرف با … کوتاه می‌شود | ☑ had_do_jomle_harf: `mods/hads/hooks/register.js:547` |
| `had_tamas_riz` | کجا: حالتِ بزرگِ جدولِ «تماس‌ها» · چیه: چند تماسِ آخر ریز به ریز · مثال: 300 تای آخر | ☑ had_tamas_riz: `mods/hads/hooks/register.js:582` |
| `neshane_amar` | نشانهٔ اولِ خطِ پنهانی که دادهٔ جدولِ «تماس‌ها» را به صفحه می‌برد | ☑ neshane_amar: `mods/hads/hooks/register.js:583` |
| `amar_cache` | دادهٔ جدولِ «تماس‌ها» که چند ثانیه نگه داشته می‌شود تا هر رسمِ کادر فایل را دوباره نخواند | ☑ amar_cache: `mods/hads/hooks/register.js:584` |
| `had_kamtarin_do_jomle_jambandi` | کجا: آخرِ جواب · چیه: با کمتر از این «دو جمله» در نوبت جمع‌بندی ساخته نمی‌شود · مثال: 1 | ☑ had_kamtarin_do_jomle_jambandi: `mods/hads/hooks/register.js:814` |
| `abzar_ha_ye_nobat` | ابزارهایی که در نوبتِ در جریان صدا زده شدند | ☑ abzar_ha_ye_nobat: `mods/hads/hooks/register.js:816` |
| `khaste_habib_nobat` | پیامِ خودِ حبیب که نوبت را شروع کرد | ☑ khaste_habib_nobat: `mods/hads/hooks/register.js:818` |
| `khodkar_ferestade_har_chat` | «خودکار»ها و «نکرده»‌هایی که به چت فرستاده شدند، با شمارِ هر کار | ☑ khodkar_ferestade_har_chat: `mods/hads/hooks/register.js:1125` |
| `baraye_ferestadan_har_chat` | «خودکار»هایی که در صفِ فرستادن به چت‌اند | ☑ baraye_ferestadan_har_chat: `mods/hads/hooks/register.js:1126` |
| `had_ferestadan_kar` | کجا: «خودکار» · چیه: یک کار چند بار به چت برود؛ بارِ آخر با درخواستِ کمک از حبیب، بعدش دیگر نه · مثال: 3 بار | ☑ had_ferestadan_kar: `mods/hads/hooks/register.js:1143` |
| `matn_bar_sevom` | متنی که بارِ آخرِ فرستادنِ یک کار اضافه می‌شود: «اول به زبانِ ساده به حبیب توضیح بده و کمک بخواه» | ☑ matn_bar_sevom: `mods/hads/hooks/register.js:1144` |
| `matn_porsesh_montazer` | پیامِ کادر وقتی «پرسش» باید تا جوابِ بعدی صبر کند | ☑ matn_porsesh_montazer: `mods/hads/hooks/register.js:1318` |
| `matn_dalil_bi_javab` | دلیلِ ساده‌ای که کادر وقتی fork جواب نداد نشان می‌دهد | ☑ matn_dalil_bi_javab: `mods/hads/hooks/register.js:1319` |
| `had_harf_dokme_prompt` | کجا: دکمه‌های پرومپتِ «پرسش» · چیه: بیشترین حرفِ روی دکمه · مثال: بلندتر از 18 حرف با … | ☑ had_harf_dokme_prompt: `mods/hads/hooks/register.js:1337` |
| `bakhsh_ha` | بخش‌های کادرِ حدس و اسمِ فارسیِ هر کدام (تیک‌ها) | ☑ bakhsh_ha: `mods/hads/hooks/register.js:1426` |
| `esm_bakhsh` | همان، به شکلِ جدولِ اسم ⇐ واژه | ☑ esm_bakhsh: `mods/hads/hooks/register.js:1429` |
| `dayere_ha` | دایره‌های سرچِ حافظه: همین چت، همین پروژه، همهٔ پروژه‌ها | ☑ dayere_ha: `mods/hads/hooks/register.js:1434` |
| `esm_dayere` | اسمِ فارسیِ هر دایره | ☑ esm_dayere: `mods/hads/hooks/register.js:1435` |
| `dayere_har_chat` | دایرهٔ سرچِ حافظه برای هر چت | ☑ dayere_har_chat: `mods/hads/hooks/register.js:1438` |
| `akharin_zakhire` | آخرین وضعی که برای هر چت در فایل نوشته شد (حدس‌ها، نکرده‌ها …)، برای برگرداندن بعد از ریلود | ☑ akharin_zakhire: `mods/hads/hooks/register.js:1477` |
| `akharin_bargashte` | چت‌هایی که وضعشان بعد از ریلود یک بار برگردانده شد | ☑ akharin_bargashte: `mods/hads/hooks/register.js:1484` |
| `kalame_khamush` | کلمهٔ هر بخشِ خاموش در فایلِ چت (مثلِ -hads)؛ کامل نوشته شده تا با grep پیدا شود | ☑ kalame_khamush: `mods/hads/hooks/register.js:1528` |
| `kalame_tanzim` | کلمه‌های دیگرِ فایلِ چت: حالتِ کادر و تنظیم‌ها | ☑ kalame_tanzim: `mods/hads/hooks/register.js:1529` |
| `ghablia_baz` | «قبلی‌ها» باز است | ☑ ghablia_baz: `mods/hads/hooks/register.js:1561` |
| `had_hook_transcript_khat` | کجا: «هوک‌ها» · چیه: چند خطِ آخرِ فایلِ چت برای پیدا کردنِ هوک‌ها خوانده شود · مثال: 400 خط | ☑ had_hook_transcript_khat: `mods/hads/hooks/register.js:1569` |
| `had_hook_transcript_byte` | همان، به بایت: بیش از این از تهِ فایل خوانده نمی‌شود | ☑ had_hook_transcript_byte: `mods/hads/hooks/register.js:1570` |
| `hook_transcript_grep` | الگوی خط‌های هوک در فایلِ چت | ☑ hook_transcript_grep: `mods/hads/hooks/register.js:1571` |
| `had_hook_kuchak_harf` | کجا: «هوک‌ها» · چیه: بیشترین حرفِ هر خطِ کوچک · مثال: 100 حرف | ☑ had_hook_kuchak_harf: `mods/hads/hooks/register.js:1573` |
| `masir_transcript` | مسیرِ فایلِ چتِ همین چت | ☑ masir_transcript: `mods/hads/hooks/register.js:1574` |
| `hook_ha` | هوک‌هایی که برای کادر خوانده شد، و چتش | ☑ hook_ha: `mods/hads/hooks/register.js:1576` |
| `zaman_khandan_hook` | ساعتِ آخرین خواندنِ هوک‌ها | ☑ zaman_khandan_hook: `mods/hads/hooks/register.js:1577` |
| `had_hook_kuchak_radif` | کجا: «هوک‌ها» · چیه: چند هوکِ آخر در حالتِ کوچک · مثال: 6 ردیف | ☑ had_hook_kuchak_radif: `mods/hads/hooks/register.js:1614` |
| `had_hook_bozorg_radif` | همان در حالتِ بزرگ | ☑ had_hook_bozorg_radif: `mods/hads/hooks/register.js:1615` |
| `had_hook_bozorg_harf` | بیشترین حرفِ هر هوک در حالتِ بزرگ | ☑ had_hook_bozorg_harf: `mods/hads/hooks/register.js:1616` |
| `ERRORS` | خطاهای خودِ اسکریپتِ صفحه، برای دکمهٔ «تست» ِ پنل | ☑ ERRORS: `claude-ui-buttons.js:22` |
| `SESSION` | چتِ این برگه: شناسه، اسم، تیتر (بعد از /clear یا resume عوض می‌شود) | ☑ SESSION: `claude-ui-buttons.js:37` |
| `DEFAULT_COMMANDS` | دکمه‌های پیش‌فرضِ نوارِ بالا | ☑ DEFAULT_COMMANDS: `claude-ui-buttons.js:145` |
| `KEY` | کلیدِ localStorage ِ تنظیم‌های پنل | ☑ KEY: `claude-ui-buttons.js:206` |
| `DEF` | تنظیم‌های پیش‌فرضِ پنل (اندازه‌ها، رنگ، روشن/خاموش‌ها) | ☑ DEF: `claude-ui-buttons.js:207` |
| `LIMITS` | کمترین و بیشترینِ هر اندازه در پنل | ☑ LIMITS: `claude-ui-buttons.js:234` |
| `PRESETS` | حالت‌های آمادهٔ اندازه‌ها | ☑ PRESETS: `claude-ui-buttons.js:235` |
| `esm_ghadim_tanzim` | اسمِ قدیمِ دو تنظیم ⇐ اسمِ تازه؛ مقدارِ ذخیره‌شده با اسمِ قدیم خوانده می‌شود | ☑ esm_ghadim_tanzim: `claude-ui-buttons.js:257` |
| `CSS` | همهٔ قاعده‌های ظاهرِ پنل که به صفحه تزریق می‌شوند | ☑ CSS: `claude-ui-buttons.js:335` |
| `HOVER_DELAY` | کجا: پیام‌های جمع‌شده · چیه: موس چند میلی‌ثانیه روی پیام بماند تا باز شود · مثال: 700 | ☑ HOVER_DELAY: `claude-ui-buttons.js:806` |
| `GLOSS_DELAY` | کجا: اسم‌های واژه‌نامه در چت · چیه: موس چند میلی‌ثانیه بماند تا کارتِ معنی بیاید · مثال: 600 | ☑ GLOSS_DELAY: `claude-ui-buttons.js:1007` |
| `counterTimer` | زمان‌سنجِ شمارندهٔ «نویسه»؛ فقط وقتی شمارنده روشن است | ☑ counterTimer: `claude-ui-buttons.js:1455` |
| `usageCache` | آخرین متنِ مصرفِ کانتکست که کنارِ «نویسه» می‌آید | ☑ usageCache: `claude-ui-buttons.js:1455` |
| `usageTick` | شمارِ معکوس تا گشتنِ دوبارهٔ متنِ مصرف (گران است، هر چند ثانیه یک بار) | ☑ usageTick: `claude-ui-buttons.js:1455` |
| `FILE_NAME` | اسمِ فایلِ تنظیم‌هایی که پنل ذخیره و بار می‌کند | ☑ FILE_NAME: `claude-ui-buttons.js:1642` |
| `DRAG_PX` | کجا: دکمه‌های نوارِ بالا · چیه: کمتر از این حرکت کلیک است، بیشتر کشیدن · مثال: 5 پیکسل | ☑ DRAG_PX: `claude-ui-buttons.js:1808` |
| `topWatch` | نگهبانِ نوارِ بالا که بعد از عوض شدنِ چت دوباره می‌سازدش | ☑ topWatch: `claude-ui-buttons.js:1895` |
| `draftCommands` | متنِ ذخیره‌نشدهٔ ویرایشگرِ JSON ِ دکمه‌ها | ☑ draftCommands: `claude-ui-buttons.js:1948` |
| `draftProfileName` | اسمِ پروفایلی که تایپ شده و هنوز ذخیره نشده | ☑ draftProfileName: `claude-ui-buttons.js:1949` |
| `NESHANE_AMAR` | همان neshane_amar ِ مود، در صفحه: خطِ پنهانِ دادهٔ جدولِ «تماس‌ها» را پیدا می‌کند | ☑ NESHANE_AMAR: `claude-ui-buttons.js:3779` |
| `KELID_JA_AMAR` | کلیدِ localStorage که جای جدولِ «تماس‌ها» را نگه می‌دارد | ☑ KELID_JA_AMAR: `claude-ui-buttons.js:3779` |
| `sotun_amar` | ستون‌های جدولِ «تماس‌ها» و اسمِ فارسیِ هر کدام | ☑ sotun_amar: `claude-ui-buttons.js:3780` |
| `radif_amar` | ردیف‌های جدولِ «تماس‌ها»: ۱ ساعت، ۲۴ ساعت، کل | ☑ radif_amar: `claude-ui-buttons.js:3782` |
| `amar_matn_akhar` | آخرین دادهٔ کشیده‌شده؛ بی‌تغییر دوباره کشیده نمی‌شود | ☑ amar_matn_akhar: `claude-ui-buttons.js:3783` |
| `amar_bozorg` | جدولِ «تماس‌ها» در حالتِ بزرگ است | ☑ amar_bozorg: `claude-ui-buttons.js:3783` |
| `ja_kuchak_amar` | جای جدولِ کوچک پیش از بزرگ شدن، تا × یا کلیکِ بیرون آن را همان‌جا برگرداند | ☑ ja_kuchak_amar: `claude-ui-buttons.js:3783` |
| `amar_dar_rah` | یک رسمِ دوبارهٔ جدول در فریمِ بعد در راه است (دو تا پشتِ هم نه) | ☑ amar_dar_rah: `claude-ui-buttons.js:3898` |
| `timer` | زمان‌سنجِ همان گشتن | ☑ timer: `claude-ui-buttons.js:4199` |
| `gorooh_hook` | نوع‌های پیامِ هوک که بعد از ریلود از فایلِ چت دوباره به صفحه داده می‌شوند | ☑ gorooh_hook: `claude-host-hook.js:1081` |
| `neshane_hook` | بایت‌های نشانِ خطِ هوک در فایلِ چت؛ فایل تکه‌تکه گشته می‌شود، نه یک‌جا | ☑ neshane_hook: `claude-host-hook.js:1094` |
| `had_tedad_kamtarin_zaban_harf` | کجا: آخرِ جواب، بخشِ «زبان» · چیه: جوابِ کوتاه‌تر از این تعداد حرف (فارسی + لاتین، بی کد و لینک) سنجیده نمی‌شود · مثال: 40 | ☑ had_tedad_kamtarin_zaban_harf: `mods/hads/hooks/register.js:669` |
| `matn_yadavari_zaban` | متنی که «زبان» بعد از جوابِ انگلیسی به چت می‌فرستد تا مدل فارسی حرف بزند | ☑ matn_yadavari_zaban: `mods/hads/hooks/register.js:670` |
| `zaban_yadavari_shod` | برای هر چت: آیا همین الان یادآوریِ زبان فرستاده شد؛ اگر بله، جوابِ بعدی دوباره یادآوری نمی‌گیرد (حلقه نشود) | ☑ zaban_yadavari_shod: `mods/hads/hooks/register.js:756` |
| `matn_se_daste` | تکهٔ پرامپتِ «خودکار»: هر «منتظرِ شما / خودت وارد شو / کد را بفرست» ِ ایجنت در سه دسته سنجیده می‌شود: (الف) خودش، (ب) راه از ۲۰۳، (ج) فقط کارِ حبیب | ☑ matn_se_daste: `mods/hads/hooks/register.js:220` |
| `prompt_az_hads` | سرِ هر پرومپتِ ترجمه: این پیام از مود است نه از حبیب، و ابزاری صدا نزن | ☑ prompt_az_hads: `mods/hads/hooks/register.js:686` |
| `ghaede_tarjome` | قاعدهٔ ترجمهٔ جواب: قالب‌بندی و کد و فرمان دست‌نخورده، چیزی کم یا زیاد نشود | ☑ ghaede_tarjome: `mods/hads/hooks/register.js:688` |
| `had_tedad_tarjome_radif` | چند ترجمهٔ آخر در فایلِ tarjome.jsonl هر چت می‌ماند: 200 | ☑ had_tedad_tarjome_radif: `mods/hads/hooks/register.js:696` |
| `tarjome_kadr_dar_kar` | دکمهٔ «ترجمه به انگلیسی» در راه است؛ زدنِ دوباره کاری نمی‌کند | ☑ tarjome_kadr_dar_kar: `mods/hads/hooks/register.js:728` |
| `tarjome_ha` | ترجمه‌های همین چت، به کلیدِ اولِ متنِ جواب | ☑ tarjome_ha: `claude-ui-buttons.js:3910` |
| `tarjome_mt` | زمانِ آخرین نسخهٔ فایلِ ترجمه که رسید؛ میزبان فقط اگر عوض شده بفرستد | ☑ tarjome_mt: `claude-ui-buttons.js:3910` |
| `tarjome_sid` | ترجمه‌ها مالِ کدام چت‌اند؛ چت که عوض شد از نو گرفته می‌شوند | ☑ tarjome_sid: `claude-ui-buttons.js:3910` |
| `ravand_akhar` | روندهایی که الان در کادر نشان داده می‌شوند؛ هر کدام با حرف‌های عینیِ حبیب | ☑ ravand_akhar: `mods/hads/hooks/register.js:17` |
| `ravand_zade_shode` | متنِ روندهایی که دکمهٔ ⤵ آن‌ها زده شد؛ این متن‌ها حرفِ حبیب حساب نمی‌شوند تا روند خودش را تقویت نکند | ☑ ravand_zade_shode: `mods/hads/hooks/register.js:19` |
| `prompt_fork_ravand` | قالبی که فورک برای کلیدِ ravand باید برگرداند | ☑ prompt_fork_ravand: `mods/hads/hooks/register.js:238` |
| `payam_dastgah` | پیام‌هایی که از طرفِ کاربر می‌آیند ولی حرفِ حبیب نیستند (پلاگین، task-notification، ادامهٔ خودکار)؛ شاهدِ روند نمی‌شوند | ☑ payam_dastgah: `mods/hads/hooks/register.js:303` |
| `had_tedad_ravand_zade_radif` | کجا: «روند» · چیه: چند متنِ دکمهٔ زده‌شده برای هر چت نگه داشته شود تا شاهد نشود · مثال: 50 | ☑ had_tedad_ravand_zade_radif: `mods/hads/hooks/register.js:20` |
| `shekast_fork_har_chat` | برای هر چت: چند فورکِ پشتِ هم چیزِ به‌دردبخوری نداد | ☑ shekast_fork_har_chat: `mods/hads/hooks/register.js:22` |
| `had_tedad_shekast_fork_bar` | کجا: آخرِ جواب · چیه: بعد از این تعداد فورکِ بی‌نتیجهٔ پشتِ هم، فورکِ بعدی تا نوبتِ عادی‌اش صبر می‌کند · مثال: 2 | ☑ had_tedad_shekast_fork_bar: `mods/hads/hooks/register.js:23` |
| `payam_transcript_grep` | کجا: «روند» · چیه: دو شکلِ خطی که در فایلِ چت پیامِ تایپ‌شدهٔ حبیب است (پیامِ عادی و پیامی که وسطِ کار فرستاده) | ☑ payam_transcript_grep: `mods/hads/hooks/register.js:355` |
| `had_tedad_payam_transcript_khat` | کجا: «روند» · چیه: از فایلِ چت فقط این تعداد از آخرین پیام‌های حبیب خوانده می‌شود · مثال: 3000 | ☑ had_tedad_payam_transcript_khat: `mods/hads/hooks/register.js:356` |
| `had_tedad_hads_ghabli_khat` | چند حدسِ آخر به کپیِ چت داده می‌شود تا تکرارشان نکند: 12 | ☑ had_tedad_hads_ghabli_khat: `mods/hads/hooks/register.js:139` |
| `had_hads_ghabli_harf` | سقفِ حرفِ هر حدسِ قبلی که به کپیِ چت داده می‌شود: 200 | ☑ had_hads_ghabli_harf: `mods/hads/hooks/register.js:140` |
| `hads_ghabli_har_chat` | حدس‌های قبلیِ هر چت در حافظهٔ برنامه؛ با ریلود خالی می‌شود | ☑ hads_ghabli_har_chat: `mods/hads/hooks/register.js:141` |
| `had_tedad_payam_zakhire_khat` | سقفِ تعدادِ حرف‌های حبیب که برای هر چت نگه داشته می‌شود: 3000 | ☑ had_tedad_payam_zakhire_khat: `mods/hads/hooks/register.js:315` |
| `had_payam_zakhire_harf` | سقفِ جمعِ حرفِ پیام‌های نگه‌داشته‌شده، زیرِ محدودیتِ فایل: 1500000 | ☑ had_payam_zakhire_harf: `mods/hads/hooks/register.js:316` |
| `payam_zakhire_har_chat` | حرف‌های نگه‌داشته‌شدهٔ حبیب برای هر چت، در حافظهٔ برنامه | ☑ payam_zakhire_har_chat: `mods/hads/hooks/register.js:323` |
| `saf_payam_har_chat` | نوشتن‌های پشتِ سرِ همِ فایلِ حرف‌های حبیب برای هر چت، تا روی هم نیفتند | ☑ saf_payam_har_chat: `mods/hads/hooks/register.js:324` |
| `had_kelid_ravand_kamtarin_harf` | نقلِ کوتاه‌تر از 20 حرف به‌تنهایی روندِ تازه را نمی‌بندد؛ این مرز را ایجنت انتخاب کرده و از داده نیامده | ☑ had_kelid_ravand_kamtarin_harf: `mods/hads/hooks/register.js:1156` |
| `matn_vazhe_nasanjide` | کجا: پرامپتِ «خودکار» · چیه: کلمه‌هایی مثلِ «نسنجیدم» و «حدسم» را در جوابِ ایجنت می‌گردد و با نگاه به معنی، برای آنچه باز است خودکار می‌سازد | ☑ matn_vazhe_nasanjide: `mods/hads/hooks/register.js:216` |
| `TZ` | کجا: تبِ تنظیمات کلود · چیه: وضعیتِ تب بیرون از پنل، تا با ساختنِ دوبارهٔ پنل گم نشود: کدام تب باز است، آخرین جوابِ میزبان، ردیف‌ها | ☑ TZ: `claude-ui-buttons.js:39` |
| `SOAL_SABR_MS` | کجا: پنجرهٔ سؤال · چیه: کلیک روی متنِ یک جواب این‌قدر صبر می‌کند تا اگر کلیکِ دوم آمد، جواب زده نشود و فقط کلمه انتخاب شود · مثال: 250 میلی‌ثانیه | ☑ SOAL_SABR_MS: `claude-ui-buttons.js:1757` |
| `TZ_BALA` | کجا: تبِ تنظیمات کلود · چیه: شش تنظیمی که بالای تب می‌آیند: افورت، مدل، ریموت کنترل، اولتراکد، اتوکامپکت | ☑ TZ_BALA: `claude-ui-buttons.js:2457` |
| `TZ_NOSKHE_PISH` | کجا: تبِ تنظیمات کلود · چیه: نسخه‌ای که پیش‌فرض‌های فهرست روی آن سنجیده شد، وقتی مهرِ ~/.claude/crtl_pish_sanjide.json هنوز نیست · مثال: روشن (پیش‌فرض نسخهٔ 2.1.318) | ☑ TZ_NOSKHE_PISH: `claude-ui-buttons.js:3001` |
| `TZ_CHROME` | کجا: تبِ تنظیمات کلود · چیه: کلیدِ افزونهٔ کروم (همان نوارِ Browser connected)؛ در settings.json نیست و در ~/.claude.json است، پس در تب جدا خوانده و با خودِ اپ نوشته می‌شود · مثال: سراسری خاموش و همین چت روشن | ☑ TZ_CHROME: `claude-ui-buttons.js:2456` |
| `TZ_SATH` | کجا: هر ردیفِ تب · چیه: سه تیک به ترتیب: سراسری، پروژه، چت | ☑ TZ_SATH: `claude-ui-buttons.js:2458` |
| `TZ_ESM_SATH` | کجا: نوشتهٔ «الان» زیرِ هر ردیف · چیه: اسمِ فارسیِ هر سطح | ☑ TZ_ESM_SATH: `claude-ui-buttons.js:2459` |
| `TZ_ESM_MANBA` | کجا: نوشتهٔ «الان» زیرِ هر ردیف · چیه: وقتی مقدار از انبار نیست، اسمِ فارسیِ لایه‌ای که خودِ کلود گزارش می‌کند | ☑ TZ_ESM_MANBA: `claude-ui-buttons.js:2460` |
| `TZ_FASELE_TOKEN` | کجا: ردیفِ اتوکامپکت · چیه: کلود این‌قدر زودتر از پنجره‌اش کامپکت می‌کند، پس عددی که حبیب می‌نویسد با این جمع می‌شود · مثال: ⟦TZ_FASELE_TOKEN⟧ توکن؛ سنجیده روی 2.1.318 | ☑ TZ_FASELE_TOKEN: `claude-ui-buttons.js:2461` |
| `TZ_REMEMBER_TOKEN` | کجا: راهنمای زیرِ ردیفِ اتوکامپکت · چیه: رممبر این‌قدر پیش از کامپکت می‌آید · مثال: ⟦TZ_REMEMBER_TOKEN⟧ توکن | ☑ TZ_REMEMBER_TOKEN: `claude-ui-buttons.js:2462` |
| `UPSTREAM` | کجا: دروازه · چیه: آدرسِ پایهٔ اوپن‌کد که پیام‌ها به آن می‌رود · مثال: پیامِ کلود کد به https://opencode.ai/inference/go می‌رسد | ☑ UPSTREAM: `abzar/darvaze/scripts/opencode_gateway.py:64` |
| `PREFIX` | کجا: دروازه · چیه: پیشوندِ دورهٔ اولِ شناسهٔ مدل‌ها؛ دروازه پیش از فرستادن برشش می‌دهد · مثال: claude-oc-deepseek-v4.1-flash ⇒ deepseek-v4.1-flash | ☑ PREFIX: `abzar/darvaze/scripts/opencode_gateway.py:65` |
| `SERVICE` | کجا: دروازه و رَپر · چیه: نامِ سرویس در Keychain که کلیدِ اوپن‌کد زیرِ آن است · مقدار هرگز خوانده یا نوشته نمی‌شود | ☑ SERVICE: `abzar/darvaze/scripts/opencode_gateway.py:66`؛ `abzar/darvaze/scripts/vscode_opencode_wrapper.py:38` |
| `ACCOUNT` | کجا: دروازه و رَپر · چیه: حسابِ همان سرویس در Keychain (کدام هارنس) · مثال: windsurf | ☑ ACCOUNT: `abzar/darvaze/scripts/opencode_gateway.py:67`؛ `abzar/darvaze/scripts/vscode_opencode_wrapper.py:39` |
| `PORT` | کجا: دروازه، رَپر و پیکر · چیه: پورتِ محلیِ دروازه که هر سه یکی است · مثال: 127.0.0.1:⟦PORT⟧ | ☑ PORT: `abzar/darvaze/scripts/opencode_gateway.py:68`؛ `abzar/darvaze/scripts/vscode_opencode_wrapper.py:44`؛ `abzar/darvaze/scripts/opencode_picker.py:33` |
| `RUNTIME` | کجا: دروازه · چیه: پوشهٔ دادهٔ دروازه (فایلِ مصرف، سقف، وضعیت، کشِ مدل‌ها) · مثال: ⟦RUNTIME⟧/usage.jsonl | ☑ RUNTIME: `abzar/darvaze/scripts/opencode_gateway.py:69` |
| `USAGE` | کجا: دروازه · چیه: فایلِ مصرف؛ هر درخواست یک ردیف با provider و مدل و هزینه و زمان‌ها · مثال: ⟦USAGE⟧ | ☑ USAGE: `abzar/darvaze/scripts/opencode_gateway.py:75` |
| `CAPS` | کجا: دروازه · چیه: فایلِ سقفِ ماهانهٔ هر مدل که از کنسولِ اوپن‌کد خوانده می‌شود · مثال: ⟦CAPS⟧ | ☑ CAPS: `abzar/darvaze/scripts/opencode_gateway.py:76` |
| `DROP` | کجا: دروازه · چیه: هدرهایی که پیش از فرستادن به اوپن‌کد حذف می‌شوند (کلیدِ آنتروپیک و همانندها) · مثال: x-api-key همیشه می‌افتد | ☑ DROP: `abzar/darvaze/scripts/opencode_gateway.py:78` |
| `TRACE_STATE` | کجا: دروازه · چیه: فایلِ وضعیتِ پروکسیِ اوپن‌روتر که توکنِ محلی از آن خوانده می‌شود · مثال: ⟦TRACE_STATE⟧ | ☑ TRACE_STATE: `abzar/darvaze/scripts/opencode_gateway.py:86` |
| `OPENROUTER_CATALOGUE` | کجا: دروازه · چیه: کاتالوگِ شناسه‌های اوپن‌روتر که برای تشخیصِ مسیر و فهرستِ منو استفاده می‌شود · مثال: ⟦OPENROUTER_CATALOGUE⟧ | ☑ OPENROUTER_CATALOGUE: `abzar/darvaze/scripts/opencode_gateway.py:87` |
| `OPENCODE_CACHE` | کجا: دروازه · چیه: کشِ شناسه‌های خودِ اوپن‌کد تا فهرستِ منو با قطعیِ سرویس خالی نشود · مثال: ⟦OPENCODE_CACHE⟧ | ☑ OPENCODE_CACHE: `abzar/darvaze/scripts/opencode_gateway.py:88` |
| `MERGED_CACHE` | کجا: دروازه · چیه: فهرستِ ادغام‌شدهٔ هر دو سرویس که منوی مدلِ افزونه از آن خوانده می‌شود · مثال: ⟦MERGED_CACHE⟧ | ☑ MERGED_CACHE: `abzar/darvaze/scripts/opencode_gateway.py:89` |
| `STATUS` | کجا: دروازه · چیه: فایلِ وضعیتِ قرمز؛ خطای سرویس در آن نوشته و با اولین پاسخِ سالمِ همان سرویس پاک می‌شود · مثال: ⟦STATUS⟧ | ☑ STATUS: `abzar/darvaze/scripts/opencode_gateway.py:90` |
| `MESSAGE_TIMEOUT` | کجا: دروازه · چیه: سقفِ ثانیه‌ایِ استریم پس از رسیدنِ بایتِ اول · مثال: ⟦MESSAGE_TIMEOUT⟧ ثانیه | ☑ MESSAGE_TIMEOUT: `abzar/darvaze/scripts/opencode_gateway.py:97` |
| `FIRST_BYTE_TIMEOUT` | کجا: دروازه · چیه: سقفِ ثانیه‌ایِ انتظارِ بایتِ اول برای پیام‌ها؛ پس از آن استریم سقفِ بلند را می‌گیرد · مثال: ⟦FIRST_BYTE_TIMEOUT⟧ ثانیه | ☑ FIRST_BYTE_TIMEOUT: `abzar/darvaze/scripts/opencode_gateway.py:103` |
| `RETRY_PAUSE` | کجا: دروازه · چیه: مکثِ ثانیه‌ای پیش از تلاشِ مجددِ خطای انتقال · مثال: ⟦RETRY_PAUSE⟧ ثانیه | ☑ RETRY_PAUSE: `abzar/darvaze/scripts/opencode_gateway.py:104` |
| `ALARM_STATUSES` | کجا: دروازه · چیه: کدهای HTTP که وضعیتِ قرمز می‌نویسند · مثال: ۵۰۲ و ۵۰۴ هر دو در آن هستند | ☑ ALARM_STATUSES: `abzar/darvaze/scripts/opencode_gateway.py:111` |
| `OPENROUTER_URL` | کجا: دروازه · چیه: آدرسی که کاتالوگِ اوپن‌روتر از آن خوانده می‌شود · مثال: ⟦OPENROUTER_URL⟧ | ☑ OPENROUTER_URL: `abzar/darvaze/scripts/opencode_gateway.py:112` |
| `CATALOGUE_TTL` | کجا: دروازه · چیه: عمرِ کشِ کاتالوگ پیش از خواندنِ دوباره · مثال: یک ساعت | ☑ CATALOGUE_TTL: `abzar/darvaze/scripts/opencode_gateway.py:113` |
| `HUNTER_PATTERN` | کجا: دروازه · چیه: الگوی مصرفِ کالیبرهٔ شکارچیِ مدل: توکنِ کش، ورودی و خروجیِ هر درخواست · مثال: (کش، ورودی، خروجی) | ☑ HUNTER_PATTERN: `abzar/darvaze/scripts/opencode_gateway.py:116` |
| `OR_HEADERS` | کجا: دروازه · چیه: هدرهایی که فقط در مسیرِ اوپن‌روتر معنا دارند و بقیه حذف می‌شوند · مثال: anthropic-beta | ☑ OR_HEADERS: `abzar/darvaze/scripts/opencode_gateway.py:119` |
| `AUTH_HEADERS` | کجا: دروازه · چیه: هدرِ احرازِ مسیرِ اوپن‌کد که کلید را از Keychain می‌گذارد · مثال: Bearer ⟦GATEWAY_AUTH_KEY⟧ | ☑ AUTH_HEADERS: `abzar/darvaze/scripts/opencode_gateway.py:148` |
| `OPENER` | کجا: دروازه · چیه: بازکنندهٔ HTTP با پروکسیِ خالی؛ بدونِ آن، پروکسیِ سیستم مسیر را عوض می‌کند · مثال: ⟦OPENER⟧ | ☑ OPENER: `abzar/darvaze/scripts/opencode_gateway.py:151` |
| `LOCK` | کجا: دروازه · چیه: قفلِ نوشتنِ فایلِ مصرف تا دو رشته هم‌زمان یک ردیف را خراب نکنند · مثال: ⟦LOCK⟧ | ☑ LOCK: `abzar/darvaze/scripts/opencode_gateway.py:152` |
| `KNOWN_LOCK` | کجا: دروازه · چیه: قفلِ کشِ فهرستِ مدل‌ها · مثال: ⟦KNOWN_LOCK⟧ | ☑ KNOWN_LOCK: `abzar/darvaze/scripts/opencode_gateway.py:405` |
| `KNOWN` | کجا: دروازه · چیه: کشِ شناسه‌های اوپن‌کد با لحظهٔ خواندن؛ یک دقیقه معتبر است · مثال: {ids، at} | ☑ KNOWN: `abzar/darvaze/scripts/opencode_gateway.py:406` |
| `GATEWAY` | کجا: رَپر · چیه: مسیرِ فایلِ دروازه که رَپر در نبودش بالا می‌آورد · مثال: ⟦GATEWAY⟧ | ☑ GATEWAY: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:43` |
| `BASE` | کجا: رَپر و پیکر · چیه: آدرسِ محلیِ دروازه که به کلود کد داده می‌شود · مثال: ⟦BASE⟧ | ☑ BASE: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:45`؛ `abzar/darvaze/scripts/opencode_picker.py:34` |
| `MODEL` | کجا: رَپر · چیه: مدلِ پیش‌فرض و مدلِ همهٔ نام‌های مستعار (opus/sonnet/haiku) · مثال: deepseek-v4.1-flash | ☑ MODEL: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:46` |
| `PREVIOUS` | کجا: رَپر · چیه: رَپرِ بعدیِ زنجیره (سیاستِ ابزارها) که اجرا به آن سپرده می‌شود · مثال: ⟦PREVIOUS⟧ | ☑ PREVIOUS: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:47` |
| `SUBCOMMANDS` | کجا: رَپر · چیه: زیرفرمان‌هایی که باید دست‌نخورده رد شوند (auth، mcp، workspace-trust …) · مثال: ⟦SUBCOMMANDS⟧ | ☑ SUBCOMMANDS: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:253` |
| `BARE_FLAGS` | کجا: رَپر · چیه: پرچم‌های تنهای پرسشی که کلاینت را نباید دست بزنیم · مثال: --version و --help | ☑ BARE_FLAGS: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:260` |
| `VALUE_FLAGS` | کجا: رَپر · چیه: پرچم‌هایی که یک مقدار می‌گیرند تا مقدارشان به‌جای زیرفرمان خوانده نشود · مثال: --setting-sources user | ☑ VALUE_FLAGS: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:263` |
| `OUT` | کجا: فایلِ مصرف و کپس · چیه: فایلی که اپ‌ها می‌خوانند (خلاصهٔ مصرف و سقف) · مثال: ⟦OUT⟧ | ☑ OUT: `abzar/darvaze/scripts/opencode_usage.py:25`؛ `abzar/darvaze/scripts/opencode_caps.py:19` |
| `MIN_LINE` | کجا: فایلِ مصرف · چیه: فایلِ کنارِ خروجی که آخرین خطِ خوانده‌شده را نگه می‌دارد تا هر بار کلِ لاگ خوانده نشود · مثال: ⟦MIN_LINE⟧ | ☑ MIN_LINE: `abzar/darvaze/scripts/opencode_usage.py:26` |
| `ANSWERED` | کجا: پیکر · چیه: کلیدی در تنظیماتِ کلاینت که «پاسخِ فهرستِ مدل داده شد» را نگه می‌دارد · مثال: additionalModelOptionsAnsweredAt | ☑ ANSWERED: `abzar/darvaze/scripts/opencode_picker.py:36` |
| `BIG` | کجا: پیکر · چیه: کلیدهای سنگینِ فایلِ تنظیمات که هنگامِ نوشتن کنار گذاشته می‌شوند · مثال: projects و oauthAccount | ☑ BIG: `abzar/darvaze/scripts/opencode_picker.py:37` |
| `ROOT` | کجا: پیکر · چیه: ریشهٔ پوشهٔ ابزار (یک پله بالاتر از scripts) · مثال: ⟦ROOT⟧/claude-api | ☑ ROOT: `abzar/darvaze/scripts/opencode_picker.py:38` |
| `LOG` | کجا: پیکر · چیه: فایلِ لاگِ منوی مدل؛ «حذف شد» و «نگاشت شد» در آن می‌آید · مثال: ⟦LOG⟧ | ☑ LOG: `abzar/darvaze/scripts/opencode_picker.py:39`؛ `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:15` |
| `URL` | کجا: کپس · چیه: صفحهٔ کنسولِ اوپن‌کد که سقفِ هر مدل از آن خوانده می‌شود · مثال: https://opencode.ai/console/go | ☑ URL: `abzar/darvaze/scripts/opencode_caps.py:18` |
| `UA` | کجا: کپس · چیه: معرفِ کلاینت هنگامِ خواندنِ کنسول · مثال: ⟦UA⟧ | ☑ UA: `abzar/darvaze/scripts/opencode_caps.py:20` |
| `ROW` | کجا: کپس · چیه: الگوی regex برای برداشتنِ شناسهٔ مدل از هر ردیفِ جدولِ کنسول · مثال: data-model | ☑ ROW: `abzar/darvaze/scripts/opencode_caps.py:21` |
| `VAL` | کجا: کپس · چیه: الگوی regex برای برداشتنِ مقدارِ سقف از همان ردیف · مثال: data-plan | ☑ VAL: `abzar/darvaze/scripts/opencode_caps.py:22` |
| `chatPath` | کجا: اپِ مصرف · چیه: جزئیاتِ هر چت و فولدر (۲٬۲۸۲ سشن) که masraf-jam کنارِ خلاصه می‌نویسد · مثال: ⟦chatPath⟧ | ☑ chatPath: `apps/claude-usage/swift/Sources/OpenCode.swift:23` |
| `path` | کجا: اپِ مصرف · چیه: فایلِ خلاصهٔ مصرف که اپ هر دقیقه می‌خواند · مثال: ⟦path⟧ | ☑ path: `apps/claude-usage/swift/Sources/OpenCode.swift:19` |
| `names` | کجا: اپِ مصرف · چیه: نامِ نمایشیِ مدل‌ها؛ نبود ⇒ خودِ شناسه نشان داده می‌شود · مثال: deepseek-v4.1-flash ⇒ DeepSeek V4.1 Flash | ☑ names: `apps/claude-usage/swift/Sources/OpenCode.swift:25` |
| `statusPath` | کجا: اپِ مصرف · چیه: فایلِ وضعیتِ قرمزِ دروازه؛ بود ⇒ ضربدرِ قرمز در نوار و یک اعلان · مثال: ⟦statusPath⟧ | ☑ statusPath: `apps/claude-usage/swift/Sources/OpenCode.swift:256` |
| `kBundleID` | کجا: اپِ مصرف · چیه: شناسهٔ باندلِ اپ؛ برای بستنِ نسخه‌های قبلیِ همان اپ هنگامِ بالا آمدن · مثال: ⟦kBundleID⟧ | ☑ kBundleID: `apps/claude-usage/swift/Sources/App.swift:4` |
| `alarms` | کجا: اپِ مصرف · چیه: موتورِ هشدارهای اپ (Alarms.swift) که هر چند ثانیه تیک می‌خورد · مثال: ⟦alarms⟧ | ☑ alarms: `apps/claude-usage/swift/Sources/App.swift:12` |
| `GLOSS` | کجا: کارتِ هاورِ نامِ متغیر در چت · چیه: خانهٔ دادهٔ کارت‌های همین پوشه و وضعیتِ نصبش (داده، الگوی جست‌وجو، برجسته‌سازی، پوشه، پاسخ‌گرفته) · مثال: ⟦GLOSS⟧.got یعنی داده رسیده | ☑ GLOSS: `claude-ui-buttons.js:1008` |
| `GLOSS_DELAY_T` | کجا: کارتِ هاور · چیه: مهلتِ میلی‌ثانیه‌ایِ جوابِ هوک؛ بعد از آن به‌جای سکوتِ بی‌پایان، خطای دیدنی نشان داده می‌شود · مثال: 3000 میلی‌ثانیه | ☑ GLOSS_DELAY_T: `claude-ui-buttons.js:1054` |
| `session_id` | کجا: ردیفِ مصرف · چیه: شناسهٔ چت (گفتگو) که کلود کد در هدرِ x-claude-code-session-id می‌فرستد · مثال: 7aa0e8a2-… | ☑ session_id: `claude-ui-buttons.js:34` |
| `provider` | کجا: ردیفِ مصرف · چیه: سرویسی که پول از آن کم شد: opencode یا openrouter · مثال: opencode | ☑ provider: `mods/hads/hooks/register.js:44` |
| `provider_pishfarz_kol` | کجا: فهرستِ پرووایدرها · چیه: پرووایدرِ پیش‌فرضِ همهٔ هارنس‌ها — همان که حبیب گفت «همون که گفتم فعلا از اون بره همه چی» · مثال: opencode | ☑ provider_pishfarz_kol: `abzar/barge_saz.py:130` |
| `provider_jaygozin_harness_1` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۱ — کلود کد · مثال: opencode از راهِ دروازهٔ محلی | ☑ provider_jaygozin_harness_1: `abzar/barge_saz.py:131` |
| `provider_jaygozin_harness_2` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۲ — opencode CLI · مثال: openrouter | ☑ provider_jaygozin_harness_2: `abzar/barge_saz.py:132` |
| `provider_jaygozin_harness_3` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۳ — codex · مثال: openai | ☑ provider_jaygozin_harness_3: `abzar/barge_saz.py:133` |
| `provider_jaygozin_harness_4` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۴ — dsh؛ پیش‌فرضش حسابِ دیپ‌سیک است و اوپن کد ندارد (معلق م۳۶) · مثال: deepseek | ☑ provider_jaygozin_harness_4: `abzar/barge_saz.py:134` |
| `provider_jaygozin_harness_5` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۵ — ori · مثال: openrouter | ☑ provider_jaygozin_harness_5: `abzar/barge_saz.py:135` |
| `provider_jaygozin_harness_6` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۶ — hermes · مثال: opencode از راهِ دروازهٔ محلی | ☑ provider_jaygozin_harness_6: `abzar/barge_saz.py:136` |
| `provider_jaygozin_harness_7` | کجا: فهرستِ پرووایدرها · چیه: جایگزینِ هارنسِ ۷ — cursor-agent · مثال: openai | ☑ provider_jaygozin_harness_7: `abzar/barge_saz.py:137` |
| `client_harness` | کجا: ردیفِ usage.jsonl · چیه: کدام برنامه فراخوانی را فرستاد (کلود کد · هرمس · dsh) · مثال: claude-code | ☑ client_harness: `abzar/darvaze/scripts/opencode_gateway.py:1088` |
| `masir_workspace` | کجا: ردیفِ usage.jsonl · چیه: پوشهٔ همان فراخوانی، از سرآیندِ X-Workspace · مثال: /Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker | ☑ masir_workspace: `abzar/darvaze/scripts/opencode_gateway.py:1072` |
| `chek_takhmin` | کجا: Doc/abzar · چیه: ابزاری که می‌سنجد هیچ عددِ دلاریِ تخمینی در تعریف‌ها نمانده · مثال: کدِ ۰ یعنی پاک | ☑ chek_takhmin: `Doc/abzar/chek_takhmin.py:1` |
| `fekr_shenavar` | کجا: claude-ui-buttons.js · چیه: لایهٔ شفافِ بالای کارتِ حدس که واژه‌های مود را یکی‌یکی نشان می‌دهد · مثال: شناسهٔ crtl-fekr-shenavar | ☑ fekr_shenavar: `claude-ui-buttons.js:372` |
| `radif_fekr_shenavar` | کجا: claude-ui-buttons.js · چیه: سه ردیفی که در حالتِ تک‌دکمه داخلِ کارت پنهان می‌مانند و واژه‌هایشان به لایهٔ شناور می‌رود · مثال: کلاسِ crtl-fekr-radif | ☑ radif_fekr_shenavar: `claude-ui-buttons.js:3592` |
| `aval_byte_pasokh` | کجا: ردیفِ usage.jsonl · چیه: ۶۰ بایتِ اولِ پاسخِ سرویس، تا معلوم شود آن ۲۱ بایتِ بی‌مصرف جواب بود یا خطا · مثال: دادهٔ ۲۱ بایتی در end_reason=usage_missing | ☑ aval_byte_pasokh: `abzar/darvaze/scripts/opencode_gateway.py:1430` |
| `model` | کجا: ردیفِ مصرف · چیه: شناسه‌ای که دروازه واقعاً به سرویس فرستاد · مثال: deepseek-v4.1-flash | ☑ model: `mods/hads/hooks/register.js:2` |
| `requested` | کجا: ردیفِ مصرف · چیه: شناسه‌ای که کلاینت فرستاد، پیش از هر نگاشت · مثال: deepseek-v4.1-flash-1017@preset/… | ☑ requested: `abzar/darvaze/scripts/opencode_gateway.py:1103` |
| `mapped_from` | کجا: ردیفِ مصرف · چیه: املای دیگری که به همین مدل رسیده؛ نبود ⇒ نگاشتی نبوده · مثال: opus | ☑ mapped_from: `abzar/darvaze/scripts/opencode_gateway.py:720` |
| `list_cost` | کجا: ردیفِ مصرف · چیه: پولی که سرویس برای همان درخواست حساب کرد (دلار) · مثال: 0.0021 | ☑ list_cost: `claude-host-hook.js:1294` |
| `monthly_cap` | کجا: per_model در opencode-go.json · چیه: سقفِ ماهانهٔ همان مدل (دلار) · مثال: 200 | ☑ monthly_cap: `abzar/darvaze/scripts/opencode_gateway.py:1528` |
| `remaining` | کجا: per_model · چیه: سقف منهای مصرف؛ کمتر از صفر ⇒ صفر · مثال: 193.18 | ☑ remaining: `abzar/darvaze/scripts/opencode_gateway.py:1529` |
| `request_bytes` | کجا: ردیفِ مصرف · چیه: اندازهٔ بدنهٔ درخواست (بایت) · مثال: 280452 | ☑ request_bytes: `abzar/darvaze/scripts/opencode_gateway.py:1108` |
| `upload_ms` | کجا: ردیفِ مصرف · چیه: میلی‌ثانیهٔ خواندنِ بدنه و آماده‌سازی تا لحظهٔ ارسال · مثال: 4 | ☑ upload_ms: `abzar/darvaze/scripts/opencode_gateway.py:1158` |
| `wait_ms` | کجا: ردیفِ مصرف · چیه: میلی‌ثانیهٔ انتظار تا بایتِ اول · مثال: 6709 | ☑ wait_ms: `abzar/darvaze/scripts/opencode_gateway.py:1403` |
| `stream_ms` | کجا: ردیفِ مصرف · چیه: میلی‌ثانیهٔ استریم پس از بایتِ اول · مثال: 1157 | ☑ stream_ms: `abzar/darvaze/scripts/opencode_gateway.py:1404` |
| `duration_ms` | کجا: ردیفِ مصرف · چیه: مدتِ کلِ درخواست، مستقل از سه جزءِ دیگر سنجیده می‌شود · مثال: 7870 | ☑ duration_ms: `abzar/darvaze/scripts/opencode_gateway.py:1197` |
| `chat_cost` | کجا: opencode-go.json · چیه: بلوکِ هزینهٔ هر چت و فولدر برای تبِ OpenCode · مثال: {schema, total, sessions, folders} | ☑ chat_cost: `abzar/darvaze/scripts/opencode_usage.py:159` |
| `schema` | کجا: chat_cost · چیه: نسخهٔ ساختار؛ کلیدهای تازه نسخه را بالا نمی‌برند تا اپِ قدیمی نشکند · مثال: 1 | ☑ schema: `claude-ui-buttons.js:2455` |
| `total` | کجا: chat_cost · چیه: جمعِ دلارِ همهٔ چت‌ها؛ باید با جمعِ per_model یکی باشد · مثال: 8.148 | ☑ total: `abzar/darvaze/scripts/opencode_usage.py:134` |
| `unknown` | کجا: chat_cost · چیه: گروهِ ردیف‌های بی‌شناسه؛ پولی که به هیچ چتی نسبت داده نمی‌شود · مثال: {label, cost, requests} | ☑ unknown: `mods/hads/hooks/register.js:44` |
| `sessions` | کجا: chat_cost · چیه: فهرستِ چت‌ها با شناسه، مسیر، دلار و شمارِ درخواست · مثال: [{session_id, cwd, cost, requests}] | ☑ sessions: `claude-ui-buttons.js:2660` |
| `folders` | کجا: chat_cost · چیه: فهرستِ فولدرها؛ دلارِ هر فولدر = جمعِ چت‌هایش · مثال: [{label, cost, chats}] | ☑ folders: `abzar/darvaze/scripts/opencode_usage.py:213` |
| `USAGE_LOG` | کجا: فایلِ مصرف · چیه: مسیرِ usage.jsonl که هزینهٔ چت و فولدر از آن خوانده می‌شود · مثال: ⟦USAGE_LOG⟧ | ☑ USAGE_LOG: `abzar/darvaze/scripts/opencode_usage.py:30` |
| `SESSIONS_DIR` | کجا: فایلِ مصرف · چیه: پوشهٔ سشن‌های زنده که نام و مسیرِ هر چت از آن می‌آید · مثال: ~/.claude/sessions | ☑ SESSIONS_DIR: `abzar/darvaze/scripts/opencode_usage.py:31` |
| `PROJECTS_DIR` | کجا: فایلِ مصرف · چیه: پوشهٔ رونوشت‌ها؛ نامِ پوشه مسیرِ پروژه را می‌دهد، بدونِ خواندنِ محتوا · مثال: ~/.claude/projects | ☑ PROJECTS_DIR: `abzar/darvaze/scripts/opencode_usage.py:32` |
| `UNKNOWN_CHAT` | کجا: فایلِ مصرف · چیه: برچسبِ گروهِ ردیف‌های بی‌شناسه در chat_cost · مثال: نامعلوم (پیش از ثبت) | ☑ UNKNOWN_CHAT: `abzar/darvaze/scripts/opencode_usage.py:33` |
| `UNKNOWN_FOLDER` | کجا: فایلِ مصرف · چیه: برچسبِ گروهِ چت‌هایی که مسیرشان پیدا نشد · مثال: نامعلوم (بی‌مسیر) | ☑ UNKNOWN_FOLDER: `abzar/darvaze/scripts/opencode_usage.py:34` |
| `panelController` | کجا: اپِ مصرف · چیه: کنترلرِ پنجرهٔ شیشه‌ایِ دو‌تبی؛ با کلیک روی نوار باز/بسته می‌شود · مثال: ⟦panelController⟧ | ☑ panelController: `apps/claude-usage/swift/Sources/App.swift:24` |
| `TITLE_MAX` | کجا: فایلِ مصرف · چیه: بیشترین طولِ عنوانِ چت که از اولین پیامِ آدم کوتاه می‌شود · مثال: 42 | ☑ TITLE_MAX: `abzar/darvaze/scripts/opencode_usage.py:74` |
| `HADS_LOG` | کجا: فایلِ مصرف · چیه: پوشهٔ لاگِ کارِ کمکیِ افزونهٔ حدس؛ توکنِ هر چت از آن خوانده می‌شود · مثال: ~/.claude/hads-log | ☑ HADS_LOG: `abzar/darvaze/scripts/opencode_usage.py:119` |
| `title` | کجا: chat_cost.sessions[] · چیه: نامِ چت: نامِ سشن، وگرنه اولین پیامِ آدم، وگرنه تهی · مثال: مجری-۱۳۶ | ☑ title: `claude-ui-buttons.js:36` |
| `hads` | کجا: chat_cost.sessions[] · چیه: توکنِ کارِ کمکیِ حدس برای همان چت: total و parts (هر bakhsh) · مثال: total ۲۵۹۰۵۹۲ | ☑ hads: `mods/hads/hooks/register.js:3` |
| `had_kamtarin_yad_avari_token` | کجا: نگهبانِ یادآوری · چیه: کفِ آستانهٔ پیامِ «یادداشت بنویس» تا پنجرهٔ کوچک آستانهٔ منفی نسازد · مثال: 30000 | ☑ had_kamtarin_yad_avari_token: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:14` |
| `masir_file_masraf` | کجا: فشرده‌سازیِ یادداشت · چیه: مسیرِ فایلِ مصرفِ دروازه که هزینهٔ واقعیِ هر تماس از آن خوانده می‌شود · مثال: ⟦masir_file_masraf⟧ | ☑ masir_file_masraf: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:68` |
| `had_khandan_file_masraf_byte` | کجا: پایپ‎لاینِ رممبر · چیه: چند بایت از تهِ فایلِ مصرف خوانده شود تا تماسِ تازه پیدا شود · مثال: 2000000 | ☑ had_khandan_file_masraf_byte: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:70` |
| `DEFAULT_MAX_TURNS` | کجا: فشرده‌سازیِ یادداشت · چیه: سقفِ نوبتِ کلایِ فرعی؛ ۱ کافی نیست چون تحویلِ پرامپت یک نوبت حساب می‌شود · مثال: ⟦DEFAULT_MAX_TURNS⟧ | ☑ DEFAULT_MAX_TURNS: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:45` |
| `MAX_ALLOWED_TURNS` | کجا: فشرده‌سازیِ یادداشت · چیه: سقفِ مجاز برای تنظیمِ دستیِ نوبت‌ها · مثال: 20 | ☑ MAX_ALLOWED_TURNS: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:46` |
| `NESTED_SUMMARIZER_ENV` | کجا: فشرده‌سازیِ یادداشت · چیه: نامِ متغیرِ محیطی که به فرزند می‌گوید «تو زیرمجموعه‌ای»، تا هوک‌های خودِ رممبر دوباره اجرا نشوند · مثال: ⟦NESTED_SUMMARIZER_ENV⟧ | ☑ NESTED_SUMMARIZER_ENV: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:164` |
| `DEFAULT_REJECT_PATTERN` | کجا: فشرده‌سازیِ یادداشت · چیه: الگویِ ردِ جواب وقتی مدل به‌جای JSON چیزِ دیگری می‌گوید · مثال: ⟦DEFAULT_REJECT_PATTERN⟧ | ☑ DEFAULT_REJECT_PATTERN: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:1138` |
| `had_yad_avari_token` | کجا: نگهبانِ یادآوری · چیه: آستانهٔ پیش‌فرضِ پیامِ «یادداشت بنویس» وقتی هیچ پنجره‌ای ثبت نشده · مثال: ⟦had_yad_avari_token⟧ | ☑ had_yad_avari_token: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:12` |
| `had_bozorgtarin_yad_avari_token` | کجا: نگهبانِ یادآوری · چیه: چند بایت از تهِ رونوشت خوانده شود · مثال: 800000 | ☑ had_bozorgtarin_yad_avari_token: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:16` |
| `panjere_taze_remember_token` | کجا: نگهبانِ یادآوری · چیه: پنجرهٔ تازگیِ یادداشت؛ اگر یادداشت تازه‌تر از این فاصلهٔ توکنی باشد، پیام تکرار نمی‌شود · مثال: ⟦panjere_taze_remember_token⟧ | ☑ panjere_taze_remember_token: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:17` |
| `farman_remember_matn` | کجا: نگهبانِ یادآوری · چیه: نشانهٔ فرمانِ ‎/remember:remember‎ در رونوشت · مثال: ⟦farman_remember_matn⟧ | ☑ farman_remember_matn: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:18` |
| `matn_yad_avari_remember` | کجا: نگهبانِ یادآوری · چیه: متنِ پیامی که به مدل داده می‌شود تا یادداشت بنویسد · مثال: ⟦matn_yad_avari_remember⟧ | ☑ matn_yad_avari_remember: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:19` |
| `had_chat` | کجا: نگهبانِ یادآوری · چیه: آستانهٔ پیامِ «یادداشت بنویس» برای همین چت: پنجرهٔ مؤثر − ۳۳٬۰۰۰ − ۲۰٬۰۰۰ (و کف و پیش‌فرض) · مثال: ۵۳۳٬۰۰۰ ⇒ ۴۸۰٬۰۰۰ | ☑ had_chat: `/Users/habib/1-MY-WORK/203th-day-imac-cpu-tracker/doc/abzar/hook_remember_pish.py:80` |
| `kharj_az_row_darvaze` | کجا: فشرده‌سازیِ یادداشت · چیه: هزینهٔ واقعیِ یک تماس را با امضای توکن (input + cache_read + output) از ردیفِ دروازه پیدا می‌کند؛ نبود ⇒ «—» · مثال: 5726+8192cache->163out ⇒ $0.00098 | ☑ kharj_az_row_darvaze: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:73` |
| `model_ha_ye_chat` | کجا: فشرده‌سازیِ یادداشت · چیه: مدلِ تماسِ یادداشت = مدلِ همان چت (`ANTHROPIC_MODEL`) یا `REMEMBER_MODEL`؛ نبود ⇒ هیچ مدلی فرستاده نمی‌شود، نه haiku · مثال: deepseek-v4.1-flash | ☑ model_ha_ye_chat: `/Users/habib/.claude/plugins-local/remember-habib/pipeline/haiku.py:101` |
| `autoCompactWindow` | کجا: تبِ «تنظیمات کلود» (دکمهٔ Aa) · چیه: کلیدِ پنجرهٔ کامپکت؛ مقدارِ مؤثر = ثبتِ پوشه بر سراسری مقدم · مثال: پوشهٔ ۱۳۶ = ۵۳۳٬۰۰۰ (کامپکت سر ۵۰۰٬۰۰۰؛ یادآوری سر ۴۸۰٬۰۰۰) | ☑ autoCompactWindow: `claude-ui-buttons.js:2457` |
| `GLOSS_TAZE_MS` | کجا: پنلِ چت · چیه: هر چند میلی‌ثانیه واژه‌نامه دوباره پرسیده شود تا بلوکِ تازهٔ شناسنامه بی‌ریلود دیده شود · مثال: 30000 (۳۰ ثانیه) | ☑ GLOSS_TAZE_MS: `claude-ui-buttons.js:1044` |
| `afzune_claude_code` | کجا: هارنس‌های حبیب · چیه: افزونهٔ کلود کد که داخلِ VS Code و Windsurf می‌نشیند · مثال: شناسهٔ Anthropic.claude-code نسخهٔ ۲٫۱٫۳۲۸ در هر دو | ☑ afzune_claude_code: `/Users/habib/.vscode/extensions/anthropic.claude-code-2.1.347-darwin-arm64/webview/index.js`؛ `/Users/habib/.windsurf/extensions/anthropic.claude-code-2.1.332` |
| `harness` | کجا: هارنس‌های حبیب · چیه: کارتِ چتر — هر پوسته‌ای که مدل داخلش اجرا می‌شود؛ کارتِ هر کدام جدا آمده: `harness-vscode-…` / `harness-cli-…` / `harness-desktop-…` · مثال: VS Code و Windsurf افزونهٔ ۲٫۱٫۳۲۸، ترمینال ۲٫۱٫۳۲۷ | ☑ harness: `claude-ui-buttons.js:1062` |
| `harness-vscode-claude-code-extension` | کجا: VS Code · چیه: افزونهٔ رسمیِ کلود کد که باینریِ نیتیوِ خودش را هم همراه دارد · مثال: نسخهٔ ۲٫۱٫۳۲۸؛ سوکتِ پیامِ بین‌سشنی مالِ همان باینری است، نه فایلِ JS افزونه | ☑ harness-vscode-claude-code-extension: `/Users/habib/.vscode/extensions/anthropic.claude-code-2.1.347-darwin-arm64` |
| `harness-windsurf-claude-code-extension` | کجا: Windsurf · چیه: همان افزونهٔ کلود کد در پوشهٔ افزونه‌های Windsurf · مثال: نسخهٔ ۲٫۱٫۳۲۸، همان نسخهٔ VS Code | ☑ harness-windsurf-claude-code-extension: `/Users/habib/.windsurf/extensions/anthropic.claude-code-2.1.332` |
| `harness-cli-claude-code` | کجا: ترمینال · چیه: خودِ کلود کدِ خط فرمان؛ همین سوکتِ `/tmp/cc-socks/<pid>.sock` را می‌سازد · مثال: `claude --version` ⇒ 2.1.327 | ☑ harness-cli-claude-code: `claude-ui-buttons.js:1062` |
| `harness-cli-opencode` | کجا: ترمینال · چیه: موتورِ OpenCode که `~/.local/bin/opencode` به آن وصل است (روی OpenRouter، مدلِ فلش) · مثال: بستهٔ ۱٫۱۴٫۱۸ در `~/harness2/dependencies/opencode` | ☑ harness-cli-opencode: `/Users/habib/.local/bin/opencode`؛ `/Users/habib/harness2/dependencies/opencode/packages/opencode/package.json` |
| `harness-cli-codex` | کجا: ترمینال · چیه: CLIِ کدکس · مثال: `codex --version` ⇒ codex-cli 0.166.0 | ☑ harness-cli-codex: `/Users/habib/.local/bin/codex` |
| `harness-cli-dsh` | کجا: ترمینال · چیه: CLIِ دیپ‌سیک هارنس · مثال: `dsh --version` ⇒ 0.2.2-rc.5 | ☑ harness-cli-dsh: `/usr/local/bin/dsh` |
| `harness-cli-cursor-agent` | کجا: ترمینال · چیه: عاملِ خط فرمانِ Cursor · مثال: `cursor-agent --version` ⇒ 2025.08.15-dbc8d73 | ☑ harness-cli-cursor-agent: `/Users/habib/.local/bin/cursor-agent` |
| `harness-cli-ori-openrouter` | کجا: ترمینال · چیه: ابزارِ رسمیِ OpenRouter برای راندنِ عامل‌های کدنویسی روی OpenRouter (`Run coding agents through OpenRouter` از `ori --help`) · مثال: `ori --version` ⇒ 0.17.1+1f502b9 (نسخهٔ تازه‌ترِ موجود 0.17.4-alpha) | ☑ harness-cli-ori-openrouter: `/Users/habib/.local/bin/ori` |
| `harness-cli-hermes` | کجا: ترمینال · چیه: خانوادهٔ Hermes (دو فرمانِ هم‌خانواده، یک بلوک) · مثال: `hermes --version` ⇒ Hermes Agent v0.20.1 (2026.8.13) | ☑ harness-cli-hermes: `/Users/habib/.local/bin/hermes`؛ `/Users/habib/.local/bin/hermes-agent` |
| `harness-cli-harness2` | کجا: ترمینال · چیه: ابزاری — اجرای بنچمارک (`run_sweep --bench {jb,wb,lab}`)؛ خودش مدل اجرا نمی‌کند · مثال: بستهٔ 0.1.0 در `~/.local/share/uv/tools/harness2` | ☑ harness-cli-harness2: `/Users/habib/.local/share/harness2/bin/harness2` |
| `harness-cli-phone-harness` | کجا: ترمینال · چیه: ابزاری — کنترلِ گوشی (زیرفرمان‌های doctor/skill/config/update/cloud/android)؛ خودش مدل اجرا نمی‌کند · مثال: `phone-harness --version` ⇒ 0.3.3 | ☑ harness-cli-phone-harness: `/Users/habib/.local/bin/phone-harness` |
| `harness-cli-browser-harness` | کجا: ترمینال · چیه: ابزاری — کارِ مرورگر با `SKILL.md`؛ خودش مدل اجرا نمی‌کند · مثال: `browser-harness --version` ⇒ 0.1.8 | ☑ harness-cli-browser-harness: `/Users/habib/.local/bin/browser-harness` |
| `harness-desktop-claude` | کجا: اپِ دسکتاپ · چیه: Claude.app · مثال: نسخهٔ ۵٫۱۱۴۹۲٫۰ از `CFBundleShortVersionString` | ☑ harness-desktop-claude: `/Applications/Claude.app` |
| `harness-desktop-opencode` | کجا: اپِ دسکتاپ · چیه: OpenCode.app · مثال: نسخهٔ ۲٫۳٫۲ از `CFBundleShortVersionString` | ☑ harness-desktop-opencode: `/Applications/OpenCode.app` |
| `LOCAL_OPENER` | کجا: رَپرِ VS Code · چیه: openerِ بی‌پروکسی برای درخواست‌های loopback به دروازه · مثال: ⟦LOCAL_OPENER⟧ | ☑ LOCAL_OPENER: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:36` |
| `PICKER_OPENER` | کجا: opencode_picker · چیه: openerِ بی‌پروکسی برای فراخوانی loopback دروازه · مثال: ⟦PICKER_OPENER⟧ | ☑ PICKER_OPENER: `abzar/darvaze/scripts/opencode_picker.py:31` |
| `masir_darvaze` | کجا: چشمِ نامِ قدیم · چیه: مسیرِ درستِ دروازه که جای نامِ بازنشسته نشسته · مثال: abzar/darvaze | ☑ masir_darvaze: `Doc/abzar/chek_nam_kohne.py:27` |
| `nam_kohne_ha` | کجا: چشمِ نامِ قدیم · چیه: فهرستِ نام‌های بازنشسته که هیچ‌جا نباید بمانند · مثال: 216-migration 186-montaghel | ☑ nam_kohne_ha: `Doc/abzar/chek_nam_kohne.py:26` |
| `label_service_gateway` | کجا: ری‌استارت · چیه: نامِ سرویسِ دروازه در launchd · مثال: com.habib.opencode-gateway | ☑ label_service_gateway: `Doc/abzar/restart_service.py:23` |
| `ravesh_restart` | کجا: ری‌استارت · چیه: روشِ مجازِ بالا آوردنِ سرویس · مثال: enable bootout bootstrap | ☑ ravesh_restart: `Doc/abzar/restart_service.py:25` |
| `code_salamat_gateway` | کجا: ری‌استارت · چیه: کدِ HTTPِ سالم برای دروازه · مثال: 200 | ☑ code_salamat_gateway: `Doc/abzar/restart_service.py:24` |
| `gozaresh_service_khabide` | کجا: گزارشِ سرویسِ خفته · چیه: فایلی که وضعیتِ همهٔ سرویس‌های com.habib در آن می‌نشیند · مثال: Doc/service_ha.md | ☑ gozaresh_service_khabide: `Doc/abzar/chek_service_ha.py:18` |
| `workflow` | کجا: تعریف ۳۳ · چیه: ابزارِ Workflow — دو agent در یک اجرا و model روی همان فراخوانی؛ دو claude -p جدا ورک‌فلو نیست | ☑ workflow: `Doc/tarif/33_tarif_workflow_rayegan_v1.md:31` |
| `barge` | کجا: تعریف ۳۵ · چیه: برگه — «مقدار فعلی در برگه»ی کارتِ هاور، ساخته‌شده از خودِ کد | ☑ barge: `claude-host-hook.js:876` |
| `shenasname` | کجا: ریشه · چیه: شناسنامهٔ متغیرها — یک بلوک برای هر متغیر، با اسمِ فارسی و شرطِ باطل | ☑ shenasname: `claude-ui-buttons.js:1001` |
| `kharabkari` | کجا: ریشه · چیه: خرابکاریِ عمدی — همان خط را بشکن؛ اگر قرمز نداد، آزمون خراب است | ☑ kharabkari: `CLAUDE.md:26` |
| `zanjire_azmoon` | کجا: ریشه · چیه: زنجیرهٔ آزمون — test_all.sh؛ همه را اجرا می‌کند، حتی بعد از شکست | ☑ zanjire_azmoon: `test_all.sh:2` |
| `skill` | کجا: ~/.claude/skills · چیه: اسکیل — دستورِ کارِ تکراری که ایجنتِ بعدی می‌خواند | ☑ skill: `mods/hads/hooks/register.js:221` |
| `nazer` | کجا: جفتِ ناظر و مجری · چیه: ناظر — می‌خواند و می‌سنجد و پیام می‌دهد؛ به هیچ فایلی دست نمی‌زند | ☑ nazer: `mods/hads/hooks/register.js:186` |
| `mojri` | کجا: جفتِ ناظر و مجری · چیه: مجری — کارِ اجرایی با اوست و گزارش به ناظر می‌دهد | ☑ mojri: `Doc/tarif/39_gozaresh_hadese_rename_v1.md:3` |
| `darvaze` | کجا: ریشه · چیه: دروازهٔ محلی — 127.0.0.1:50990 که مدل‌ها را به اوپن کد/اوپن‌روتر می‌رساند | ☑ darvaze: `claude-host-hook.js:821` |
| `PISHFARZ_FILE` | کجا: دروازه · چیه: تنها فهرستِ پرووایدرها (`abzar/darvaze/providers.toml`) · مثال: ⟦PISHFARZ_FILE⟧ | ☑ PISHFARZ_FILE: `abzar/darvaze/scripts/opencode_gateway.py:73` |
| `UA_OPENCODE` | کجا: دروازه · چیه: نامِ کلاینتی که به اوپن کد فرستاده می‌شود · مثال: ⟦UA_OPENCODE⟧ | ☑ UA_OPENCODE: `abzar/darvaze/scripts/opencode_gateway.py:147` |
| `APP_BUNDLES` | کجا: رپرِ کلود کد · چیه: نقشهٔ شناسهٔ باندلِ مک به نامِ اپ تا هر تماس بگوید از کدام اپ آمده · مثال: ⟦APP_BUNDLES⟧ | ☑ APP_BUNDLES: `abzar/darvaze/scripts/vscode_opencode_wrapper.py:100` |
| `had_faseleh_kohnagi_s` | کجا: اپِ ClaudeUsage · چیه: چند ثانیه بی‌نوشتن یعنی عدد کهنه است (نویسنده هر ۳۰ ثانیه می‌نویسد) · مثال: 120 | ☑ had_faseleh_kohnagi_s: `apps/claude-usage/swift/Sources/OpenCode.swift:57` |
| `had_fasele` | کجا: هوکِ حدس (mods/hads/hooks/register.js) · چیه: هر چند تماسِ ابزار یک‌بار بخش‌های حدس اجرا شوند · مثال: 50 · صفر = فقط آخرِ نوبت | ☑ had_fasele: `mods/hads/hooks/register.js:868` |
| `bakhsh_fasele` | کجا: هوکِ حدس · چیه: نامِ بخش‌هایی که تریگرِ «هر N ابزار» دارند · مثال: ⟦bakhsh_fasele⟧ | ☑ bakhsh_fasele: `mods/hads/hooks/register.js:866` |
| `bakhsh_fork_vasat` | کجا: هوکِ حدس · چیه: زیرمجموعه‌ای از بخش‌ها که چند تای‌شان با هم یک فورک می‌شوند · مثال: ⟦bakhsh_fork_vasat⟧ | ☑ bakhsh_fork_vasat: `mods/hads/hooks/register.js:867` |
| `kharj_hads_yek_fork_dolar` | کجا: هوکِ حدس · چیه: هزینهٔ یک فورکِ حدس؛ null یعنی قیمتِ آینده را با مدلِ دیگری حدس نزن · مثال: ⟦kharj_hads_yek_fork_dolar⟧ | ☑ kharj_hads_yek_fork_dolar: `mods/hads/hooks/register.js:870` |
| `DOKME_HA_COPILOT` | کجا: نوار بالای کادر چت کپایلوت در وی‌اس‌کد · چیه: فهرست دکمه‌هایی که متن‌شان در خط تازه کادر می‌نشیند و فرستاده نمی‌شود · مثال: ⟦DOKME_HA_COPILOT⟧ | ☑ DOKME_HA_COPILOT: `copilot-rtl.js:5` |
| `NAM_RADIF_COPILOT` | کجا: نوار دکمه‌های کپایلوت · چیه: نام کلاس همان ردیف تا دوبار ساخته نشود · مثال: crtl-copilot-top | ☑ NAM_RADIF_COPILOT: `copilot-rtl.js:103` |
| `NAM_GHALEB_CHAT` | کجا: صفحه وی‌اس‌کد · چیه: انتخابگر پنل چت؛ بیرون از این پنل راست‌چین و دکمه نمی‌نشیند · مثال: .chat-widget | ☑ NAM_GHALEB_CHAT: `copilot-rtl.js:104` |
| `QUEUE_WAIT` | کجا: دروازه · چیه: سقفِ ثانیه‌ای انتظار برای جای هم‌زمانی نوبت · مثال: ⟦QUEUE_WAIT⟧ ثانیه | ☑ QUEUE_WAIT: `abzar/darvaze/scripts/opencode_gateway.py:108` |
| `RETRY_429_MAX` | کجا: دروازه · چیه: بیشترین تلاش دوباره پس از ۴۲۹ · مثال: ⟦RETRY_429_MAX⟧ بار | ☑ RETRY_429_MAX: `abzar/darvaze/scripts/opencode_gateway.py:109` |
| `RETRY_429_WAIT_MAX` | کجا: دروازه · چیه: سقف انتظار پیش از تلاش دوباره پس از ۴۲۹ · مثال: ⟦RETRY_429_WAIT_MAX⟧ ثانیه | ☑ RETRY_429_WAIT_MAX: `abzar/darvaze/scripts/opencode_gateway.py:110` |
| `GATEWAY_AUTH_KEY` | کجا: دروازه · چیه: کلیدِ OpenCode که از Keychain خوانده و فقط در حافظه نگه داشته می‌شود (در فایل نوشته نمی‌شود) · مثال: ⟦GATEWAY_AUTH_KEY⟧ | ☑ GATEWAY_AUTH_KEY: `abzar/darvaze/scripts/opencode_gateway.py:144` |
| `GATEWAY_SESSION` | کجا: دروازه · چیه: شناسهٔ ثابتِ نشستِ دروازه که در هدر x-opencode-session به OpenCode می‌رود · مثال: claude-code-opencode-gateway | ☑ GATEWAY_SESSION: `abzar/darvaze/scripts/opencode_gateway.py:77` |
| `PICKER_CACHE_KEY` | کجا: opencode_picker · چیه: کلیدِ فیلدِ مدل‌ها در فایلِ additionalModelOptionsCacheِ ~/.claude.json · مثال: additionalModelOptionsCache | ☑ PICKER_CACHE_KEY: `abzar/darvaze/scripts/opencode_picker.py:35` |
