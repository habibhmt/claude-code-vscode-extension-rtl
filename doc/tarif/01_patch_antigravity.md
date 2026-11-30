# تعریف ۰۱ — پچِ RTL و فونتِ Antigravity IDE (تکهٔ اول)

## هدف
مدیریتِ تمیز، برگشت‌پذیر و خودترمیمِ پچِ راست‌به‌چپ (RTL) و فونتِ وزیرمتن برای `/Applications/Antigravity IDE.app` از داخلِ همین پوشهٔ مینیمال.

## مرزِ کار (چه دست می‌خورد، چه دست نمی‌خورد)
- **می‌نویسد در `.../app/out/`:**
  1. یک خطِ `import './antigravity-rtl-main.js';` در سرِ `out/main.js` (با پشتیبانِ `out/main.js.rtl-bak` پیش از اولین تغییر).
  2. `out/antigravity-rtl-main.js` (قلابِ Electron روی `browser-window-created` برای تزریقِ کلاینت در پنجره‌های چت و ادیتور + ذخیرهٔ تنظیمات در `~/.antigravity-rtl.json`).
  3. `out/antigravity-rtl-client.js` (استایل و منطقِ RTL، فونت، جمع‌وجور، جدولِ پهن، دکمهٔ `RTL: On/Off`).
  4. `out/Vazirmatn-Variable.woff2` (فونتِ فارسی).
- **دست نمی‌زند به:** هیچ‌کدام از ۱۱ فایلِ چک‌سام‌دار در `product.json` (`workbench.desktop.main.js`، `jetskiAgent/main.js`، `main.css` و…).

## قابلیت‌های تکهٔ ۱
- `install` (ادیمپوتنت: چند بار اجرا شود خراب نمی‌کند و بکاپِ اصلی را بازنویسی نمی‌کند).
- `status` / `--check` (گزارش می‌دهد پچ سالم است یا با آپدیتِ اپ پریده).
- `uninstall` (برگرداندنِ `main.js.rtl-bak` و پاک‌کردنِ فایل‌های تزریقی).
- خودترمیمیِ `launchd` روی `WatchPaths` (هر وقت Antigravity آپدیت شد، دوباره پچ بزند).

## باطل می‌شود اگر
1. `install` روی یک پوشهٔ ساختگیِ `out/` دو بار اجرا شود و خطِ `import` دوبار بیاید.
2. `uninstall` نتواند `main.js` را دقیقاً بایت‌به‌بایت به نسخهٔ قبل برگرداند.
3. هر فایلی از لیستِ `checksums` در `product.json` تغییر کند.
4. `codesign --verify --deep --strict "/Applications/Antigravity IDE.app"` خطا بدهد.

## فرمانِ چک
```zsh
python3 tests/test_patch_antigravity.py
```
(پس از ساختِ کد و تست در مرحلهٔ بعد اجرا می‌شود.)
