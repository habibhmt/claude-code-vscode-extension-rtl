# تعریف ۰۲ — قراردادِ هر تکهٔ جدید + قفلِ کامیت

> ثبت‌شده: ۳۰ نوامبر ۲۰۲۶ · حبیب: «بزن» (پس از دو دورِ بررسیِ نظرِ ایجنتِ دوم)
> جایگزین می‌کند ادعای قبلیِ «کشفِ خودکارِ تست‌ها» را: `tests/run_all.py` **از قبل** با `glob('test_*.py')` خودکار است (خطِ ۹) — چیزی برای ساختن نبود، پس از این تعریف حذف شد.

## هدف

هر تکهٔ تازه (تکهٔ دوم، سوم، …) با **همان شکلِ تکهٔ اول** بساخته شود تا هیچ تکه‌ای با سلیقهٔ جدا وارد نشود و هیچ‌کس مجبور نشود کدِ تکه‌های قبلی را دست بزند.

## قرارداد — هر تکهٔ جدید باید این ۵ چیز را داشته باشد

| # | شرط | معیارِ سنجش (مدرک) |
|---|---|---|
| ۱ | **سه فرمانِ یکسان:** `install` · `status` · `uninstall` | `python3 antigravity/patch_antigravity.py --help` ⇒ `usage: … {install,status,uninstall}` |
| ۲ | **هیچ عدد/مسیر/نامِ هاردکد داخلِ کد نباشد** — همه در `barge/barge.toml` با کامنتِ همان خط | `grep -rnE "^[A-Z][A-Z0-9_]+ *= *['\"/(]" --include='*.py' . \| grep -vE '^(\./)?tests/'` باید خالی باشد |
| ۳ | **کارتِ شناسنامه برای هر کلید** در `doc/shenasname_motaghayerha.toml` (yani · meghdar · chera · noe · ozv · tarif · jaye) | `python3 tests/test_motaghayerha.py` ⇒ `PASS` |
| ۴ | **تستِ خودش** با نامِ `tests/test_<take>.py` — خودکار در `run_all.py` پیدا می‌شود | `python3 tests/run_all.py` ⇒ `SUMMARY: … 0 failed` |
| ۵ | **سازگاری با پایتونِ ۳٫۹** (مک) و ۳٫۱۵ — بدونِ سینتکسِ تازه‌تر از ۳٫۹ | قفلِ کامیت هر دو را اجرا می‌کند |

## قفلِ کامیت (همین تکه ساخته شد)

| چیز | مقدار |
|---|---|
| فایل | `scripts/githooks/pre-commit` (اجرایی) |
| فعال‌سازی | `git config core.hooksPath scripts/githooks` |
| چه می‌کند | `tests/run_all.py` را با هر پایتونِ یکتای ماشین اجرا می‌کند؛ قرمز ⇒ کامیت بسته با کدِ ۱ |
| چند پایتون واقعاً پیدا شد | **۳ تا** (سنجیده، نه حدس): `/usr/bin/python3` = ۳٫۹٫۶ · `/opt/homebrew/bin/python3` = ۳٫۱۵٫۲ · `/usr/local/bin/python3` = ۳٫۱۲٫۸ |
| هزینه | سنجیده با `time`، ۵ نمونه: **۰٫۷۶ · ۱٫۰۷ · ۱٫۳۶ · ۱٫۶۸ · ۲٫۱۱ ثانیه** — عدد ثابت نیست و به بارِ ماشین بستگی دارد (نه عددِ تک‌نقطه‌ای) |
| نکتهٔ مهم | تنظیمِ `core.hooksPath` **محلیِ همین کلون** است و با `git push` نمی‌رود ⇐ در هر کلونِ تازه باید یک بار اجرا شود |
| `--no-verify` | **ممنوع** |

## باطل می‌شود اگر

1. **قفل بی‌صدا از کار بیفتد** — مثلاً بیتِ اجرای `pre-commit` برداشته شود یا `core.hooksPath` خالی شود؛ در آن حالت کامیتِ قرمز هم قبول می‌شود.
2. **تکهٔ تازه‌ای بدونِ سه فرمان یا با ثابتِ هاردکد اضافه شود.**
3. **تست روی یکی از پایتون‌های ماشین قرمز باشد ولی کامیت رد شود** (یعنی قفل بقیه را اجرا نمی‌کند).

## فرمانِ چک

```zsh
cd ~/1-MY-WORK/136th-day-fix-rtl-claude-minimal
test -x scripts/githooks/pre-commit && echo "EXEC: ok" || echo "EXEC: خیر"
git config --get core.hooksPath
python3 tests/run_all.py
grep -rnE "^[A-Z][A-Z0-9_]+ *= *['\"/(]" --include='*.py' . | grep -vE '^(\./)?tests/' || echo "HARDCODE: ok (خالی)"
```

⚠️ دو تله در همین یک خط، که هر دو در آزمون گرفته شدند:
- **کوتیشنِ `--include`**: بدونِ کوتیشن، zsh خودش `*.py` را باز می‌کند و grep با خطا برمی‌گردد ⇒ خروجی خالیِ کاذب («سبزِ دروغ»).
- **رقم در نامِ ثابت**: الگوی اولیه `^[A-Z_]` اسمی مثل `TAKE_2_DIR` را نمی‌گرفت؛ اصلاح شد به `^[A-Z][A-Z0-9_]+`.

آزمونِ خرابکاریِ قفل (در کپیِ موقت تا مخزنِ اصلی کثیف نشود):

```zsh
T=$(mktemp -d) && git clone -q --no-hardlinks . "$T/repo" && cp -R scripts "$T/repo/" \
  && git -C "$T/repo" config core.hooksPath scripts/githooks \
  && git -C "$T/repo" config user.name test && git -C "$T/repo" config user.email t@t \
  && chmod +x "$T/repo/scripts/githooks/pre-commit" \
  && echo 'raise SystemExit(1)' > "$T/repo/tests/test_zz_kharab.py" \
  && git -C "$T/repo" add -A \
  && (git -C "$T/repo" commit -qm kharab; echo "قرمز ⇒ exit=$?") \
  && rm "$T/repo/tests/test_zz_kharab.py" \
  && git -C "$T/repo" add -A \
  && (git -C "$T/repo" commit -qm salem; echo "سالم ⇒ exit=$?")
```
انتظار: قرمز ⇒ `exit=1` · سالم ⇒ `exit=0`.

## مدرکِ آزمونِ خرابکاری (۳۰ نوامبر ۲۰۲۶، اجراشده در `mktemp -d`)

| خرابکاریِ عمدی | نتیجهٔ واقعی | حکم |
|---|---|---|
| تستِ عمداً قرمز (`raise SystemExit(1)`) | کامیت رد شد · `exit=1` · پیام: «✗ قفلِ کامیت: تست با /usr/bin/python3 (Python 3.9.6) قرمز شد» | ✅ قفل زنده است |
| همان کامیت بدونِ تستِ خراب | کامیت قبول · `exit=0` · سه پایتون `2 passed, 0 failed` | ✅ قفل بیهوده نمی‌بندد |
| `chmod -x` روی قلاب | گیت خودش هشدار داد: `hook was ignored because it's not set as executable` و کامیت قبول شد · `exit=0` | ✅ اثبات شد چرا بیتِ اجرا حیاتی است |
| ثابتِ هاردکدِ عمدی در کد (`TAKE_2_DIR = '/Applications/Fake.app'`) | با الگوی درست پیدا شد؛ با الگوی اولیه **پیدا نمی‌شد** | ✅ الگو اصلاح شد |
