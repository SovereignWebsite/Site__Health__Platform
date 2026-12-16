// The family bar stays the family's: dark teal from the pinned family files, no text added by this site
// (hub lessons F1 and F2, Site__Health ec035ce; review of PR #2, widened for PL-R2 on the model of the hub's HB-R1).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const root = new URL('..', import.meta.url).pathname;
const css = readdirSync(join(root, 'site/assets')).filter((f) => f.endsWith('.css'));
// Any way of selecting the bar or something inside it.
const BAR = /\.health-sites|\[data-health-family|nav\[aria-label=["']?Health family/i;
// Properties that would change how the bar looks or what it says.
const LOOK = /^(background(-[a-z-]+)?|content|color|border(-[a-z-]+)?-color|border|fill|opacity|filter|font(-[a-z-]+)?|text-decoration(-[a-z-]+)?)$/i;
// Kept on purpose, with the reason: the "(soon)" label in the bar, in the family's white, in italics.
const KEPT = new Map([['platform.css|.health-sites span', ['color', 'font-style']]]);

const rules = (text) => {
  const t = text.replace(/\/\*[\s\S]*?\*\//g, '');
  const out = [];
  // Flatten one level of @media and @supports blocks.
  for (const [, sel, body] of t.replace(/@(media|supports)[^{]*\{((?:[^{}]*\{[^}]*\})*)\s*\}/g, '$2').matchAll(/([^{}@]+)\{([^}]*)\}/g)) {
    for (const s of sel.split(',')) out.push([s.trim(), body]);
  }
  return out;
};

test("this site's own stylesheets never change how the family bar looks or add text to it", () => {
  assert.ok(css.length >= 2);
  let seen = 0;
  for (const f of css) {
    for (const [sel, body] of rules(readFileSync(join(root, 'site/assets', f), 'utf8'))) {
      if (!BAR.test(sel)) continue;
      seen++;
      for (const decl of body.split(';')) {
        const prop = decl.split(':')[0].trim();
        if (!prop || !LOOK.test(prop)) continue;
        assert.ok((KEPT.get(`${f}|${sel}`) || []).includes(prop), `${f}: ${sel} { ${decl.trim()} }`);
      }
    }
  }
  assert.ok(seen >= 1, 'the kept rule is still found, so the parser still reads the stylesheets');
});

test('the test catches what PR #2 first did', () => {
  const bad = `body:has(.guide-head) .health-sites{background-color:#faf7ed}
@media(min-width:1px){[data-health-family] a:first-child::before{content:"Sovereign "}}
nav[aria-label="Health family"] a{color:red}`;
  const hits = rules(bad).filter(([s]) => BAR.test(s));
  assert.equal(hits.length, 3);
  for (const [, body] of hits) assert.ok(body.split(';').some((d) => LOOK.test(d.split(':')[0].trim())));
});

test("this site's focus ring is never drawn on the family bar's links (review PL-R3)", () => {
  for (const f of css) {
    for (const [sel, body] of rules(readFileSync(join(root, 'site/assets', f), 'utf8'))) {
      if (!/:focus-visible/.test(sel) || !/outline/.test(body)) continue;
      // A focus rule must be scoped to this site's own parts, so it cannot reach the bar.
      assert.ok(BAR.test(sel) === false && /(header|main|\.foot|\.family-credit|\.top|\.button)/.test(sel.replace(/body:has\([^)]*\)/, '')), `${f}: ${sel}`);
    }
  }
});
