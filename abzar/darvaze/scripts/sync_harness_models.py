#!/usr/bin/env python3
"""هم‌گام‌کردنِ کش مدلِ هارنس‌ها با فهرستِ دروازه + نوتیفِ مک برای مدلِ تازه.

منبع فقط `/local/models.json` دروازه است (که خودش merged-models.json را از
providers.toml می‌سازد). این اسکریپت:
  ۱) کشِ هرمس (`~/.hermes/provider_models_cache.json`) را برای هر کلیدی که به
     دروازه اشاره می‌کند بازنویسی می‌کند — با یک بکاپ در هر اجرا.
  ۲) شناسه‌های تازه را با `.runtime/opencode-go/model-seen.json` مقایسه می‌کند و
     برای هر «تازه» یک نوتیفِ مک می‌فرستد (بارِ اول فقط «دیده شد»، بی نوتیف).
  ۳) مدلِ تنظیم‌شدهٔ کانفیگ‌های بیرونِ گیت (Codex/DSH/هرمس) را اگر در فهرست نبود
     نوتیف می‌کند؛ هیچ کانفیگی را خودکار عوض نمی‌کند.

هیچ کلیدی خوانده/چاپ نمی‌شود؛ فقط شناسه و نامِ پرووایدر.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
# مسیرها با env قابلِ تغییرند تا آزمون روی فایلِ موقت کار کند و به کشِ واقعی
# دست نزند (همان الگوی CCG_PINS در افزونه).
MERGED_FILE = Path(os.environ.get('DARVAZE_MERGED_FILE')
                   or ROOT / '.runtime/opencode-go/merged-models.json')
SEEN = Path(os.environ.get('DARVAZE_SEEN_FILE')
            or ROOT / '.runtime/opencode-go/model-seen.json')
HERMES = Path(os.environ.get('DARVAZE_HERMES_CACHE')
              or Path.home() / '.hermes/provider_models_cache.json')
LOG = Path(os.environ.get('DARVAZE_CATALOG_LOG')
           or Path.home() / 'Library/Logs/darvaze-catalog.log')
GATEWAY = os.environ.get('DARVAZE_GATEWAY_URL', 'http://127.0.0.1:50990/local/models.json')
NO_NOTIFY = os.environ.get('DARVAZE_NO_NOTIFY') == '1'
# کانفیگ‌هایی که فقط یک مدلِ انتخاب‌شده دارند؛ فقط برای هشدار خوانده می‌شوند.
CONFIGS = [Path.home() / '.codex/asari.config.toml',
           Path.home() / '.hermes/config.yaml',
           *(Path.home() / '.dsh/profiles').glob('*/cordis.patch.yml')]
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def log(message):
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, 'a', encoding='utf8') as handle:
            handle.write(f'{time.strftime("%Y-%m-%dT%H:%M:%S")} {message}\n')
    except OSError:
        pass
    print(message)


def merged_rows():
    try:
        with OPENER.open(GATEWAY, timeout=15) as response:
            data = json.loads(response.read())
        rows = data.get('models') if isinstance(data, dict) else data
        if isinstance(rows, list) and rows:
            return rows
        log('هشدار: دروازه فهرستِ خالی داد؛ فایلِ merged خوانده می‌شود')
    except (OSError, ValueError, urllib.error.URLError) as error:
        log(f'هشدار: دروازه جواب نداد ({type(error).__name__})؛ فایلِ merged خوانده می‌شود')
    try:
        rows = json.loads(MERGED_FILE.read_text(encoding='utf8'))
        return rows if isinstance(rows, list) else []
    except (OSError, ValueError):
        return []


def sync_hermes(ids):
    """کشِ هرمس را برای کلیدهای دروازه تازه می‌کند؛ بی فایل ⇒ کاری نیست."""
    try:
        data = json.loads(HERMES.read_text(encoding='utf8'))
    except (OSError, ValueError):
        log('هرمس: کشی نیست، دست نمی‌زنم')
        return 0
    if not isinstance(data, dict):
        return 0
    changed = 0
    for key, block in data.items():
        if '127.0.0.1:50990' not in key or not isinstance(block, dict):
            continue
        if block.get('models') != ids:
            block['models'] = list(ids)
            block['at'] = time.time()
            changed += 1
    if not changed:
        return 0
    backup = HERMES.with_name(HERMES.name + '.bak-' + time.strftime('%Y%m%d'))
    try:
        shutil.copy2(HERMES, backup)
        temporary = HERMES.with_name(HERMES.name + '.tmp')
        temporary.write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')
        os.replace(temporary, HERMES)
        log(f'هرمس: {changed} کلیدِ دروازه تازه شد؛ بکاپ {backup.name}')
    except OSError as error:
        log(f'هرمس: نوشتن نشد ({error})')
        return 0
    return changed


def notify(title, message):
    if NO_NOTIFY:
        log(f'نوتیف (خاموش برای آزمون): {title} — {message}')
        return
    # نقلِ‌قول و بک‌اسلش برای AppleScript امن شود.
    safe = message.replace('\\', '\\\\').replace('"', '\\"')
    script = f'display notification "{safe}" with title "{title}" sound name "Glass"'
    try:
        subprocess.run(['osascript', '-e', script], check=False, timeout=10)
    except (OSError, subprocess.SubprocessError) as error:
        log(f'نوتیف: نشد ({error})')


def main():
    rows = merged_rows()
    if not rows:
        log('هیچ ردیفی نبود؛ خروج ۱')
        return 1
    ids = [r['id'] for r in rows if isinstance(r, dict) and isinstance(r.get('id'), str)]
    providers = {}
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get('provider'), str):
            providers.setdefault(row['provider'], 0)
            providers[row['provider']] += 1
    sync_hermes(ids)

    try:
        seen = json.loads(SEEN.read_text(encoding='utf8'))
        known = set(seen.get('ids') or [])
        first = False
    except (OSError, ValueError):
        known, first = set(), True
    fresh = [i for i in ids if i not in known]
    if first:
        log(f'بارِ اول: {len(ids)} شناسه «دیده شد»؛ بی نوتیف')
    elif fresh:
        names = ', '.join(sorted({r.get('provider', '?') for r in rows
                                  if r.get('id') in set(fresh)}))
        shown = '، '.join(fresh[:3]) + (' …' if len(fresh) > 3 else '')
        notify('دروازهٔ ۱۳۶ — مدل تازه',
               f'{len(fresh)} مدل تازه از {names}: {shown}')
        log(f'نوتیف: {len(fresh)} تازه ({names}): {", ".join(fresh[:10])}')
    else:
        log('مدلِ تازه‌ای نیست')
    try:
        SEEN.parent.mkdir(parents=True, exist_ok=True)
        SEEN.write_text(json.dumps({'ids': ids, 'at': time.time()}, ensure_ascii=False))
    except OSError as error:
        log(f'seen نوشته نشد ({error})')

    # مدلِ تنظیم‌شده در کانفیگ‌های تک‌مدلی اگر ناپدید شده باشد، فقط هشدار.
    bare = {i.split('/', 1)[-1] for i in ids} | set(ids)
    missing = []
    for path in CONFIGS:
        try:
            text = path.read_text(encoding='utf8', errors='replace')
        except OSError:
            continue
        for line in text.splitlines():
            if 'asari/' not in line:
                continue
            token = line.split('asari/', 1)[1]
            for sep in (' ', '\t', ':', ',', '"', "'", '}'):
                token = token.split(sep, 1)[0]
            token = token.strip()
            if token and token not in bare and f'asari/{token}' not in ids:
                missing.append(f'{path.name}: asari/{token}')
    if missing:
        notify('دروازهٔ ۱۳۶ — مدلِ تنظیم‌شده پیدا نشد', '؛ '.join(missing[:3]))
        log('مدلِ تنظیم‌شده پیدا نشد: ' + '؛ '.join(missing))
    log(f'پایان: {len(ids)} شناسه · پرووایدرها {providers}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
