// The family files are copies of Site__Health's, byte for byte, at the hashes Semgrep attested and the health
// conductor sent (Site__Health 7c73a03, 16 Dec 2026; before that 3b60e77). A change to any of them is a new copy with new pins, never an edit.
// Every page that loads the family stylesheet must allow its fonts (font-src 'self'), and no page may run a script.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const PINS = {
  'family.json': '06db6865c4921ebbaef68ad96ce7dcb910bab4f65eb6214cc6b877afd8fdb8a4',
  'health-family.css': '74939987f5257e38b41e9545583fa2ba53df7ce7ca0682db7cf6fbea22ba29c6',
  'health-family.mjs': '282ad6929e2d03b08c6cc59c3ca73f3754983c30538f86d41ccc05c3f06b8fea',
  'fonts/DMSans_400Regular.woff': '526a747ed43de2b823a6678ca214cb691be0a75b9ed8fc40cd92e8809b881427',
  'fonts/DMSans_700Bold.woff': '0d9f38fa8d524dacae577263afa3df290c80deef2ae0b0c211800013881c4a79',
  'fonts/OFL.txt': '9af36190332437f5ecd09974de43c1f7c77a310a996cdd8ceb25628b458840e1',
};
const sha = (f) => createHash('sha256').update(readFileSync(f)).digest('hex');

test('family files match their pins', () => {
  for (const [f, h] of Object.entries(PINS)) assert.equal(sha(join('site/family', f)), h, f);
});

const pages = [];
const walk = (d) => { for (const e of readdirSync(d, { withFileTypes: true })) { const p = join(d, e.name); if (e.isDirectory()) walk(p); else if (e.name.endsWith('.html')) pages.push(p); } };
walk('site');

test('every page has one strict CSP with font-src self, and no script', () => {
  for (const p of pages) {
    const h = readFileSync(p, 'utf8');
    const csp = [...h.matchAll(/http-equiv="Content-Security-Policy" content="([^"]*)"/g)];
    assert.equal(csp.length, 1, `${p}: one CSP`);
    assert.match(csp[0][1], /default-src 'none'/, p);
    assert.match(csp[0][1], /font-src 'self'/, p);
    assert.doesNotMatch(csp[0][1], /script-src/, p);
    assert.doesNotMatch(h, /<script\b/i, p);
  }
});

test('the family bar marks the platform as the current site', () => {
  const h = readFileSync('site/index.html', 'utf8');
  assert.match(h, /<a href="https:\/\/platform\.health\.sovereignweb\.site\/" aria-current="page">Platform<\/a>/);
});
