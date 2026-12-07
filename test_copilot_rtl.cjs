// پچ راست‌چین کپایلوت: دکمه‌ها متن را در خط تازه می‌گذارند و Enter نمی‌زنند،
// و اسکریپت نصب روی یک workbench ساختگی یک‌بار و دوباره، همان یک لینک را می‌گذارد.
const {chromium} = require('playwright');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');

const REPO = __dirname;
const css = fs.readFileSync(path.join(REPO, 'copilot-rtl.css'), 'utf8');
const js = fs.readFileSync(path.join(REPO, 'copilot-rtl.js'), 'utf8');
assert.match(css, /\.chat-widget/);
assert.match(css, /direction:\s*rtl/);
assert.match(css, /Vazirmatn/);
assert.match(css, /unicode-bidi:\s*isolate/);
assert.match(css, /direction:\s*ltr !important/);
assert.equal(js.includes("key: 'Enter'") || js.includes('key:"Enter"'), false);

const dok = JSON.parse(fs.readFileSync(path.join(REPO, 'dokme_ha.json'), 'utf8'));
const labels = dok.commands.filter(c => c.text).map(c => c.label);
const texts = Object.fromEntries(dok.commands.filter(c => c.text).map(c => [c.label, c.text]));

function patchFixture() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'copilot-wb-'));
  const html = '<!DOCTYPE html><html><head>\n<link rel="stylesheet" href="../../../workbench/workbench.desktop.main.css">\n</head><body>\n<script src="./workbench.js" type="module"></script>\n</body></html>\n';
  fs.writeFileSync(path.join(dir, 'workbench.html'), html);
  const env = Object.assign({}, process.env, {COPILOT_WB: dir});
  const run = (args) => execFileSync('bash', [path.join(REPO, 'fix-rtl-copilot.sh')].concat(args || []), {env, encoding: 'utf8'});
  run();
  run();
  const out = fs.readFileSync(path.join(dir, 'workbench.html'), 'utf8');
  assert.equal((out.match(/copilot-rtl\.css/g) || []).length, 1);
  assert.equal((out.match(/copilot-rtl\.js/g) || []).length, 1);
  assert.equal(fs.existsSync(path.join(dir, 'copilot-rtl.css')), true);
  run(['--revert']);
  const back = fs.readFileSync(path.join(dir, 'workbench.html'), 'utf8');
  assert.equal(back.includes('copilot-rtl'), false);
  assert.equal(fs.existsSync(path.join(dir, 'copilot-rtl.js')), false);
  fs.rmSync(dir, {recursive: true, force: true});
}
patchFixture();

const pageHtml = `<!doctype html><body>
<div class="chat-widget" id="a">
  <div class="interactive-input-part">
    <div class="interactive-input-editor"><textarea class="inputarea"></textarea></div>
  </div>
</div>
<div class="chat-widget" id="b">
  <div class="interactive-input-part">
    <div class="interactive-input-editor"><textarea class="inputarea"></textarea></div>
  </div>
</div>
</body>`;

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: true
  });
  const out = {};
  try {
    const p = await browser.newPage();
    await p.setContent(pageHtml);
    await p.addScriptTag({content: js});
    await p.waitForSelector('#a .crtl-copilot-top .crtl-btn');
    out.rows = await p.locator('.crtl-copilot-top').count();
    out.labels = await p.locator('#a .crtl-btn').allTextContents();
    assert.equal(out.rows, 2);
    assert.deepEqual(out.labels, labels);
    await p.locator('#a textarea').evaluate(el => {
      el.addEventListener('keydown', e => { if (e.key === 'Enter') window.__enters = (window.__enters || 0) + 1; });
    });
    const click = (name) => p.locator('#a .crtl-btn', {hasText: name}).click();
    await click('ناظر');
    out.first = await p.locator('#a textarea').inputValue();
    assert.equal(out.first, texts['ناظر']);
    await click('ساده');
    out.second = await p.locator('#a textarea').inputValue();
    assert.equal(out.second, texts['ناظر'] + '\n' + texts['ساده']);
    await p.locator('#a textarea').fill('');
    await click('h-on');
    out.hads = await p.locator('#a textarea').inputValue();
    assert.equal(out.hads, '/hads on');
    await p.locator('#a textarea').fill('');
    for (const name of labels) await click(name);
    out.submitted = await p.evaluate(() => window.__enters || 0);
    assert.equal(out.submitted, 0);
    out.other = await p.locator('#b textarea').inputValue();
    assert.equal(out.other, '');
    console.log(JSON.stringify({rows: out.rows, topCount: out.labels.length, hads: out.hads, submitted: out.submitted, secondHasNewline: out.second.includes('\n')}));
  } finally {
    await browser.close();
  }
})().catch(err => { console.error(err); process.exit(1); });
