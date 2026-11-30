#!/usr/bin/env python3
"""تکهٔ ۰۱ (`136-minimal`): نصب، سنجش و برگشتِ پچِ RTL و فونتِ Antigravity IDE.

تعریف: doc/tarif/01_patch_antigravity.md
قانون: فقط `out/main.js` (بی‌چک‌سام در product.json) و سه فایلِ تزریقی کنارش لمس می‌شوند.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import sys

DEFAULT_OUT = Path('/Applications/Antigravity IDE.app/Contents/Resources/app/out')
ASSETS_DIR = Path(__file__).resolve().parent / 'assets'
IMPORT_LINE = "import './antigravity-rtl-main.js';\n"
ASSET_FILES = (
    'antigravity-rtl-main.js',
    'antigravity-rtl-client.js',
    'Vazirmatn-Variable.woff2',
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_write(target: Path, data: bytes) -> None:
    tmp = target.with_name(target.name + '.tmp-rtl')
    tmp.write_bytes(data)
    os.replace(tmp, target)


def check_status(out_dir: Path) -> tuple[bool, list[str]]:
    issues: list[str] = []
    main_js = out_dir / 'main.js'
    if not main_js.exists():
        return False, [f'missing: {main_js}']
    head = main_js.read_bytes()[: len(IMPORT_LINE.encode('utf-8')) + 16].decode('utf-8', 'replace')
    if not head.startswith(IMPORT_LINE):
        issues.append('main.js: import line missing at top')
    for name in ASSET_FILES:
        src = ASSETS_DIR / name
        dst = out_dir / name
        if not src.exists():
            issues.append(f'asset missing in repo: {name}')
        elif not dst.exists():
            issues.append(f'not installed: {name}')
        elif sha256(src) != sha256(dst):
            issues.append(f'drift (hash mismatch): {name}')
    return len(issues) == 0, issues


def install(out_dir: Path) -> int:
    main_js = out_dir / 'main.js'
    bak_js = out_dir / 'main.js.rtl-bak'
    if not main_js.exists():
        print(f'ERROR: {main_js} not found', file=sys.stderr)
        return 1
    for name in ASSET_FILES:
        src = ASSETS_DIR / name
        if not src.exists():
            print(f'ERROR: missing asset {src}', file=sys.stderr)
            return 1
    raw = main_js.read_bytes()
    imp = IMPORT_LINE.encode('utf-8')
    if not raw.startswith(imp):
        # همیشه نسخهٔ خالصِ فعلی (چه نصب اول، چه بعد از آپدیتِ اپ ۱٫۰ → ۲٫۰) در بکاپ ذخیره شود
        atomic_write(bak_js, raw)
        atomic_write(main_js, imp + raw)
    for name in ASSET_FILES:
        src = ASSETS_DIR / name
        dst = out_dir / name
        if not dst.exists() or sha256(src) != sha256(dst):
            atomic_write(dst, src.read_bytes())
    ok, issues = check_status(out_dir)
    if not ok:
        print('INSTALL VERIFY FAILED:', '; '.join(issues), file=sys.stderr)
        return 1
    print(f'OK: Antigravity RTL patch installed in {out_dir}')
    return 0


def uninstall(out_dir: Path) -> int:
    main_js = out_dir / 'main.js'
    bak_js = out_dir / 'main.js.rtl-bak'
    imp = IMPORT_LINE.encode('utf-8')
    if bak_js.exists():
        atomic_write(main_js, bak_js.read_bytes())
        bak_js.unlink()
    elif main_js.exists():
        raw = main_js.read_bytes()
        if raw.startswith(imp):
            atomic_write(main_js, raw[len(imp):])
    for name in ASSET_FILES:
        dst = out_dir / name
        if dst.exists():
            dst.unlink()
    print(f'OK: Antigravity RTL patch removed from {out_dir}')
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Antigravity IDE RTL patch manager (136-minimal)')
    parser.add_argument('cmd', choices=('install', 'status', 'uninstall'))
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT, help='Target app/out directory')
    args = parser.parse_args(argv)
    if args.cmd == 'install':
        return install(args.out)
    if args.cmd == 'uninstall':
        return uninstall(args.out)
    ok, issues = check_status(args.out)
    if ok:
        print(f'OK: patched ({args.out})')
        return 0
    print(f'NOT PATCHED ({args.out}): ' + '; '.join(issues))
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
