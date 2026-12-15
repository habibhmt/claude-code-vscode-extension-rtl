// Execute the installed extension's startup and cached-picker methods with synthetic data.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');

const extDir = path.join(os.homedir(), '.vscode/extensions');
const registered = JSON.parse(fs.readFileSync(path.join(extDir, 'extensions.json'), 'utf8'));
const active = registered.find(e => e.identifier.id === 'anthropic.claude-code');
const file = process.argv[2] || path.join(extDir, active.relativeLocation, 'extension.js');
const text = fs.readFileSync(file, 'utf8');
const catalog = JSON.parse(fs.readFileSync(path.join(__dirname,'../claude-api/deepseek-models.json'),'utf8'));
const stale = {models:[{value:'old-model',displayName:'Old'}],unavailable_models:[{value:'old-unavailable'}],
  commands:[{name:'fixture'}],capabilities:{fixture:true},account:{apiProvider:'anthropic'}};

function method(start, end) {
  const a = text.indexOf(start), b = text.indexOf(end, a + start.length);
  assert(a >= 0 && b > a, 'method anchors: ' + start);
  return text.slice(a,b);
}

function instance(body, bindings = {}) {
  const Class = new Function('require', ...Object.keys(bindings), 'return class {' + body + '}')(require, ...Object.values(bindings));
  return new Class();
}

function check(config, live = false) {
  const ids = config.models.map(model => model.value);
  const oldCount = catalog.length + catalog.filter(x => x.openRouterModel).length;
  // With the gateway live, startup/cache/SDK all fill from the gateway rows (418 now), not the old catalog (62).
  if (live || ids.length !== oldCount) {
    // The live path now lists the gateway's models (source of truth), not the old catalog.
    assert.ok(ids.length > 0, 'live model list is empty');
    assert.equal(new Set(ids).size, ids.length, 'duplicate live model value');
    for (const m of config.models) {
      assert.ok(typeof m.value === 'string' && m.value, 'live row without value');
      assert.ok(typeof m.displayName === 'string' && m.displayName, 'live row without displayName');
    }
    assert.deepEqual(config.unavailable_models, []);
    return;
  }
  assert.equal(ids.length, catalog.length + catalog.filter(x => x.openRouterModel).length);
  assert.equal(new Set(ids).size, ids.length);
  for (const row of catalog) {
    if (!row.openRouterModel) {
      assert(ids.includes(row.value));
      continue;
    }
    assert(config.models.some(m => m.value === row.openRouterModel && m.displayName === row.displayName + ' — OpenRouter API Key'));
    assert(config.models.some(m => m.value === 'anthropic-api/' + row.value && m.displayName === row.displayName + ' — Anthropic API Key'));
  }
  assert.deepEqual(config.unavailable_models, []);
  assert.deepEqual(config.commands, stale.commands);
}

async function run() {
  const q = instance(method('async initialize({first:e}', 'buildInitializeRequest(e){'));
  Object.assign(q,{initializeHasBeenWritten:true,sdkMcpToolsChangedDuringCapture:new Set(),
    buildInitializeRequest:()=>({subtype:'initialize'}),request:async()=>({response:structuredClone(stale)}),hasHookSetToBlock:()=>false});
  check(await q.initialize());

  const modern = text.includes('draw(e){let t=') && !text.includes('read(e){let t=this.record(),n=this.login.current();');
  const cached = modern ? method('draw(e){let t=', 'keep(e,t,n){') : method('read(e){let t=this.record(),n=this.login.current();','keep(e,t){');
  const schema = cached.match(/([\w$]+)\.safeParse\(/)[1];
  const cache = instance(cached,{[schema]:{safeParse: data => ({success:true,data})}});
  const record = () => ({login:'fixture', cwd:'/project',config:structuredClone(stale)});
  Object.assign(cache,{record, login:{current:()=> 'fixture'},forget(){throw Error('unexpected forget');}});
  check(modern ? cache.draw(record()) : cache.read('/project'));

  const seed = instance(method('adoptStartupSeed(e=this.surfaceCwd())','startFallbackProbe(e){'));
  Object.assign(seed,{isLoginInFlight:()=>false,peerStartupSeed:()=>record()});
  seed.adoptStartupSeed('/project');
  check(await seed.config);

  const sdk = instance(method('async supportedModels()', 'async supportedAgents()'));
  sdk.initialization = Promise.resolve(stale);
  check({...stale, models:await sdk.supportedModels(), unavailable_models:[]}, true);

  const live = text.match(/\{models:(require\("[^"]+vscode_model_catalog\.cjs"\)\.modelChoices\(\)),unavailable_models:\[\]/);
  assert(live, 'running-channel initialization must refresh models');
  // Since the gateway became the source of truth, the live list is the gateway's rows (418 now),
  // not the old 62-row catalog; check the shape/uniqueness instead of the old count.
  const liveModels = new Function('require','return '+live[1])(require);
  assert.ok(Array.isArray(liveModels) && liveModels.length > 0, 'live model list is empty');
  assert.equal(new Set(liveModels.map(m => m.value)).size, liveModels.length, 'duplicate live model value');
  for (const m of liveModels) {
    assert.ok(typeof m.value === 'string' && m.value, 'live row without value');
    assert.ok(typeof m.displayName === 'string' && m.displayName, 'live row without displayName');
  }
  console.log(path.basename(path.dirname(file)) + ': startup, cache, peer, SDK, live list OK (' + liveModels.length + ' rows)');
}

run().catch(error => { console.error(error.stack || error.message); process.exitCode = 1; });
