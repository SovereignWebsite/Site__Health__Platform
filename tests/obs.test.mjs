// Visit counting on Platform: sg-obs v1.4.1 byte for byte, on every page, and the privacy page names what it reads.
// Adapted from Site__Health__Shoulder tests/obs.test.mjs (0221e6f, cl-8.health.shoulder), suggested by cl-8.programme.dev.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

const root = new URL('..', import.meta.url).pathname;
const read = (p) => readFileSync(join(root, p), 'utf8');
const pages = (dir = 'site') => readdirSync(join(root, dir)).flatMap((n) => {
  const p = `${dir}/${n}`;
  if (statSync(join(root, p)).isDirectory()) return p === 'site/family' || p === 'site/assets' ? [] : pages(p);
  return n.endsWith('.html') ? [p] : [];
});

test('sg-obs.js is v1.4.1 byte for byte (Site__Template__Observability client/v1.4.1, f393b7a)', () => {
  const h = createHash('sha256').update(readFileSync(join(root, 'site/assets/obs/sg-obs.js'))).digest('hex');
  assert.equal(h, '00243a8e32c03a6f9e3c2264c35f39f547a69ee61a736a99fd7fe4a01d454223');
});

test('every page loads config then sg-obs, deferred, with the panel', () => {
  const all = pages();
  assert.ok(all.length >= 14);
  for (const p of all) {
    const h = read(p);
    const a = h.search(/<script defer src="(\/|(\.\.\/)*)assets\/obs\/config\.js"><\/script>/);
    const b = h.search(/<script defer src="(\/|(\.\.\/)*)assets\/obs\/sg-obs\.js"><\/script>/);
    assert.ok(a > 0 && b > a, p);
    assert.ok(h.includes('<span data-sg-obs-panel></span>'), p);
  }
});

test('the privacy page says plainly what is counted, and no page claims "no tracking"', () => {
  const p = read('site/privacy/index.html');
  assert.ok(p.includes('this browser keeps a random visitor code, used only to count visits. It holds no name, no email address,\nno answer and no rating'));
  assert.ok(p.includes('<strong>Pause</strong>'));
  for (const f of pages()) assert.ok(!/(?<!say ")no tracking/i.test(read(f)), f);
});

test('the privacy page names every query key sg-obs reads (review SH-R1)', () => {
  const js = read('site/assets/obs/sg-obs.js');
  const keys = [...js.matchAll(/q\.get\('([a-z_]+)'\)/g)].map((m) => m[1]);
  assert.ok(keys.length >= 3);
  const p = read('site/privacy/index.html');
  for (const k of keys) assert.ok(p.includes(k === 'via' ? '<code>?via=</code>' : `<code>${k}</code>`), k);
});
