'use strict';

// The «پرووایدرها» tab asks the host, the host asks this file. Kept out of the
// hook so the tree it sends to the panel can be tested without VS Code.

const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const catalog = require('./vscode_model_catalog.cjs');

const FILTER = path.join(ROOT, 'claude-api', 'model-filter.json');
const OPENROUTER = path.join(ROOT, 'claude-api', 'openrouter-catalog.json');
const GATEWAY_MERGED = path.join(ROOT, '.runtime/opencode-go/merged-models.json');
const GATEWAY_PROVIDERS = path.join(ROOT, '.runtime/opencode-go/providers.json');

/** پرووایدرهای دروازه و اینکه در این تب بیایند یا نه — از providers.json.
 *  فایلِ نبود/خراب ⇒ همان گروهِ Asariِ امروز، تا تب خالی نشود. */
function gatewayProviders(file = process.env.CCG_PROVIDERS || GATEWAY_PROVIDERS) {
  try {
    const data = JSON.parse(fs.readFileSync(file, 'utf8'));
    if (data && typeof data === 'object') return data;
  } catch { /* بی‌فایل: fallback */ }
  return { asari: { label: 'Asari', panel: true } };
}

// Anything the panel sends is untrusted: a stray key would end up in the file
// that the model picker reads on every rebuild.
const SAFE = { provider: /^[a-z0-9~._-]{1,40}$/, family: /^[A-Za-z0-9._-]{1,80}$/ };

function families(rows) {
  const seen = new Map();
  for (const row of rows) {
    const hit = seen.get(row.family);
    if (hit) hit.count += 1;
    else seen.set(row.family, { key: row.family, label: row.familyLabel, count: 1 });
  }
  return [...seen.values()];
}

function clean(filter) {
  const source = filter && typeof filter === 'object' ? filter : {};
  const keep = (list, rule) => (Array.isArray(list) ? list : [])
    .filter(x => typeof x === 'string' && rule.test(x));
  return {
    version: 1,
    providers: keep(source.providers, SAFE.provider),
    hiddenFamilies: keep(source.hiddenFamilies, SAFE.family),
  };
}

function view(filter, root = ROOT) {
  // The unfiltered list is the reference: it is what the curated blocks hold today.
  const rows = catalog.modelChoices(undefined, {
    gateway: false,
    filter: { providers: [], hiddenFamilies: [] }, used: new Set(),
  });
  const curated = [
    ['deepseek', 'OpenRouter · DeepSeek', catalog.DEEPSEEK_GROUP],
    ['anthropic', 'OpenRouter · Anthropic', catalog.ANTHROPIC_GROUP],
    ['console', 'Anthropic Console', catalog.CONSOLE_GROUP],
  ].map(([key, label, group]) => {
    const mine = rows.filter(r => r.group === group);
    return { key: 'curated:' + key, label, curated: true, count: mine.length, families: families(mine) };
  });
  let document = { models: [], generated: null, counts: {} };
  try {
    document = JSON.parse(fs.readFileSync(path.join(root, 'claude-api/openrouter-catalog.json'), 'utf8'));
  } catch { /* no catalogue yet: the curated blocks still work */ }
  const byProvider = new Map();
  for (const model of document.models || []) {
    // deepseek and anthropic are already curated above; listing them twice
    // would offer the same models under two switches.
    if (model.provider === 'deepseek' || model.provider === 'anthropic') continue;
    if (!byProvider.has(model.provider)) byProvider.set(model.provider, []);
    byProvider.get(model.provider).push(model);
  }
  const extras = [...byProvider.keys()].sort().map(provider => {
    // یک مدل می‌تواند دو بار در کاتالوگ بیاید (stealth/tinsel-alpha امروز دوتاست)؛
    // شمارشِ تب نباید مدلِ تکراری را دو بار بشمارد.
    const list = [...new Map(byProvider.get(provider)
      .map(m => [m.id || m.value || m.name, m])).values()];
    return {
      key: 'openrouter:' + provider, label: 'OpenRouter · ' + provider, curated: false,
      count: list.length, on: filter.providers.includes(provider),
      families: families(list.map(m => ({ family: m.family, familyLabel: m.name }))),
    };
  });
  // پرووایدرهای دروازه (دادهٔ providers.toml، نه پیشوندِ هاردکد). ردیف‌هایشان
  // همیشه روشن‌اند (تیکِ OpenRouter فقط پرووایدرهای اضافیِ همان کاتالوگ را می‌بندد).
  let gatewayRows = [];
  try {
    // از root بخوان، نه ثابتِ ماژول: وگرنه تابع در پوشهٔ ساختگی آزمون هم
    // فایلِ زندهٔ .runtime را می‌خواند و آزمون‌پذیر نیست (سنجیده ۱۰ دسامبر).
    const merged = JSON.parse(fs.readFileSync(path.join(root, '.runtime/opencode-go/merged-models.json'), 'utf8'));
    gatewayRows = (Array.isArray(merged) ? merged : [])
      .filter(m => m && typeof m.id === 'string');
  } catch { /* بی‌فهرست: گروه با صفر ردیف می‌ماند، منو نمی‌شکند */ }
  const gateway = Object.entries(gatewayProviders())
    .filter(([, block]) => block && block.panel !== false)
    .map(([name, block]) => {
      const mine = gatewayRows.filter(m => m.provider === name);
      return {
        key: name, label: block.label || name, curated: false, gateway: true,
        count: mine.length, on: true,
        families: families(mine.map(m => ({ family: m.id, familyLabel: m.name || m.id }))),
      };
    });
  const hidden = {};
  for (const family of filter.hiddenFamilies) hidden[family] = true;
  return { groups: [...curated, ...gateway, ...extras], filter, hidden,
           generated: document.generated || null, counts: document.counts || {} };
}

function save(filter, file = FILTER) {
  const safe = clean(filter);
  const temporary = file + '.tmp';
  fs.writeFileSync(temporary, JSON.stringify(safe, null, 1) + '\n');
  fs.renameSync(temporary, file);
  return safe;
}

/** One message in, one message out — the shape the webview expects. */
function handle(message, file = FILTER, root = ROOT) {
  const filter = message.type === 'crtl-provider-sabt' ? save(message.filter, file) : catalog.readFilter(file);
  return view(filter, root);
}

module.exports = { view, save, handle, families, clean, FILTER };
