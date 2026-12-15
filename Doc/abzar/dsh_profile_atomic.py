#!/usr/bin/env python3
"""ویرایشِ اتمیکِ پروفایل‌های YAMLِ DSH — درسِ خرابیِ ۱۴ دسامبر ۲۰۲۶.

هر تغییر: قفلِ انحصاری روی فایلِ کنارِ پروفایل، نوشتن در فایلِ موقت با همان مجوزِ
فایل اصلی، fsync، اعتبارسنجی ساختاری (list + بلوک llm-pi-ai) با YAML، سپس os.replace.
خطای هر مرحله ⇒ فایلِ اصلی دست‌نخورده می‌ماند. `!!js` در پروفایل لازم نداریم؛
اعتبارسنجی با Ruby YAML است و برای DSH هم `dsh --profile headless --dump-config` بزن.
"""
import fcntl
import json
import os
import shutil
import subprocess
from pathlib import Path

_RUBY_BIN = shutil.which('ruby') or '/usr/bin/ruby'
_RUBY = (
    "require 'yaml'; require 'json'; d=YAML.safe_load(File.read(ARGV[0]), aliases: true); "
    "abort('not-list') unless d.is_a?(Array); "
    "llm=d.find { |e| e.is_a?(Hash) && e['id']=='llm-pi-ai' }; "
    "abort('llm-pi-ai config/providers missing') unless llm.is_a?(Hash) && llm['config'].is_a?(Hash) && llm['config']['providers'].is_a?(Hash); "
    "puts JSON.generate(d.map { |e| e.is_a?(Hash) ? e['id'] : nil })"
)


def atomic_edit(path, transform, require_ids=('llm-pi-ai',)):
    path = Path(path).expanduser()
    lock = path.with_name(path.name + '.lock')
    st = path.stat()
    with lock.open('a') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        old = path.read_text()
        new = transform(old)
        if new == old:
            return False
        tmp = path.with_name(path.name + '.tmp-atomic')
        with tmp.open('w') as fh:
            fh.write(new)
            fh.flush()
            os.fsync(fh.fileno())
        try:
            os.chmod(tmp, st.st_mode & 0o7777)       # مجوز امنِ فایل (0600) را نگه دار
            r = subprocess.run([_RUBY_BIN, '-e', _RUBY, str(tmp)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise ValueError('YAML نامعتبر: ' + r.stderr.strip()[:500])
            ids = json.loads(r.stdout or '[]')
            missing = [x for x in require_ids if x not in ids]
            if missing:
                raise ValueError('ساختارِ ناقص: id لازم نیست: ' + ', '.join(missing))
            os.replace(tmp, path)
            dfd = os.open(str(path.parent), os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        finally:
            try:
                tmp.unlink()
            except OSError:
                pass
            fcntl.flock(lk, fcntl.LOCK_UN)
    return True
