#!/usr/bin/env python3
"""سنجشِ اصولیِ همهٔ اپ‌ها و هارنس‌ها — پیش از آنکه خطا به حبیب برسد.

حبیب ۲۵ نوامبر ۲۰۲۶ ۱۳:۲۵ «چرا یه کار اصولی نمیکنی» · ۱۳:۲۸ «کار اصولی برای همه
پرووایدر ها همه اپ ها» + نام‌بردنِ خودش: دیپ‌سیک هارنس · هرمس دسکتاپ · هرمس وب ·
اوپن کد دسکتاپ · اوپن کد اکستنشنِ VS Code.

برای **هر** اپ دو چیز سنجیده می‌شود — چون دو جور خطا داریم:

  الف) اپی که **از دروازهٔ ما رد می‌شود**: نامِ پرووایدرش رزروشده نباشد، آدرسش
       `50990` باشد، و سرآیندِ `X-Harness` بفرستد.
  ب) اپی که از دروازه رد **نمی‌شود**: این عیب نیست، ولی باید **صریح معلوم** باشد
       که پولش کجا می‌رود — نه اینکه بی‌خبر از جای دیگری هزینه کند.

هیچ کلیدی چاپ نمی‌شود — فقط وجود/نبود.

اجرا:
  python3 Doc/abzar/chek_harness_ha.py
  python3 Doc/abzar/chek_harness_ha.py --json
کدِ خروج: ۰ همه سالم · ۱ ایراد هست · ۲ خطای استفاده
"""
import json
import os
import re
import sys

NAMAYE_REZERV = {'opencode', 'zen', 'claude', 'claude-code', 'qwen-portal', 'qwen-cli',
                 'hf', 'huggingface', 'aigateway', 'vercel'}
PORTE_DARVAZE = '50990'
HELP = __doc__


def khane(m):
    return os.path.expanduser(m)


def khandan(m):
    try:
        return open(khane(m), encoding='utf-8', errors='replace').read()
    except OSError:
        return None


def yaftan(t, *pat):
    for p in pat:
        mm = re.search(p, t, re.M)
        if mm:
            return mm.group(1)
    return None


_ASARI_DAR_DARVAZE = []  # نتیجهٔ همین اجرا؛ دروازه یک بار پرسیده می‌شود نه ۴ بار

def asari_dar_darvaze():
    """آیا مدلِ Asari در کاتالوگِ زندهٔ دروازه هست؟ (حبیب ۹ دسامبر ۲۰۲۶:
    «عین اوپن‌گت که همه‌جا هست، اینم باید همه‌جا باشه»). فقط بله/خیر؛ نه قیمت."""
    if _ASARI_DAR_DARVAZE:
        return _ASARI_DAR_DARVAZE[0]
    import time
    import urllib.request
    # سه تلاش: یک کندیِ لحظه‌ایِ دروازه نباید «جواب نداد» را جعل کند
    # (سنجیده ۱۰ دسامبر: یک بار جمعِ ایرادها=۱ شد و بلافاصله بعد ۰).
    data = None
    for _ in range(3):
        try:
            with urllib.request.urlopen('http://127.0.0.1:50990/local/models.json',
                                        timeout=5) as r:
                data = json.load(r)
            break
        except Exception:
            time.sleep(0.5)
    if data is None:
        return None
    rows = data.get('models') if isinstance(data, dict) else data
    out = any(str(x.get('id', '')).startswith('asari/') for x in (rows or [])
              if isinstance(x, dict))
    _ASARI_DAR_DARVAZE.append(out)
    return out


# ── الف) اپ‌هایی که از دروازه رد می‌شوند ──────────────────────────────────────

def hermes_cli():
    t = khandan('~/.hermes/config.yaml')
    if t is None:
        return ['~/.hermes/config.yaml نیست'], {}
    bad = []
    m = re.search(r'^model:\s*\n((?:  .*\n)+)', t, re.M)
    if not m:
        return ['بلوکِ model پیدا نشد'], {}
    blok = m.group(1)
    prov = yaftan(blok, r'^  provider:\s*(\S+)')
    addr = yaftan(blok, r'^  base_url:\s*(\S+)')
    key = yaftan(blok, r'^  key_env:\s*(\S+)')
    if prov in NAMAYE_REZERV:
        bad.append(f'نامِ رزروشده در model.provider: «{prov}» ⇒ هرمس به سرویسِ خودش می‌برد (۴۰۱)')
    if addr and PORTE_DARVAZE not in addr:
        bad.append(f'آدرس دروازه نیست: {addr}')
    if addr and PORTE_DARVAZE in addr:
        envt = khandan('~/.hermes/.env') or ''
        if not key:
            bad.append('از دروازه رد می‌شود ولی key_env ندارد')
        elif key not in envt and key not in os.environ:
            bad.append(f'کلیدِ محیطی تعریف نشده: {key}')
    asari = asari_dar_darvaze() if addr and PORTE_DARVAZE in addr else None
    if asari is None:
        bad.append('دروازهٔ 50990 جواب نداد؛ کاتالوگ سنجیده نشد (سبزِ کور ممنوع)')
    elif asari is False:
        bad.append('مدلِ asari در کاتالوگِ دروازه نیست (منوی مدل‌ها ناقص)')
    return bad, {'provider': prov, 'base_url': addr, 'asari': asari}


def hermes_desktop():
    """اپِ دسکتاپ و وب همان `~/.hermes/config.yaml` را می‌خوانند."""
    bad, info = hermes_cli()
    if not os.path.exists(khane('/Applications/Hermes.app')):
        return ['Hermes.app نصب نیست'], info
    return [b for b in bad], {**info, 'manba': 'همان config.yaml'}


def hermes_web():
    import urllib.request
    try:
        with urllib.request.urlopen('http://127.0.0.1:7711/', timeout=5) as r:
            code = r.status
    except Exception:
        code = 0
    return ([] if code == 200 else [f'داشبورد ۷۷۱۱ جواب نمی‌دهد (کد {code})']), {'http': code}


def claude_code():
    t = khandan('~/.claude/claude_env.sh')
    if t is None:
        return ['~/.claude/claude_env.sh نیست'], {}
    addr = yaftan(t, r'ANTHROPIC_BASE_URL="?([^"\n]+)"?')
    bad = []
    if addr and PORTE_DARVAZE not in addr:
        bad.append(f'آدرس دروازه نیست: {addr}')
    if 'X-Harness' not in t:
        bad.append('سرآیندِ X-Harness نیست ⇒ دروازه ۴۰۰ می‌دهد')
    asari = asari_dar_darvaze()
    if asari is None:
        bad.append('دروازهٔ 50990 جواب نداد؛ کاتالوگ سنجیده نشد (سبزِ کور ممنوع)')
    elif asari is False:
        bad.append('مدلِ asari در کاتالوگِ دروازه نیست (منوی مدل‌ها ناقص)')
    return bad, {'base_url': addr, 'asari': asari}


def claude_extension():
    """اکستنشنِ VS Code همان محیط را از `claude_env.sh` می‌گیرد."""
    bad, info = claude_code()
    d = khane('~/.vscode/extensions')
    dirs = [x for x in os.listdir(d) if x.startswith('anthropic.claude-code')] if os.path.isdir(d) else []
    if not dirs:
        return ['اکستنشنِ کلود کد در VS Code نصب نیست'], info
    return bad, {**info, 'afzune': dirs[0]}


# ── ب) اپ‌هایی که از دروازه رد نمی‌شوند (باید مسیرِ پول صریح باشد) ────────────

def _opencode_config_check():
    """opencode.json: دروازه نباشد، asariِ مستقیم باشد."""
    cfg = khandan('~/.config/opencode/opencode.json')
    if not cfg:
        return ['~/.config/opencode/opencode.json نیست'], {}
    # پارسِ واقعیِ JSON، نه جست‌وجوی زیررشته‌ای (بازبینی Gemini): «darvaze» یا آدرس در هر جای متن نباید رد/تأیید جعلی بسازد
    try:
        data = json.loads(cfg)
    except ValueError:
        return ['~/.config/opencode/opencode.json JSON نامعتبر است'], {}
    prov = data.get('provider') if isinstance(data, dict) else None
    prov = prov if isinstance(prov, dict) else {}
    darvaze = False
    for name, blok in prov.items():
        if 'darvaze' in str(name).lower() or 'gateway' in str(name).lower():
            darvaze = True
        if isinstance(blok, dict):
            base = str(((blok.get('options') or {}) if isinstance(blok.get('options'), dict) else {}).get('baseURL') or '')
            if str(PORTE_DARVAZE) in base or '127.0.0.1' in base:
                darvaze = True
    bad = []
    if darvaze:
        bad.append('پرووایدرِ دروازه/محلی دوباره در ~/.config/opencode/opencode.json هست')
    asari_blok = prov.get('asari') if isinstance(prov.get('asari'), dict) else {}
    asari_base = str(((asari_blok.get('options') or {}) if isinstance(asari_blok.get('options'), dict) else {}).get('baseURL') or '')
    asari = 'api.asari.ai/api/v1/serving' in asari_base
    if not asari:
        bad.append('پرووایدرِ مستقیمِ asari (api.asari.ai) در ~/.config/opencode/opencode.json نیست')
    return bad, {'darvaze_dar_config': darvaze, 'asari_mostaghim': asari}


def opencode_cli():
    t = khandan('~/.local/bin/opencode')
    if t is None:
        return ['~/.local/bin/opencode نیست'], {}
    # حبیب ۱۴ دسامبر ۲۲:۴۲ و ۲۲:۵۶: دروازهٔ محلی از OpenCode برداشته شد و به‌جایش
    # پرووایدرِ مستقیمِ asari (api.asari.ai، پروتکل OpenAI) در opencode.json نشست.
    # این‌جا هم نبودِ دروازه و هم بودنِ asariِ مستقیم سنجیده می‌شود.
    bad, info = _opencode_config_check()
    if bad:
        return bad, info
    if 'OPENROUTER_API_KEY' in t:
        return [], {'masir_pool': 'openrouter', **info}
    if 'opencode.ai' in t:
        return [], {'masir_pool': 'opencode.ai', **info}
    return ['مسیرِ پولش معلوم نیست (نه OpenRouter نه opencode.ai)'], info


def opencode_desktop():
    if not os.path.exists(khane('/Applications/OpenCode.app')):
        return ['OpenCode.app نصب نیست'], {}
    c = khane('~/.config/opencode')
    if not os.path.isdir(c):
        return ['~/.config/opencode نیست'], {}
    # فقط خودِ opencode.json سنجیده می‌شود، نه بکاپ‌ها (…bak-*) یا probe:
    # قبلاً همان بکاپ‌ها «وجودِ asari» را جعل می‌کردند (سنجیده ۱۰ دسامبر).
    bad, info = _opencode_config_check()
    if bad:
        return bad, info
    return [], {'masir_pool': 'مستقیم به Asari (api.asari.ai — بدون دروازه)', **info}


def opencode_extension():
    d = khane('~/.vscode/extensions')
    dirs = [x for x in os.listdir(d) if x.startswith('sst-dev.opencode')] if os.path.isdir(d) else []
    if not dirs:
        return ['اکستنشنِ اوپن کد در VS Code نصب نیست'], {}
    return [], {'afzune': dirs[0], 'masir_pool': 'با CLIِ اوپن کد یکی است'}


def codex():
    t = khandan('~/.codex/config.toml')
    if t is None:
        return ['~/.codex/config.toml نیست'], {}
    model = yaftan(t, r'^model\s*=\s*"([^"]+)"')
    bad = [] if model else ['مدل تعیین نشده']
    prov = '[model_providers.asari]' in t
    prof = os.path.exists(khane('~/.codex/asari.config.toml'))
    if not prov:
        bad.append('پرووایدرِ asari در ~/.codex/config.toml نیست')
    if not prof:
        bad.append('پروفایلِ ~/.codex/asari.config.toml نیست')
    if 'habib-claude-asari' not in (khandan('~/.zshrc') or ''):
        bad.append('رَپرِ codex کلیدِ Asari را از Keychain نمی‌خواند')
    return bad, {'model': model, 'asari_provider': prov, 'asari_profile': prof}


def dsh():
    bad, info = [], {}
    cred = khandan('~/.dsh/.credentials.yaml')
    if cred is None:
        bad.append('~/.dsh/.credentials.yaml نیست')
    else:
        info['credentials'] = 'deepseek-account-platform' if 'deepseek-account-platform' in cred else '—'
        if info['credentials'] == '—':
            bad.append('حسابِ پیش‌فرضِ دیپ‌سیک پیدا نشد')
    env = khandan('~/.dsh/.env') or ''
    info['openrouter'] = 'OPENROUTER_API_KEY' in env
    if not info['openrouter']:
        bad.append('کلیدِ جانشینِ OpenRouter تعریف نشده')
    patch = khandan('~/.dsh/profiles/desktop/cordis.patch.yml') or ''
    # خطِ کامنت‌شده نباید «هست» را جعل کند (سنجیده ۱۰ دسامبر ۲۰۲۶).
    info['asari'] = bool(re.search(r'^\s*[^#\n]*api\.asari\.ai', patch, re.M))
    if not info['asari']:
        bad.append('Asari در پروفایلِ desktop ِ DSH نیست')
    info['asari_key'] = bool(re.search(r'^ASARI_API_KEY=\S+', env, re.M))
    if not info['asari_key']:
        bad.append('ASARI_API_KEY در ~/.dsh/.env نیست')
    return bad, {**info, 'masir_pool': 'حسابِ دیپ‌سیک (از دروازهٔ ما رد نمی‌شود)'}


def dsh_headless():
    """پروفایلِ headless جدا از desktop است؛ نبودش با یک پیامِ «سالم» پنهان می‌شد."""
    bad, info = [], {}
    patch = khandan('~/.dsh/profiles/headless/cordis.patch.yml') or ''
    info['asari'] = bool(re.search(r'^\s*[^#\n]*api\.asari\.ai', patch, re.M))
    if not info['asari']:
        bad.append('Asari در پروفایلِ headless ِ DSH نیست')
    env = khandan('~/.dsh/.env') or ''
    info['asari_key'] = bool(re.search(r'^ASARI_API_KEY=\S+', env, re.M))
    if not info['asari_key']:
        bad.append('ASARI_API_KEY در ~/.dsh/.env نیست')
    return bad, info


def dsh_fork():
    # فورک یک زمان نصب بود؛ حالا اپِ رسمی هم همان ~/.dsh را می‌خواند. هر کدام نصب باشد کافی است.
    for nom in ('/Applications/DeepSeek Harness (fork).app', '/Applications/DeepSeek Harness.app'):
        p = khane(nom)
        if os.path.exists(p):
            return [], {'manba': 'همان ~/.dsh', 'app': os.path.basename(nom)}
    return ['اپِ DeepSeek Harness نصب نیست (نه fork و نه رسمی)'], {}


def ori():
    t = khandan('~/.ori/config.json')
    if t is None:
        return ['~/.ori/config.json نیست'], {}
    mode = yaftan(t, r'"loginMode"\s*:\s*"([^"]+)"')
    return ([] if mode else ['loginMode ندارد']), {'loginMode': mode}


def cursor():
    t = khandan('~/.cursor/cli-config.json')
    if t is None:
        return ['~/.cursor/cli-config.json نیست'], {}
    model = yaftan(t, r'"modelId"\s*:\s*"([^"]+)"')
    return ([] if model else ['modelId ندارد']), {
        'modelId': model,
        'asari': 'دستی — CLIِ Cursor آدرس/کلیدِ سفارشی نمی‌پذیرد (۹ دسامبر)'}


HARNESS_HA = [
    ('کلود کد CLI', claude_code),
    ('کلود کد اکستنشن', claude_extension),
    ('هرمس CLI', hermes_cli),
    ('هرمس دسکتاپ', hermes_desktop),
    ('هرمس وب', hermes_web),
    ('اوپن کد CLI', opencode_cli),
    ('اوپن کد دسکتاپ', opencode_desktop),
    ('اوپن کد اکستنشن', opencode_extension),
    ('دیپ‌سیک هارنس', dsh),
    ('دیپ‌سیک هارنس headless', dsh_headless),
    ('دیپ‌سیک فورک', dsh_fork),
    ('codex', codex),
    ('ori', ori),
    ('cursor', cursor),
]


def main():
    args = sys.argv[1:]
    if '--help' in args or '-h' in args:
        print(HELP)
        return 0
    natije, kol = {}, 0
    for nom, tabe in HARNESS_HA:
        bad, info = tabe()
        natije[nom] = {'bad': bad, **info}
        kol += len(bad)
    if '--json' in args:
        print(json.dumps({'harness': natije, 'bad': kol}, ensure_ascii=False, indent=1))
        return 0 if not kol else 1
    for nom, _ in HARNESS_HA:
        d = dict(natije[nom])
        bad = d.pop('bad', [])
        vasf = ' · '.join(f'{k}={v}' for k, v in d.items()) or '—'
        print(('❌ ' if bad else '✅ ') + f'{nom:20s} {vasf}')
        for b in bad:
            print('       ' + b)
    print(f'\nجمعِ ایرادها: {kol}' + ('' if kol else ' — همهٔ اپ‌ها و هارنس‌ها سالم'))
    return 0 if not kol else 1


if __name__ == '__main__':
    sys.exit(main())
