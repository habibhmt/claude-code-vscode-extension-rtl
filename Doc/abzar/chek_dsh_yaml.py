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
    "d=YAML.load_file(ARGV[0]); abort('not-array') unless d.is_a?(Array); "
    "puts JSON.generate(d.map { |e| e.is_a?(Hash) ? e['id'] : nil })"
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
        ids = json.loads(proc.stdout)
    except Exception as err:
        print(f'❌ {profile}: خروجیِ پارسر خراب است — {err}')
        return False
    if 'llm-pi-ai' not in ids:
        print(f'❌ {profile}: بلوکِ llm-pi-ai نیست (idها: {ids[:5]})')
        return False
    print(f'✅ {profile}: YAML سالم، {len(ids)} ورودی، llm-pi-ai هست')
    if profile == 'desktop':
        text = path.read_text()
        m = re.search(r'^      asari:\n(.*?)(?=^      \S)', text, re.M | re.S)
        block = m.group(1) if m else ''
        models = len(re.findall(r'^          - id:', block, re.M))
        images = len(re.findall(r'^              - image$', block, re.M))
        if models == 0 or images < models:
            print(f'❌ desktop: از {models} مدلِ Asari فقط {images} تا image دارند')
            return False
        print(f'✅ desktop: هر {models} مدلِ Asari ورودیِ image دارد')
    return True


def main():
    ok = all(check_profile(p) for p in ('desktop', 'headless'))
    print('dsh yaml OK' if ok else 'dsh yaml FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
