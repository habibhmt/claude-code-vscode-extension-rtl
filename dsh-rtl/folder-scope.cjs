// Shared folder scope: deepest configured folder that is a path-prefix of the chat's cwd.
// Boundary respects a slash (`/a/bc` is not under `/a/b`) and a trailing slash on a configured key is ignored.
// Paths are compared after resolving symlinks (realpath) so `/tmp/link/proj` and `/real/proj` are the same project.
// Kept in one place so dsh-rtl storage and the tools policy agree (architectural debt from Gemini's review).
const fs = require('node:fs');

function realPath(p) {
  const raw = String(p || '').replace(/\/+$/, '') || '/';
  try { return fs.realpathSync(raw); } catch { return raw; }
}

function pickFolder(folders, cwd) {
  let best = '';
  let bestPath = null;
  const cwdReal = realPath(cwd);
  for (const p of Object.keys(folders || {})) {
    const pReal = realPath(p);
    const prefix = pReal === '/' ? '' : pReal;
    if ((cwdReal === pReal || cwdReal.startsWith(prefix + '/')) &&
        (bestPath === null || pReal.length > bestPath.length)) {
      best = p;
      bestPath = pReal;
    }
  }
  return best;
}
module.exports = { pickFolder };
