#!/usr/bin/env node
/**
 * audit-dsh-css — ممیزیِ فقط‌خواندنیِ CSSِ نصب‌شدهٔ DSH (app.asar) برایِ RTL.
 *
 * چرا: نامِ کلاس‌های CSS-module در هر آپدیت عوض می‌شود (kiGsTW_، HtuFrW_، …).
 * این ابزار بدونِ باز کردن/dump کردنِ asar، همهٔ فایل‌های CSSِ نصب را می‌خواند و
 * نقاطِ شکستِ RTL را گزارش می‌کند: position-anchor / anchor()، text-align: left،
 * margin-left: auto، قواعدِ مخصوصِ darwin و اینکه زیررشته‌های [class*="_…"] که
 * افزونه‌های خودمان (dsh-rtl و dsh-nav) به آن‌ها تکیه کرده‌اند هنوز در CSSِ
 * نصب‌شده پیدا می‌شوند یا نه. هشِ سخت‌کدشده (tWMzGW_ و مانندِ آن) هم گرفته می‌شود.
 *
 * اجرا:  node dsh-rtl/tools/audit-dsh-css.mjs [--json] [--check]
 *   --json   خروجیِ ماشین‌خوان
 *   --check  اگر زیررشتهٔ گم‌شده یا هشِ مرده پیدا شد، کدِ ۱ برگردان
 *
 * فقط می‌خواند؛ هیچ فایلی را تغییر نمی‌دهد و نیازی به نصب/اجرای DSH ندارد.
 * برای خواندنِ داخلِ app.asar از همان Electronِ نصب‌شده با ELECTRON_RUN_AS_NODE=1
 * استفاده می‌کند (fs معمولی Node داخلِ asar را نمی‌بیند).
 */
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '../..')

export function findInstall() {
  const fromEnv = process.env.DSH_INSTALL_DIR
  if (fromEnv) return fromEnv
  const candidates = [
    '/Applications/DeepSeek Harness.app/Contents/Resources/app.asar/dsh/node_modules/@deepseek-ai/dsh',
    path.join(process.env.HOME || '', 'Applications/DeepSeek Harness.app/Contents/Resources/app.asar/dsh/node_modules/@deepseek-ai/dsh'),
  ]
  for (const c of candidates) if (fs.existsSync(c)) return c
  return null
}

function findNode() {
  if (process.env.DSH_NODE_EXECUTABLE) return process.env.DSH_NODE_EXECUTABLE
  const c = '/Applications/DeepSeek Harness.app/Contents/MacOS/DeepSeek Harness'
  return fs.existsSync(c) ? c : null
}

/** ایندکسِ CSSِ نصب‌شده را با Electron (آگاه به asar) می‌سازد. */
export function readDshCss(installDir) {
  const exe = findNode()
  if (!exe) throw new Error('DSH_NODE_EXECUTABLE پیدا نشد')
  const script = `
    const fs=require('fs'), path=require('path');
    const install=${JSON.stringify(installDir)};
    const root=path.join(install,'..','..','@deepseek-ai');
    const out={version:null, files:0, anchors:[], positionArea:0, anchorName:0, positionTry:0, lefts:0, leftFiles:[], marginLeftAuto:0, marginLeftAutoFiles:[], darwin:0, darwinFiles:[], classes:[]};
    try { out.version=JSON.parse(fs.readFileSync(path.join(install,'package.json'),'utf8')).version } catch(e){}
    const classes=new Set();
    const cssFiles=[];
    function walk(dir, depth){
      if(depth>5) return;
      let ents; try{ents=fs.readdirSync(dir,{withFileTypes:true})}catch(e){return}
      for(const e of ents){
        const p=path.join(dir,e.name);
        if(e.isDirectory()){
          if(['node_modules','lib','dist','docs','test','tests','.git'].includes(e.name)) continue;
          walk(p, depth+1);
        } else if(/\\.css$/i.test(e.name)){
          let size=0; try{size=fs.statSync(p).size}catch(e){continue}
          if(size>1500000) continue;
          cssFiles.push(p);
        }
      }
    }
    walk(root,0);
    for(const p of cssFiles){
      let s; try{s=fs.readFileSync(p,'utf8')}catch(e){continue}
      out.files++;
      const rel=p.replace(root+'/','');
      for(const m of s.matchAll(/\\.(-?[_a-zA-Z][_a-zA-Z0-9-]*)/g)){
        classes.add(m[1]); // هم نامِ اصلیِ CSS-module (در src/*.css) و هم هش‌دار (اگر بود)
      }
      const lines=s.split('\\n');
      lines.forEach((ln,i)=>{
        if(/position-anchor\\s*:/.test(ln)) out.anchors.push({file:rel,line:i+1,text:ln.trim().slice(0,160)});
        if(/position-area\\s*:/.test(ln)) out.positionArea++;
        if(/anchor-name\\s*:/.test(ln)) out.anchorName++;
        if(/@position-try\\b/.test(ln)) out.positionTry++;
        if(/text-align\\s*:\\s*left/.test(ln)) out.lefts++;
        if(/margin-left\\s*:\\s*auto/.test(ln)){out.marginLeftAuto++; if(out.marginLeftAutoFiles.length<12 && !out.marginLeftAutoFiles.includes(rel)) out.marginLeftAutoFiles.push(rel)}
        if(/data-platform[^\\n]{0,20}darwin/.test(ln)) out.darwin++;
      });
      if(/text-align\\s*:\\s*left/.test(s) && out.leftFiles.length<20) out.leftFiles.push(rel);
      if(/data-platform[^\\n]{0,20}darwin/.test(s) && out.darwinFiles.length<12) out.darwinFiles.push(rel);
    }
    out.classes=[...classes];
    process.stdout.write(JSON.stringify(out));
  `
  const r = spawnSync(exe, ['-e', script], {
    env: { ...process.env, ELECTRON_RUN_AS_NODE: '1' },
    encoding: 'utf8', maxBuffer: 128 * 1024 * 1024, timeout: 90000,
  })
  if (r.error) throw r.error
  if (r.status !== 0) throw new Error('خواندنِ asar ناموفق: ' + String(r.stderr || '').slice(-500))
  return JSON.parse(r.stdout)
}

/** زیررشته‌های [class*="_…"] در CSSِ افزونه‌های خودمان + هش‌های ۶حرفیِ سخت‌کدشده. */
export function pluginSelectors() {
  const files = ['dsh-rtl/client.js', 'dsh-nav/client.js']
  const suffixes = new Set()
  const hashes = []
  for (const rel of files) {
    let s; try { s = fs.readFileSync(path.join(ROOT, rel), 'utf8') } catch { continue }
    for (const m of s.matchAll(/\[class\*="_([A-Za-z0-9]+)"\]/g)) suffixes.add(m[1])
    // هشِ CSS-module: پیشوندی با حداقل ۶ نویسه که بعدش _ و نامِ کلاس بیاید (مثلِ tWMzGW_text)
    // هشِ واقعیِ CSS-module: پیشوندِ ۶‌نویسه‌ایِ ترکیبِ حرف بزرگ و کوچک،
    // مثلِ tWMzGW_text یا kiGsTW_crumb — نه ثابت‌های UPPER_CASE یا session_send.
    for (const m of s.matchAll(/\b((?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[A-Z])[A-Za-z0-9]{6})_([a-z][A-Za-z0-9]*)\b/g)) {
      const tok = m[0]
      if (!hashes.includes(tok)) hashes.push(tok)
    }
  }
  return { suffixes: [...suffixes], hashes }
}

export function audit() {
  const install = findInstall()
  if (!install) throw new Error('نصبِ DSH پیدا نشد (DSH_INSTALL_DIR را ست کن)')
  const css = readDshCss(install)
  const classes = css.classes || []
  const ours = pluginSelectors()
  // نام کلاس در CSS منبع بدون هش است (مثلاً .crumb)؛ مقایسهٔ دقیق، نه includes
  const classSet = new Set(classes)
  const missing = ours.suffixes.filter((suf) => !classSet.has(suf))
  const liveHashes = ours.hashes.filter((h) => classes.includes(h))
  const deadHashes = ours.hashes.filter((h) => !classes.includes(h))
  return {
    install, version: css.version, cssFiles: css.files,
    anchors: css.anchors, positionArea: css.positionArea || 0, anchorName: css.anchorName || 0, positionTry: css.positionTry || 0, lefts: css.lefts, leftFiles: css.leftFiles,
    marginLeftAuto: css.marginLeftAuto, marginLeftAutoFiles: css.marginLeftAutoFiles,
    darwin: css.darwin, darwinFiles: css.darwinFiles,
    checkedSuffixes: ours.suffixes.length, missingSuffixes: missing,
    hardcodedHashes: ours.hashes.length, liveHashes, deadHashes,
  }
}

function printHuman(a) {
  console.log(`DSH ${a.version} — ${a.cssFiles} فایل CSS در نصب\n`)
  console.log('position-anchor / anchor(): ' + a.anchors.length)
  for (const x of a.anchors.slice(0, 30)) console.log(`  ${x.file}:${x.line}  ${x.text}`)
  if (a.anchors.length > 30) console.log(`  … ${a.anchors.length - 30} موردِ دیگر`)
  console.log(`position-area: ${a.positionArea} · anchor-name: ${a.anchorName} · @position-try: ${a.positionTry}`)
  console.log(`\ntext-align: left → ${a.lefts} بار در ${a.leftFiles.length} فایلِ نمونه:`)
  for (const f of a.leftFiles.slice(0, 12)) console.log('  ' + f)
  console.log(`\nmargin-left: auto → ${a.marginLeftAuto} بار (نمونه: ${a.marginLeftAutoFiles.slice(0, 6).join(', ')})`)
  console.log(`darwin-check → ${a.darwin} بار (نمونه: ${a.darwinFiles.slice(0, 6).join(', ')})\n`)
  console.log(`زیررشته‌های [class*="_…"] در dsh-rtl/dsh-nav: ${a.checkedSuffixes}؛ گم‌شده در این نسخه: ${a.missingSuffixes.length}`)
  if (a.missingSuffixes.length) console.log('  ' + a.missingSuffixes.join(', '))
  console.log(`هش‌های سخت‌کدشدهٔ CSS-module: ${a.hardcodedHashes}؛ زنده: ${a.liveHashes.length}؛ مرده: ${a.deadHashes.length}`)
  if (a.deadHashes.length) console.log('  ' + a.deadHashes.slice(0, 20).join(', '))
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)
if (isMain) {
  try {
    const a = audit()
    if (process.argv.includes('--json')) console.log(JSON.stringify(a, null, 2))
    else printHuman(a)
    if (process.argv.includes('--check') && (a.missingSuffixes.length || a.deadHashes.length)) process.exit(1)
  } catch (e) {
    console.error('audit-dsh-css: ' + (e && e.message ? e.message : e))
    process.exit(2)
  }
}
