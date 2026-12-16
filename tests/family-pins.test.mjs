// The family files are copies of Site__Health's, byte for byte, at the hashes Semgrep attested and the health
// conductor sent (Site__Health 924e835, 16 Dec 2026; earlier 7c73a03, 3b60e77). A change to any of them is a new copy with new pins, never an edit.
// Every page must allow the family fonts (font-src 'self'). The only scripts are visit counting (sg-obs v1.4.1, pinned
// below, and its config), loaded from this site; Dinis approved counting on every health site (16 Dec 2026).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const PINS = {
  'family.json': '85464596b2071920eb3ea8962386caaa471eb24322b1c1dd8c5cb764e01871a7',
  'health-family.css': '74939987f5257e38b41e9545583fa2ba53df7ce7ca0682db7cf6fbea22ba29c6',
  'health-family.mjs': '282ad6929e2d03b08c6cc59c3ca73f3754983c30538f86d41ccc05c3f06b8fea',
  'fonts/DMSans_400Regular.woff': '526a747ed43de2b823a6678ca214cb691be0a75b9ed8fc40cd92e8809b881427',
  'fonts/DMSans_700Bold.woff': '0d9f38fa8d524dacae577263afa3df290c80deef2ae0b0c211800013881c4a79',
  'fonts/OFL.txt': '9af36190332437f5ecd09974de43c1f7c77a310a996cdd8ceb25628b458840e1',
};
const SG_OBS = '00243a8e32c03a6f9e3c2264c35f39f547a69ee61a736a99fd7fe4a01d454223'; // client/v1.4.1/sg-obs.js (f393b7a)
const sha = (f) => createHash('sha256').update(readFileSync(f)).digest('hex');

test('family files match their pins', () => {
  for (const [f, h] of Object.entries(PINS)) assert.equal(sha(join('site/family', f)), h, f);
});

const pages = [];
const walk = (d) => { for (const e of readdirSync(d, { withFileTypes: true })) { const p = join(d, e.name); if (e.isDirectory()) walk(p); else if (e.name.endsWith('.html')) pages.push(p); } };
walk('site');

test('sg-obs is v1.4.1 byte for byte', () => {
  assert.equal(sha('site/assets/obs/sg-obs.js'), SG_OBS);
});

test('every page has one strict CSP, and loads only the counting scripts, from this site', () => {
  for (const p of pages) {
    const h = readFileSync(p, 'utf8');
    const csp = [...h.matchAll(/http-equiv="Content-Security-Policy" content="([^"]*)"/g)];
    assert.equal(csp.length, 1, `${p}: one CSP`);
    assert.match(csp[0][1], /default-src 'none'/, p);
    assert.match(csp[0][1], /font-src 'self'/, p);
    assert.match(csp[0][1], /script-src 'self';/, p);
    assert.match(csp[0][1], /connect-src https:\/\/dev\.send\.sgraph\.ai;/, p);
    const scripts = [...h.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
    assert.equal(scripts.length, 2, `${p}: two scripts`);
    for (const [, attrs, body] of scripts) {
      assert.match(attrs, /src="[^"]*assets\/obs\/(config|sg-obs)\.js"/, p);
      assert.equal(body.trim(), '', `${p}: no inline script`);
    }
    assert.match(h, /data-sg-obs-panel/, `${p}: the panel`);
  }
});

test('the family bar marks the platform as the current site', () => {
  const h = readFileSync('site/index.html', 'utf8');
  assert.match(h, /<a href="https:\/\/platform\.health\.sovereignweb\.site\/" aria-current="page">Platform<\/a>/);
});
