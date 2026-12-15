// Shared folder scope: deepest configured folder that is a path-prefix of the chat's cwd.
// Boundary respects a slash (`/a/bc` is not under `/a/b`) and a trailing slash on a configured key is ignored.
// Kept in one place so dsh-rtl storage and the tools policy agree (architectural debt from Gemini's review).
function pickFolder(folders, cwd) {
  let best = '';
  const pathText = String(cwd || '');
  for (const p of Object.keys(folders || {})) {
    const base = p.replace(/\/$/, '');
    if ((pathText === p || pathText.startsWith(base + '/')) && p.length > best.length) best = p;
  }
  return best;
}
module.exports = { pickFolder };
