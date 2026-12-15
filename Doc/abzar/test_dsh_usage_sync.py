#!/usr/bin/env python3
"""آزمونِ dsh_usage_sync: ردیفِ تازه از لاگِ DSH ⇒ usage.jsonl، بی تکرار و بی قیمتِ ساختگی."""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsh_usage_sync as sync_mod
from compression import zstd


def assistant(seq, provider, model, input_tokens, output_tokens, time_ms=1_700_000_000_000):
    return json.dumps({
        'type': 'assistant/message', 'seq': seq, 'time': time_ms,
        'data': {'turn': 1, 'step': seq, 'usage': {'inputTokens': input_tokens, 'outputTokens': output_tokens},
                 'message': {'source': {'kind': 'model', 'provider': provider, 'model': model,
                                         'replayState': {'response': {'responseModel': model}}}}},
    })


def write_session(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(zstd.compress(('\n'.join(lines) + '\n').encode()))


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        sessions = root / 'sessions'
        sp = sessions / '--w--' / 'session-test-1' / 'session.v4.jsonl.zstd'
        header = json.dumps({'type': 'session', 'id': 'session-test-1', 'cwd': '/tmp/x'})
        write_session(sp, [header, assistant(3, 'opencode-go', 'deepseek-v4.1-flash', 1000, 500)])
        usage = root / 'usage.jsonl'
        state = root / 'state.json'
        added = sync_mod.sync(sessions_root=sessions, usage=usage, merged=sync_mod.MERGED,
                              providers=sync_mod.PROVIDERS, state_path=state)
        assert added == 1, added
        rows = [json.loads(l) for l in usage.read_text().splitlines()]
        r = rows[0]
        assert r['provider'] == 'opencode' and r['client_harness'] == 'dsh'
        assert r['model'] == 'deepseek-v4.1-flash' and r['input'] == 1000 and r['output'] == 500
        assert abs(r['list_cost'] - 0.00045) < 1e-12, r['list_cost']
        assert r['session_id'] == 'session-test-1' and r['masir_workspace'] == '/tmp/x'
        assert r['session_id'] and r['req_id']

        # بارِ دوم همان فایل ⇒ هیچ ردیفِ تازه‌ای (نه تکرار)
        assert sync_mod.sync(sessions_root=sessions, usage=usage, merged=sync_mod.MERGED,
                             providers=sync_mod.PROVIDERS, state_path=state) == 0

        # رخدادِ تازه در همان فایل + یک مدلِ Asari
        with sp.open('rb') as f:
            old = zstd.decompress(f.read()).decode()
        write_session(sp, old.splitlines() + [assistant(4, 'asari', 'deepseek-v4.1-flash-1214', 1000, 500)])
        assert sync_mod.sync(sessions_root=sessions, usage=usage, merged=sync_mod.MERGED,
                             providers=sync_mod.PROVIDERS, state_path=state) == 1
        rows = [json.loads(l) for l in usage.read_text().splitlines()]
        assert rows[-1]['provider'] == 'asari' and abs(rows[-1]['list_cost'] - 0.00105) < 1e-12

        # مدلِ ناشناخته ⇒ list_cost null (نه صفر)
        sp2 = sessions / '--w--' / 'session-test-2' / 'session.v4.jsonl.zstd'
        write_session(sp2, [json.dumps({'type': 'session', 'id': 'session-test-2', 'cwd': '/tmp/y'}),
                            assistant(2, 'opencode-go', 'unknown-model', 100, 100)])
        sync_mod.sync(sessions_root=sessions, usage=usage, merged=sync_mod.MERGED,
                      providers=sync_mod.PROVIDERS, state_path=state)
        assert json.loads(usage.read_text().splitlines()[-1])['list_cost'] is None

        # کرش بین append و ذخیرهٔ state: نشانهٔ pending + stateِ کهنه ⇒ همان ردیف دوباره نوشته نشود
        old_state = state.read_text()
        before_rows = len(usage.read_text().splitlines())
        with sp.open('rb') as f:
            cur = zstd.decompress(f.read()).decode()
        write_session(sp, cur.splitlines() + [assistant(5, 'opencode-go', 'deepseek-v4.1-flash', 1000, 500)])
        assert sync_mod.sync(sessions_root=sessions, usage=usage, merged=sync_mod.MERGED,
                             providers=sync_mod.PROVIDERS, state_path=state) == 1
        assert len(usage.read_text().splitlines()) == before_rows + 1
        state.write_text(old_state)                                  # مثلِ کرش پیش از replace
        Path(str(state) + '.pending').write_text('pending\n')
        assert sync_mod.sync(sessions_root=sessions, usage=usage, merged=sync_mod.MERGED,
                             providers=sync_mod.PROVIDERS, state_path=state) == 0
        assert len(usage.read_text().splitlines()) == before_rows + 1
        assert not Path(str(state) + '.pending').exists()
    print('dsh usage sync OK: opencode-go + asari + no-duplicate + unknown-null + crash-idempotent')


if __name__ == '__main__':
    main()
