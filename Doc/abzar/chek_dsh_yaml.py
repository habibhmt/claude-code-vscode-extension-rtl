#!/usr/bin/env python3
"""گاردِ YAML پروفایل‌های DSH — بعد از خرابیِ ۱۴ دسامبر ۲۰۲۶ با برشِ خطیِ اسکریپتِ خودم (i=start به‌جای i=0).

هر دو پروفایل `desktop` و `headless` باید با YAML خوانده شوند، بلوکِ `llm-pi-ai`
داشته باشند، و مدل‌های Asari در پروفایلِ desktop ورودیِ image داشته باشند.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(os.environ.get('DSH_HOME') or Path.home() / '.dsh')
RUBY = shutil.which('ruby') or '/usr/bin/ruby'
RUBY_CODE = (
    "require 'yaml'; require 'json'; "
    "d=YAML.safe_load(File.read(ARGV[0]), aliases: true); abort('not-array') unless d.is_a?(Array); "
    "ds=d.select { |x| x.is_a?(Hash) && x['id']=='llm-pi-ai' }; "
    "e=ds.first; pv=e.is_a?(Hash) && e['config'].is_a?(Hash) ? e['config']['providers'] : nil; "
    "ms=pv.is_a?(Hash) && pv['asari'].is_a?(Hash) && pv['asari']['models'].is_a?(Array) ? pv['asari']['models'] : []; "
    "puts JSON.generate({ids: d.map { |x| x.is_a?(Hash) ? x['id'] : nil }, llmCount: ds.length, "
    "asari: ms.map { |m| {id: m.is_a?(Hash) ? m['id'] : nil, image: m.is_a?(Hash) && m['input'].is_a?(Array) && m['input'].include?('image')} } })"
)


def check_profile(profile):
    path = HOME / 'profiles' / profile / 'cordis.patch.yml'
    if not path.exists():
        print(f'❌ {profile}: فایل نیست — {path}')
        return False
    proc = subprocess.run([RUBY, '-e', RUBY_CODE, str(path)], capture_output=True, text=True)
    if proc.returncode != 0:
        print(f'❌ {profile}: YAML نمی‌خواند — {proc.stderr.strip()[:300]}')
        return False
    try:
        parsed = json.loads(proc.stdout)
        ids = parsed.get('ids', [])
        asari = parsed.get('asari', [])
        llm_count = parsed.get('llmCount', 0)
    except Exception as err:
        print(f'❌ {profile}: خروجیِ پارسر خراب است — {err}')
        return False
    if llm_count != 1:
        print(f'❌ {profile}: باید دقیقاً یک بلوکِ llm-pi-ai باشد (count={llm_count})')
        return False
    if not asari or not all(m.get('image') for m in asari):
        print(f'❌ {profile}: مدل‌های Asari image ندارند: {asari}')
        return False
    print(f'✅ {profile}: YAML سالم، {len(ids)} ورودی · llm-pi-ai · {len(asari)} مدلِ Asari با image')
    return True


def main():
    ok = all(check_profile(p) for p in ('desktop', 'headless'))
    print('dsh yaml OK' if ok else 'dsh yaml FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
