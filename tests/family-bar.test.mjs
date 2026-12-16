// The family bar stays the family's: dark teal from the pinned family files, no text added by this site
// (hub lessons F1 and F2, Site__Health ec035ce; review of PR #2).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const root = new URL('..', import.meta.url).pathname;
const css = readdirSync(join(root, 'site/assets')).filter((f) => f.endsWith('.css'));

test("this site's own stylesheets never recolour the family bar or add text to it", () => {
  assert.ok(css.length >= 2);
  for (const f of css) {
    const t = readFileSync(join(root, 'site/assets', f), 'utf8');
    for (const [, sel, body] of t.matchAll(/([^{}]*\.health-sites[^{}]*)\{([^}]*)\}/g)) {
      assert.ok(!/(^|;)\s*(background|content)\s*:/.test(body), `${f}: ${sel.trim()}`);
    }
  }
});
