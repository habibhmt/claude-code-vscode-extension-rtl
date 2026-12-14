#!/usr/bin/env python3
"""ویرایشِ اتمیکِ پروفایل‌های YAMLِ DSH — درسِ خرابیِ ۱۴ دسامبر ۲۰۲۶.

هر تغییر: قفلِ انحصاری روی فایلِ کنارِ پروفایل، نوشتن در فایلِ موقت، اعتبارسنجی با
YAML (همان پارسرِ ruby)، سپس os.replace. خطای اعتبارسنجی ⇒ فایلِ اصلی دست‌نخورده.
فقط برای مسیرهایی که Ruby YAML می‌خواند؛ اگر اعتبارسنجی مستقل خواستی از
`dsh --profile headless --dump-config` هم استفاده کن.
"""
import fcntl
import os
import subprocess
from pathlib import Path


def atomic_edit(path, transform):
    path = Path(path).expanduser()
    lock = path.with_name(path.name + '.lock')
    with lock.open('a') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        old = path.read_text()
        new = transform(old)
        if new == old:
            return False
        tmp = path.with_name(path.name + '.tmp-atomic')
        tmp.write_text(new)
        try:
            r = subprocess.run(['/opt/homebrew/bin/ruby', '-ryaml', '-e', 'YAML.load_file(ARGV[0])', str(tmp)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise ValueError('YAML نامعتبر: ' + r.stderr.strip()[:500])
            os.replace(tmp, path)
        finally:
            try:
                tmp.unlink()
            except OSError:
                pass
            fcntl.flock(lk, fcntl.LOCK_UN)
    return True
