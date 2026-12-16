// This site's own menu (below the family bar) is its entry's "menu" in the pinned family file, on every built page:
// the three main links, then the rest under "More", each a page of this site (Site__Health two-level-nav, 924e835).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const family = JSON.parse(readFileSync('site/family/family.json', 'utf8'));
const menu = family.sites.find((s) => s.id === 'platform').menu.links.map(([label, url]) => [label, url.replace(/^\//, '')]);
const PAGES = ['', 'your-data/', 'template/', 'agents/', 'proof/', 'cast/', 'lab/', 'my-knee-score/', 'work-with-us/', 'get-your-own/', 'privacy/'];

test('the family file names a local menu for Platform, local pages only', () => {
  assert.ok(menu.length >= 3);
  for (const [, url] of menu) assert.match(url, /^(?:[a-z0-9-]+\/)?$/);
});

test('every built page shows exactly that menu, in order, in its own header', () => {
  for (const p of PAGES) {
    const h = readFileSync(`site/${p}index.html`, 'utf8');
    const nav = h.match(/<nav class="own local-links" aria-label="This site">([\s\S]*?)<\/nav>/);
    assert.ok(nav, p);
    const depth = p ? p.split('/').length - 1 : 0;
    const back = '../'.repeat(depth);
    const got = [...nav[1].matchAll(/<a href="([^"]*)"[^>]*>([^<]*)<\/a>/g)].map(([, href, label]) => [label.replace('&#x27;', "'"), href]);
    const link = ([label, url]) => [label, (back + url) || './'];
    // In order: the visible links (the three main ones and the current page), then the rest under More,
    // each group in the family file's order (review PN-R1, PN-R2).
    const shown = (url) => ['template/', 'your-data/', 'get-your-own/'].includes(url) || url === p;
    const want = [...menu.filter(([, u]) => shown(u)), ...menu.filter(([, u]) => !shown(u))].map(link);
    assert.deepEqual(got, want, p);
    const before = nav[1].split('<details')[0];
    if (menu.some(([, u]) => u === p)) assert.match(before, /aria-current="page"/, `${p}: the current page is visible, not inside More`);
    assert.match(nav[1], /<details class="local-more"><summary>More<\/summary>/, p);
  }
});
