#!/usr/bin/env python3
"""گاردِ نشتِ اطلاعات هویتی در مستنداتِ Doc/hermes.

سه الگو را می‌گیرد: کد ملی (۱۰ رقم پس از «کد ملی»)، مسیرِ مدارک هویتی
(`/Users/.../shakhsi` یا `~/...`)، و نام + تاریخ تولد در کنارِ «همسر/دختر/پسر».
`--selftest` با نمونهٔ ساختگی ثابت می‌کند گارد قرمز می‌دهد.
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERMES = ROOT / 'Doc' / 'hermes'

PATTERNS = [
    (re.compile(r'کد ملی[^\n]{0,40}[0-9۰-۹]{10}'), 'کد ملی'),
    (re.compile(r'(?:/Users/[^/\s]+|~)/[^\n]{0,20}(?:shakhsi|madarek)'), 'مسیر مدارک هویتی'),
    (re.compile(r'(?:همسر|دختر|پسر)[^\n]{0,40}[\(（][0-9۰-۹]{4}[/-][0-9۰-۹]{1,2}[/-][0-9۰-۹]{1,2}[\)）]'), 'نام و تاریخ تولد'),
]


def scan(text):
    out = []
    for rx, name in PATTERNS:
        for m in rx.finditer(text or ''):
            out.append((name, m.group(0)[:60]))
    return out


def selftest():
    bad = ('کد ملی نمونه ۰۰۱۲۳۴۵۶۷۸ تأیید. مسیر /Users/kasi/shakhsi/madarek-1 و '
           'همسر نمونه (۱۴۰۲/۰۱/۱۴).')
    hits = scan(bad)
    assert len(hits) >= 3, hits
    assert scan('این یک سند سالم است.') == []
    print('hermes pii selftest OK')
    return 0


def main():
    if '--selftest' in sys.argv:
        return selftest()
    bad = []
    for p in sorted(HERMES.rglob('*')):
        if not p.is_file() or p.suffix.lower() in {'.png', '.jpg', '.icns', '.zip'}:
            continue
        try:
            text = p.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        for name, sample in scan(text):
            bad.append((str(p.relative_to(ROOT)), name, sample[:40]))
    if bad:
        print('❌ نشت اطلاعات هویتی در Doc/hermes:')
        for f, name, _ in bad:
            print(f'  {f}: {name}')
        return 1
    print('✅ Doc/hermes: الگوی کد ملی/تاریخ تولد/مسیر مدارک هویتی پیدا نشد.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
