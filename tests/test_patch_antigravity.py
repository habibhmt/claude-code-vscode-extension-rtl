#!/usr/bin/env python3
"""آزمونِ ایزوله + خرابکاریِ عمدی برای تکهٔ ۰۱ (پچِ Antigravity IDE).
روی پوشهٔ موقت اجرا می‌شود؛ هیچ تماسی با اپِ زنده ندارد.
"""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'antigravity'))
import patch_antigravity as pa


def run() -> int:
    with tempfile.TemporaryDirectory(prefix='agy-rtl-test-') as td:
        out = Path(td)
        orig_main = b'/*! original main */\nconsole.log("ok");\n'
        checksum_file = b'/*! workbench checksum protected */\n'
        (out / 'main.js').write_bytes(orig_main)
        (out / 'workbench.desktop.main.js').write_bytes(checksum_file)

        # 1. پیش از نصب ⇒ status باید قرمز باشد
        ok, _ = pa.check_status(out)
        assert not ok, 'before install must be unpatched'

        # 2. نصبِ اول ⇒ سبز، خطِ import یک‌بار، بکاپ دقیق
        assert pa.install(out) == 0
        ok, issues = pa.check_status(out)
        assert ok, f'after install failed: {issues}'
        assert (out / 'main.js').read_bytes().count(pa.IMPORT_LINE.encode()) == 1
        assert (out / 'main.js.rtl-bak').read_bytes() == orig_main

        # 3. نصبِ تکراری (ادیمپوتنت) ⇒ خطِ import دوبار نیاید و بکاپ خراب نشود
        assert pa.install(out) == 0
        assert (out / 'main.js').read_bytes().count(pa.IMPORT_LINE.encode()) == 1
        assert (out / 'main.js.rtl-bak').read_bytes() == orig_main

        # 4. خرابکاری ۱: شبیه‌سازیِ آپدیتِ اپ (۱٫۰ → ۲٫۰) ⇒ status قرمز، بعد install سبز و بکاپ به ۲٫۰ به‌روز شود
        updated_main = b'/*! updated app main v2.0 */\n'
        (out / 'main.js').write_bytes(updated_main)
        ok, _ = pa.check_status(out)
        assert not ok, 'app update overwrite must be detected by status'
        assert pa.install(out) == 0
        ok, _ = pa.check_status(out)
        assert ok, 're-install after update must heal'
        assert (out / 'main.js.rtl-bak').read_bytes() == updated_main, 'backup must update to v2.0, not stay on v1.0'

        # 5. خرابکاری ۲: دست‌کاریِ کلاینت (drift) ⇒ status قرمز
        (out / 'antigravity-rtl-client.js').write_bytes(b'// tampered')
        ok, issues = pa.check_status(out)
        assert not ok and any('drift' in i for i in issues), f'drift not caught: {issues}'
        assert pa.install(out) == 0

        # 6. مرزِ چک‌سام: فایلِ workbench هرگز دست نخورده باشد
        assert (out / 'workbench.desktop.main.js').read_bytes() == checksum_file

        # 7. uninstall ⇒ برگشتِ بایت‌به‌بایت به نسخهٔ ۲٫۰ (نه ۱٫۰!) و پاک‌شدنِ ۳ فایل
        assert pa.uninstall(out) == 0
        assert (out / 'main.js').read_bytes() == updated_main, 'uninstall must restore v2.0'
        assert not (out / 'main.js.rtl-bak').exists()
        for name in pa.ASSET_FILES:
            assert not (out / name).exists(), f'leftover after uninstall: {name}'

    print('PASS: all 7 checks (including 2 sabotage tests) green')
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
