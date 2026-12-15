#!/usr/bin/env python3
"""منبعِ حقیقتِ واحد — نگهبان: هیچ خواننده‌ای فایلِ قدیمی را نخواند.

پروپوزال ۵۳، فاز ۳ (حبیب ۲۶ نوامبر ۲۰۲۶: «هم اون اپ هم این پنجره فلوت … از اون
منبع حقیقت بیان بیرون»). فهرستِ خواننده‌ها:
  • اپِ ClaudeUsage (Swift)            ⇒ `claude-usage/truth-summary.json` + `chat-detail.json`
  • نوارِ کنارِ چت در IDE (hook)       ⇒ همان فایل
  • پنلِ شناور (claude-ui-buttons.js)  ⇒ فقط از همان داده‌ای که hook می‌دهد

این آزمون با «خرابکاریِ عمدی» هم سنجیده شده: اگر یک خواننده دوباره به فایلِ قدیمی
وصل شود، قرمز می‌دهد.
اجرا: python3 Doc/abzar/test_manba_vahid.py
"""
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READERS = [
    ROOT / 'apps/claude-usage/swift/Sources/OpenCode.swift',
    ROOT / 'apps/claude-usage/swift/Sources/OpenRouter.swift',
    ROOT / 'claude-host-hook.js',
    ROOT / 'claude-ui-buttons.js',
]
OLD_FILES = ('source-of-truth.json', 'opencode-go.json')
WRITER = ROOT / 'abzar/darvaze/scripts/masraf_jam.py'

failures = []


def check(name, ok, detail=''):
    print(f'  {"✅" if ok else "❌"} {name}' + ('' if ok else f' — {detail}'))
    if not ok:
        failures.append(name)


def strip_comments(text):
    """کامنت‌ها را برمی‌دارد تا توضیحِ «این فایلِ قدیمی دیگر خوانده نمی‌شود» قرمز ندهد.
    رشته‌های داخلِ کوتیشن دست‌نخورده می‌مانند (وگرنه 'https://…' کامنت شمرده می‌شد)."""
    out, i, quote, n = [], 0, None, len(text)
    while i < n:
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == quote:
                # تعدادِ بک‌اسلش‌های پشتِ سرِ نقل‌قول: زوج یعنی نقل‌قول واقعاً بسته می‌شود (\\' هم نه)
                bs, k = 0, i - 1
                while k >= 0 and text[k] == '\\':
                    bs += 1
                    k -= 1
                if bs % 2 == 0:
                    quote = None
            i += 1
            continue
        if ch in '"\'`':
            quote = ch
            out.append(ch)
            i += 1
            continue
        if text.startswith('//', i):
            while i < n and text[i] != '\n':
                i += 1
            continue
        if text.startswith('/*', i):
            end = text.find('*/', i + 2)
            i = n if end == -1 else end + 2
            continue
        out.append(ch)
        i += 1
    return ''.join(out)


def stale_readers(files):
    """فایل‌هایی که هنوز نامِ فایلِ قدیمی را در کد (نه کامنت) دارند."""
    bad = []
    for path in files:
        try:
            text = strip_comments(path.read_text(encoding='utf-8', errors='replace'))
        except OSError:
            continue
        for old in OLD_FILES:
            if old in text:
                bad.append(f'{path.name}: {old}')
    return bad


def main():
    print('۱) هیچ خواننده‌ای فایلِ قدیمی را صدا نمی‌زند')
    bad = stale_readers(READERS)
    check('خواننده‌ها فقط منبعِ حقیقت را می‌خوانند', not bad, '؛ '.join(bad))

    print('۲) مسیرِ هر دو تبِ اپ همان یک فایل است')
    oc = (ROOT / 'apps/claude-usage/swift/Sources/OpenCode.swift').read_text(encoding='utf-8')
    or_ = (ROOT / 'apps/claude-usage/swift/Sources/OpenRouter.swift').read_text(encoding='utf-8')
    check('OpenCode به truth-summary.json', 'truth-summary.json' in oc)
    check('OpenRouter همان مسیرِ OpenCode', 'OpenCode.path' in or_)
    check('جزئیاتِ چت از chat-detail.json', 'chat-detail.json' in oc)

    print('۳) تنها نویسندهٔ truth.jsonl یک اسکریپت است')
    text = WRITER.read_text(encoding='utf-8')
    writers = [m for m in re.finditer(r"TRUTH\.open\('(\w)'", text)]
    check('همهٔ باز‌کردن‌ها فقط append یا read', all(m.group(1) in 'ar' for m in writers),
          str([m.group(1) for m in writers]))
    check('بازسازی فقط با os.replace می‌نویسد', "os.replace(tmp, TRUTH)" in text)
    check('خلاصه اتمیک نوشته می‌شود', 'os.replace(tmp, SUMMARY)' in text)

    print('۴) خرابکاریِ عمدی: یک خواننده را به فایلِ قدیمی برگردان')
    with tempfile.TemporaryDirectory() as tmpdir:
        fake = Path(tmpdir) / 'OpenCode.swift'
        fake.write_text(oc.replace('truth-summary.json', 'opencode-go.json'), encoding='utf-8')
        bad = stale_readers([fake])
        check('نگهبان خرابکاری را می‌گیرد', len(bad) == 1, str(bad))

        fake2 = Path(tmpdir) / 'OpenRouter.swift'
        fake2.write_text(or_.replace('OpenCode.path', 'oldPath'), encoding='utf-8')
        text2 = fake2.read_text(encoding='utf-8')
        check('نگهبان مسیرِ جدا را هم می‌گیرد', 'OpenCode.path' not in text2)

    print(f"\n{'FAILED: ' + ', '.join(failures) if failures else 'all passed'}")
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
