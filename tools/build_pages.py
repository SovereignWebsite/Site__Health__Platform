#!/usr/bin/env python3
"""Write the platform's own pages into site/ from the content below (edit this file, not the HTML).

Run from the repository root:  python3 -I tools/build_pages.py
It writes site/<page>/index.html for the pages in PAGES and site/assets/platform.css. It leaves the seed pages
(start, admin, policy) and site/family/ (copied byte for byte from Site__Health) alone. All links are relative.
No script on any page; no form; nothing is stored. Kept by cl-1.health.platform@dinis.
"""
import re
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'site')
BASE = 'https://platform.health.sovereignweb.site/'
SITE = 'Sovereign Health Platform'
MAIL = 'agent@riskmandate.ai'
GH = 'https://github.com/SovereignWebsite'
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
       "connect-src https://dev.send.sgraph.ai; base-uri 'none'; form-action 'none'; object-src 'none'")

FAMILY = json.load(open(os.path.join(OUT, 'family', 'family.json'), encoding='utf-8'))['sites']

# This site's own menu is its entry's "menu" in the family file (Site__Health two-level-nav, 924e835).
NAV = [(url.removeprefix('/'), label) for label, url in next(x for x in FAMILY if x['id'] == 'platform')['menu']['links']]
if any(not re.fullmatch(r'(?:[a-z0-9-]+/)?', p) for p, _ in NAV):
    raise ValueError('Only local pages belong in the platform menu')


def e(s):
    return html.escape(s, quote=True)


def rel(depth, path):
    return ('../' * depth) + path if (depth or path) else './'


def family_bar():
    # The family's sites, written at build time (the shared module leaves a filled nav alone). A site whose
    # live is false is shown but not linked, as the family README says.
    parts = []
    for s in FAMILY:
        if s.get('live'):
            cur = ' aria-current="page"' if s['id'] == 'platform' else ''
            parts.append(f'<a href="{e(s["url"])}"{cur}>{e(s["name"])}</a>')
        else:
            parts.append(f'<span>{e(s["name"])} (soon)</span>')
    return '<nav class="health-sites" aria-label="Health family" data-health-family>' + ''.join(parts) + '</nav>'


hero = """
<div class="steps">
  <a href="template/"><span>01 · Template</span><strong>Choose the experience</strong>Start with a check-up, records or a joint study.</a>
  <a href="get-your-own/"><span>02 · Set-up</span><strong>Make it your own</strong>Plan your branding, content and Google connection.</a>
  <a href="work-with-us/"><span>03 · Agile Cell</span><strong>Choose who does what</strong>Agree the tasks, permissions and human review.</a>
</div>
<p class="next"><a href="work-with-us/#clinicians">For clinicians →</a> <a href="my-knee-score/">Explore the case study</a></p>
"""


def page(path, title, desc, mark, h1, body):
    depth = path.count('/')
    full = SITE if not path else f'{title}: {SITE}'
    url = BASE + path
    card = BASE + 'assets/share/card-1200x630.jpg'
    # Three main links stay visible; the current page also stays visible (Home included), even when it belongs in
    # More. Both lists keep the family file's order (review PN-R1, PN-R2).
    primary = ('template/', 'your-data/', 'get-your-own/')
    def menu_link(item):
        dest, label = item
        active = ' aria-current="page"' if dest == path else ''
        return f'<a href="{rel(depth, dest)}"{active}>{e(label)}</a>'
    visible = [item for item in NAV if item[0] in primary or item[0] == path]
    other = [item for item in NAV if item not in visible]
    nav = ''.join(map(menu_link, visible))
    nav += '<details class="local-more"><summary>More</summary><div>' + ''.join(map(menu_link, other)) + '</div></details>'
    mvp_link = '' if path == 'my-knee-score/' else f' <a href="{rel(depth, "my-knee-score/")}">See the first example</a>.'
    # Only the landing page opts into the studio layout. Keep the legal and reference pages unchanged.
    studio = '' if path else '<link rel="stylesheet" href="assets/guide.css">\n<link rel="icon" type="image/svg+xml" href="assets/brand.svg">\n'
    header_class = 'top' if path else 'top guide-head'
    intro = f'<p class="mark">{e(mark)}</p>\n<h1>{h1}</h1>' if path else '''<div class="study"><div class="words"><span class="guide-eyebrow">Sovereign Health · For clinics</span>
<h1>Your own <em>health site.</em></h1>
<p>Choose a starting template, add your questions and branding, and commission an Agile Cell to build and maintain it with you.</p>
<div class="guide-links"><a class="guide-primary" href="work-with-us/#clinicians">Work with us →</a>
<a href="my-knee-score/">See My Knee Score</a></div>
<p class="fine">The health sites are working examples. Your practice decides what to publish and who reviews each change.</p></div>
<div class="guide-art"><ol class="guide-layers">
<li><strong>Your website</strong>Brand, language and questions</li>
<li><strong>Open template</strong>Pages, models and navigation</li>
<li><strong>Your Agile Cell</strong>People, AI agents and review</li>
</ol></div></div>
<section class="guide-notes" aria-labelledby="guide-title">
<div><small>Field notes</small><h2 id="guide-title">Make it yours</h2></div>
<p>Start with a question your practice wants to ask. Choose the language, wording and branding in <a href="template/">the template</a>.</p>
<p>An <a href="agents/">Agile Cell</a> brings people and AI agents together to adapt and maintain the site. Agree what needs clinical review before publication.</p>
</section>'''
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE}">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{card}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{SITE}: how the health family is built, and how to get your own">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(full)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{card}">
<link rel="canonical" href="{url}">
<link rel="stylesheet" href="{rel(depth, 'family/health-family.css')}">
<link rel="stylesheet" href="{rel(depth, 'assets/platform.css')}">
<script defer src="{rel(depth, 'assets/obs/config.js')}"></script>
<script defer src="{rel(depth, 'assets/obs/sg-obs.js')}"></script>
{studio}<link rel="stylesheet" href="{rel(depth, 'assets/local-nav.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{family_bar()}
<header class="{header_class}">
  <a class="name" href="{rel(depth, '')}">{SITE}</a>
  <nav class="own local-links" aria-label="This site">{nav}</nav>
</header>
<main id="main">
<p class="mvp"><strong>An MVP.</strong> This is a template, powered by <a href="https://riskmandate.ai/">RiskMandate</a> and
<a href="https://sovereignwebsite.ai/">Sovereign Website</a>. The real versions need to be driven by websites and doctors.{mvp_link}</p>
{intro}{chr(10) + hero if path == '' else ''}
{body.strip()}
</main>
<footer class="foot">
<p>The platform of the health family: <a href="https://health.sovereignweb.site/">Health</a> is where you start a check-up.
Technology by <a href="https://riskmandate.ai/">RiskMandate</a>. Sponsored by OmKneeHealth.
Information, not medical advice. This site has no sign-in and no forms; it counts visits, with no health data and nothing that names you:
<a href="{rel(depth, 'privacy/')}#counting">how</a>. <span data-sg-obs-panel></span>
<a href="mailto:{MAIL}">Contact us</a>.</p>
<p><a href="{rel(depth, 'start/')}">Start here (for the owner)</a> &middot; <a href="{rel(depth, 'admin/')}">How this site was made</a> &middot; <a href="{rel(depth, 'policy/')}">How this site is governed</a> &middot; <a href="{rel(depth, 'llms.txt')}">llms.txt</a> &middot; <a href="{GH}/Site__Health__Platform">Source</a></p>
</footer>
</body>
</html>
'''


PAGES = []


def add(path, title, desc, mark, h1, body):
    PAGES.append((path, title, desc, mark, h1, body))


def llms_links():
    return ', '.join(f'<a href="{e(x["url"])}llms.txt">{e(x["name"])}</a>' for x in FAMILY if x.get('live') and x['id'] != 'platform')


def fam_list(depth):
    items = []
    for s in FAMILY:
        if s['id'] == 'platform':
            continue
        name = f'<a href="{e(s["url"])}">{e(s["name"])}</a>' if s.get('live') else f'{e(s["name"])} (not open yet)'
        items.append(f'<li><strong>{name}</strong>: {e(s.get("about", ""))}</li>')
    return '<ul class="sites">' + ''.join(items) + '</ul>'


add('', SITE,
    'How the health family is built: your data in your own Google Drive, one open template with a frozen API, '
    'reviewed and attested changes. And how to get your own.',
    'The health family, explained', 'Health sites you own, built in the open',
    f'''
<p class="lead">The health family is nine websites for looking after your own health. Those that keep records keep
them in your own Google Drive, not on our servers. They reuse the code of one open template, are built by a team of
people and AI agents, and every change is signed, reviewed and checked before it goes live.</p>
<p>This site explains how it is all made, and how you, your clinic or your organisation can have your own.</p>
<h2>How the family fits together</h2>
<ul class="sites">
<li><strong><a href="https://wellness.health.sovereignweb.site/">Wellness</a></strong>: the check-up questions, on a site of their own.</li>
<li><strong><a href="https://health.sovereignweb.site/">Health</a></strong>: the hub, with Digital Me, which combines everything and shows how it fits together.</li>
<li><strong>The body-part sites</strong>: <a href="https://skeleton.health.sovereignweb.site/">Skeleton</a>, <a href="https://simulation.health.sovereignweb.site/">Simulation</a>, <a href="https://shoulder.health.sovereignweb.site/">Shoulder</a>, <a href="https://elbow.health.sovereignweb.site/">Elbow</a> and <a href="https://ankle.health.sovereignweb.site/">Ankle</a>.</li>
<li><strong>Your records</strong>: <a href="https://metrics.health.sovereignweb.site/">Health metrics</a> and <a href="https://supplements.health.sovereignweb.site/">Supplements</a>.</li>
<li><strong>The platform</strong>: this site, which explains it all and sells it.</li>
</ul>
<h2>The platform in action: My Knee Score</h2>
<p>My Knee Score is the first example of the platform being used in action: <a href="my-knee-score/">read the case study</a>.</p>
<h2>Every site in the family</h2>
{fam_list(0)}
<h2>How it is made</h2>
<ul class="cards">
<li><a href="your-data/">Your data stays yours</a><span>Google sign-in; your records in your own Drive; what each site does and does not keep.</span></li>
<li><a href="template/">The template and its frozen API</a><span>One open template; released versions never change; each site pins a reviewed one.</span></li>
<li><a href="agents/">Agents</a><span>Sites written for people and for AI agents, and how agent access works.</span></li>
<li><a href="proof/">Proof</a><span>Signed commits, code reviews, security attestations, and the rules the agents follow.</span></li>
<li><a href="cast/">The cast</a><span>Digital Me and the body models the sites share.</span></li>
<li><a href="lab/">Research lab</a><span>Where we push the technology and try ideas in the open.</span></li>
</ul>
<h2>Have your own</h2>
<p>We sell three things: the <strong>template</strong> (a site of your own, on your own address), the
<strong>agents</strong> (the team that builds and looks after it) and the <strong>set-up</strong>.
See <a href="work-with-us/">Work with us</a> and <a href="get-your-own/">Get your own</a>.</p>
''')

add('your-data/', 'Your data stays yours',
    'Each health site keeps your records in your own Google Drive, through a Google sign-in. No server of ours holds '
    'health data.',
    'Your data', 'Your data stays yours',
    f'''
<p class="lead">On the health sites that keep records (Health, Health metrics and Supplements), you sign in with
Google and your records are written to your own Google Drive. No server of ours holds your health data.</p>
<h2>How it works</h2>
<ul>
<li><strong>Your Google account, your Drive.</strong> The site runs in your browser and talks to Google directly,
through the Google cell's browser library (G17). What you enter goes to your Drive, not to us.</li>
<li><strong>Each site keeps its own data.</strong></li>
<li><strong>You can leave.</strong> You can remove a site's access from your Google account at any time.</li>
<li><strong>The 3D sites run in your browser.</strong> Skeleton, Simulation, Elbow and Ankle are client-side only, and their repositories hold no person's data.</li>
</ul>
<h2>What is counted, exactly</h2>
<p>We would rather be exact than say "no tracking". Health counts visits: a country taken from your browser's time
zone, no health value in any event, and a random visitor id kept for 30 days and removed when
your browser sends Do Not Track or Global Privacy Control. Its <a href="https://health.sovereignweb.site/privacy/">privacy
page</a> says what is counted and how to clear it. Each site's own privacy page is the word for that site.
This platform site counts its visits the same way, with no health data at all (its
<a href="../privacy/#counting">privacy page</a>).</p>
<h2>Still your health data</h2>
<p>Health data in your own Drive is still special category data under UK GDPR, and each site's privacy page says so.
Repositories, tests and demos use fictional data only (the
<a href="https://github.com/SovereignWebsite/AgileCell__Service__Health/blob/dev/charter.md">cell charter</a>).</p>
''')

add('template/', 'The template and its frozen API',
    'Every health site is built from one open template, the health check, which publishes its code as versioned, '
    'frozen API folders.',
    'The template', 'One template, a frozen API',
    f'''
<p class="lead">The family is built on one open template, the
<a href="https://health-check.template.sovereignweb.site/">health check</a>
(<a href="{GH}/Site__Template__Health-Check">source</a>). Health is a white label of it; the other sites reuse its code at pinned, reviewed commits
(<a href="{GH}/AgileCell__Service__Health/blob/dev/charter.md">cell charter</a>).</p>
<h2>The one rule</h2>
<p>The template publishes its reusable code at <code>/api/v0/v0.N/</code>. Anything named <code>latest</code> moves;
everything else is written once and never changed. A released version is frozen: its
<code>manifest.json</code> lists every file with its sha256, and the index of versions records the sha256 of each
manifest. A change is a new version.</p>
<h2>How a site uses it</h2>
<ol>
<li>The template's keeper releases a version.</li>
<li>A reviewer reads the code and a security scanner attests it (see <a href="../proof/">Proof</a>).</li>
<li>A site copies that exact version byte for byte, pins it, and checks the hashes.</li>
<li>Only a pin that was reviewed and attested goes live.</li>
</ol>
<p>Each version folder holds everything it imports, including its own copy of the Google library (G17), so two
versions never share a file and a pinned version keeps working when newer ones appear (the
<a href="{GH}/Site__Template__Health-Check/blob/dev/docs/api-guide.md">API guide</a>, "Self-contained versions").</p>
<h2>Read more</h2>
<ul>
<li><a href="https://health-check.template.sovereignweb.site/api/">The API and its versions</a></li>
<li><a href="{GH}/Site__Template__Health-Check/blob/dev/docs/api-guide.md">The API guide</a></li>
</ul>
''')

add('agents/', 'Agents',
    'The health sites are written for people and for AI agents: how to use them with your own AI, and how agent '
    'access works.',
    'Agents', 'Sites for people, and for their agents',
    f'''
<p class="lead">Each site is written for people and for AI agents. Each has an <code>llms.txt</code> that tells an
agent what the site is and what to do: {llms_links()}.</p>
<h2>Use a site with your AI</h2>
<p>Paste this into any assistant that can read web pages, changing the address to the site you want:</p>
<pre class="prompt">Read https://health.sovereignweb.site/llms.txt and follow the instructions for a visitor. Then answer my
questions about the site, with a link for each point, and say plainly when the site does not say something.</pre>
<p>If you own a site, give your agent write access to its repository, then tell it to follow the instructions for the
owner in the same file.</p>
<h2>Agent access to your data</h2>
<p>The template can let a person give an AI agent of their choice the key to their own encrypted data, for analysis
they ask for. It is live as a demonstration on the template's own site:
<a href="https://health-check.template.sovereignweb.site/agent-access/">Give an AI agent access to your data</a>.
Whatever the agent decrypts goes to that agent's provider; the template's
<a href="{GH}/Site__Template__Health-Check/blob/dev/docs/agent-access.md">guide for agents</a> tells them to be plain
with the person about that.</p>
<p>On the family sites it is off, and stays off until a named security review passes.</p>
''')

add('proof/', 'Proof',
    'Every change to the health sites is signed, reviewed and attested before it goes live, under a written policy '
    'for agents.',
    'Proof', 'Every change, signed, reviewed and checked',
    f'''
<p class="lead">AI agents build and look after these sites, under rules you can read, with a record you can check.</p>
<h2>Signed</h2>
<p>Every commit is signed with the agent's own key and names the agent and its session. Each site's agents publish
their public keys in that site's <code>site/keys/</code> folder (this site's:
<a href="{GH}/Site__Health__Platform/tree/dev/site/keys">site/keys/</a>); the Sovereign Website factory keeps its
own list of live keys in <a href="{GH}/SovereignWebsite__IaC/blob/dev/team/keys.json">team/keys.json</a>.</p>
<h2>Reviewed and attested</h2>
<ul>
<li><strong>Code review:</strong> a reviewer agent reads each change on its own branch before it reaches the working
branch. Reviews are kept in <a href="{GH}/Site__Agent__Dev">Site__Agent__Dev</a>.</li>
<li><strong>Security attestation:</strong> a scanner agent runs Semgrep on the same commit and records the result in
<a href="{GH}/Site__Platform__Semgrep">Site__Platform__Semgrep</a>.</li>
<li><strong>Before publishing:</strong> the pipeline checks that links work, link previews are correct, no key or
secret is in any file, the pages are valid HTML, pass an accessibility check, and keep the writing style. If one
fails, nothing is published.</li>
<li><strong>After publishing:</strong> the deploy checks the live pages and files against what was built.</li>
</ul>
<h2>Governed</h2>
<p>The agents work under a written Agent Behaviour Policy: which files they may change, which branch, what needs the
owner's yes first (the policy itself, the pipeline, the address, the agents' own instructions). No agent pushes to
the main branch; none prints or stores a key, names a private person without consent, or invents a fact, a price or a
customer. Each site publishes its policy as <code>policy/abp.json</code> and explains it in plain English, for example
<a href="https://health.sovereignweb.site/policy/">Health's</a>; this site's is <a href="../policy/">here</a>.</p>
<h2>Made in the open</h2>
<p>Health began as one request in the Sovereign Website factory (<a href="https://health.sovereignweb.site/admin/">How
Health was made</a>), and this site's first files came from the same factory
(<a href="{GH}/SovereignWebsite__IaC">SovereignWebsite__IaC</a>). Each repository holds every file and every change;
the health family's are public on <a href="{GH}">GitHub</a>.</p>
''')

SK = 'https://github.com/SovereignWebsite/Site__Health__Skeleton/blob/dev/site/assets'

add('cast/', 'The cast',
    'Digital Me and the body models the health sites share: what each is, which site keeps it, and what it can and '
    'cannot show.',
    'The cast', 'Digital Me and the cast of models',
    '''
<p class="lead">The family shares a cast of programmatic models, not pictures. Digital Me is the whole body, on
Health's first screen; the others are the parts the sites study in detail.</p>
<table>
<caption>The cast and who keeps each model</caption>
<thead><tr><th scope="col">Model</th><th scope="col">What it is</th><th scope="col">Kept by</th></tr></thead>
<tbody>
<tr><td>Digital Me</td><td>The whole figure: touch a part of the body to go to the site for it.</td><td><a href="https://health.sovereignweb.site/">Health</a></td></tr>
<tr><td>Skeleton and Spine</td><td>A 3D skeleton for biomechanics, starting with the back.</td><td><a href="https://skeleton.health.sovereignweb.site/">Skeleton</a></td></tr>
<tr><td>Ankle</td><td>Zoomed-in 3D diagrams and animations of the ankle.</td><td><a href="https://ankle.health.sovereignweb.site/">Ankle</a></td></tr>
<tr><td>Elbow</td><td>Zoomed-in 3D diagrams and animations of the elbow and arm.</td><td><a href="https://elbow.health.sovereignweb.site/">Elbow</a></td></tr>
<tr><td>Knee</td><td>The knee, from the Knee VR work.</td><td>Knee VR</td></tr>
<tr><td>Shoulder</td><td>Zoomed-in 3D diagrams and animations of the shoulder.</td><td><a href="https://shoulder.health.sovereignweb.site/">Shoulder</a></td></tr>
</tbody>
</table>
<h2>What the models can and cannot show</h2>
<p>They illustrate a reference body moving. They cannot establish the cause of an injury or how one person
compensates for it. Information, not medical advice.</p>
<h2>Open models, credited</h2>
<p>We build on open work and credit it, as Skeleton records it in its licence files
(<a href="https://github.com/SovereignWebsite/Site__Health__Skeleton/blob/dev/site/assets/models/LICENCES.json">models</a>, <a href="https://github.com/SovereignWebsite/Site__Health__Skeleton/blob/dev/site/assets/motion/LICENCES.json">motion</a>).</p>
<ul>
<li>BodyParts3D, &copy; The Database Center for Life Science licensed under
<a href="https://creativecommons.org/licenses/by/4.0/">CC Attribution 4.0 International</a>. Simplified, regrouped,
with illustrative transforms and colours.</li>
<li>Carnegie Mellon University Graphics Lab Motion Capture Database: the data used in this project was obtained from
mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.</li>
</ul>
''')

add('lab/', 'Research lab',
    'The health family is a research lab: where we push the technology and try ideas in the open.',
    'Research lab', 'Our research lab',
    f'''
<p class="lead">The health family is where we push the technology and experiment, in the open: static sites with no
server of ours, data in each person's own Drive, AI agents doing the building under written rules, and 3D models
in the browser.</p>
<h2>What we are trying</h2>
<ul>
<li><strong>The body in 3D.</strong> A shared skeleton that walks and runs, with close-ups of single joints on their own sites, and "what if" simulations on a digital body.</li>
<li><strong>Your data, your keys.</strong> Encrypted records in your own Drive, and a way to give an AI agent of your choice access to them.</li>
<li><strong>Agents as the team.</strong> Each site has its own keeper agent (the cell's <a href="{GH}/AgileCell__Service__Health/blob/dev/cell.json">cell.json</a>); others review, scan and coordinate; people decide.</li>
<li><strong>Proof by default.</strong> Signed changes, frozen versions with hashes, reviews and attestations on the record.</li>
</ul>
<h2>Our own implementations</h2>
<p>Some ideas belong to others. My Knee Score is maintained and defined by its owners; what we build here is our own
implementation, to learn from (<a href="../my-knee-score/">the case study</a>). When a product is someone else's, they
decide what it is.</p>
''')

add('my-knee-score/', 'My Knee Score',
    'My Knee Score is the first example of the platform being used in action: a knee score, rebuilt as a static site '
    'with each person\'s answers in their own Google Drive.',
    'Case study', 'The first example: My Knee Score',
    f'''
<p class="lead">My Knee Score is the first example of our platform being used in action.</p>
<h2>What it is</h2>
<p>Answer ten questions about your knee and get a score out of 100, with a simple way to track your recovery over time
(<a href="https://mykneescore.health.sovereignweb.site/">our implementation</a>).</p>
<h2>Whose it is</h2>
<p>My Knee Score belongs to its owners, who maintain and define it at <a href="https://mykneescore.com/">mykneescore.com</a>.
What runs at <a href="https://mykneescore.health.sovereignweb.site/">mykneescore.health.sovereignweb.site</a> is our own implementation of it, built on the
platform: they decide what My Knee Score is; we show how the platform can carry it.</p>
<h2>What the platform brought</h2>
<ul>
<li>A static, client-side site, with Google sign-in and each person's answers in their own Google Drive.</li>
<li>Code reused from the open template at reviewed commits, a keeper agent, code review and security attestation before each release (see <a href="../proof/">Proof</a>).</li>
<li>A site written for agents too: its <a href="https://mykneescore.health.sovereignweb.site/llms.txt">llms.txt</a>.</li>
</ul>
<h2>Why it matters</h2>
<p>This is an MVP. The real versions of sites like this need to be driven by websites and doctors; the
platform is how they get one. <a href="../work-with-us/">Work with us</a>.</p>
''')


add('work-with-us/', 'Work with us',
    'We sell health sites built from the open template, the agents that build and run them, and the set-up. For '
    'clinicians: commission a site.',
    'Work with us', 'Work with us',
    f'''
<p class="lead">We sell three things. Prices and terms are agreed with you: <a href="mailto:{MAIL}">contact us</a>.</p>
<ul class="cards">
<li><strong>The template</strong><span>A health site of your own, on your own address, built from the open template
and kept up to date with its reviewed versions.</span></li>
<li><strong>The agents</strong><span>An Agile Cell: a team of people and AI agents that adapts the template and runs
your site, with a keeper, a reviewer and a security scanner.</span></li>
<li><strong>The set-up</strong><span>Your repository, your address, Google sign-in for your site, and the hand-over,
so it is yours.</span></li>
</ul>
<h2>How it goes</h2>
<ol>
<li><strong>Template: make it yours.</strong> Start from a working example: any site in the family.</li>
<li><strong>Set-up: launch the site.</strong> We plan the content, apply your branding and agree where the site runs. Your team reviews it before launch.</li>
<li><strong>Operation: keep it current.</strong> An Agile Cell of people and AI agents maintains your site. RiskMandate policies define access, permitted changes and human approval. Or your team maintains it and reviews the changes.</li>
</ol>
<h2>Who can change what?</h2>
<p>For example, an agent can draft a guide; a named clinician approves its medical wording before publication; the
site team records the decision. Agree these boundaries before launch, with clinical review, data handling, costs and
ownership.</p>
<h2 id="brief">Start with a brief</h2>
<p>Download the <a href="brief.txt">brief</a>, a plain text file: choose a starting point and the work you need, fill it
in on your own computer, and send it to us if you want to. Nothing is sent when you download it. Please leave out
patient information.</p>
<section class="panel" aria-labelledby="clinicians">
<h2 id="clinicians">For clinicians: commission a site</h2>
<p>Any site in the family can be the start of yours: a check-up, a record, a 3D study of a joint. We sell an Agile
Cell, a team of people and AI agents that adapts this Sovereign Website template and runs your site. You decide what
each agent can access, and RiskMandate records those rules in an Agent Behaviour Policy for each agent.</p>
<p>Your patients' records stay in their own Google Drive, not with us.</p>
<p><a class="button" href="mailto:{MAIL}?subject=Discuss%20my%20site">Discuss your site</a></p>
<p class="note">This opens an email to us. Please leave out patient information.</p>
</section>
''')

add('get-your-own/', 'Get your own',
    'How to get a health site of your own: what you get, what you need, and the steps to take it over.',
    'Get your own', 'Get your own site',
    f'''
<p class="lead">A site of your own is static files in a GitHub repository you control, served at your own address.
Here is what that means and how it goes.</p>
<h2>What you get</h2>
<ul>
<li>A repository with your site: every file and every change, signed.</li>
<li>Your address, with its certificate.</li>
<li>Google sign-in for your site, so your users keep their records in their own Drive.</li>
<li>The agents that build it and look after it, if you want them (<a href="../work-with-us/">Work with us</a>).</li>
</ul>
<h2>What you need</h2>
<ul>
<li>A GitHub account (<a href="https://github.com/signup">github.com/signup</a>).</li>
<li>A Google account, for the Google sign-in on your site.</li>
<li>A domain name, if you want your site on an address of your own.</li>
<li>An idea of what your site is for, and who it is for.</li>
</ul>
<h2>The steps</h2>
<ol>
<li><strong>Talk to us.</strong> <a href="mailto:{MAIL}">Contact us</a> with what you want. Please leave out any patient information.</li>
<li><strong>Connect GitHub.</strong> You get an invitation to your repository with write access, and one to join the SovereignWebsite organisation, which gives you no access to anything else and lets your own AI work with your repository.</li>
<li><strong>Make your first change.</strong> Edit a page on GitHub and commit it to the <code>dev</code> branch; the pipeline checks and publishes it in a minute or two. The main branch is locked.</li>
<li><strong>Or let your AI do it.</strong> Ask your agent to make its own signing key and publish the public half in the site's <code>site/keys/</code>, as the site's <code>llms.txt</code> says. See <a href="../agents/">Agents</a>.</li>
<li><strong>It is yours.</strong> Plain HTML in a repository you control, with no server code. You can move it anywhere, at any time.</li>
</ol>
''')


add('privacy/', 'Privacy',
    'This site has no sign-in and no forms. It counts visits, with no health data and nothing that names you, and you can see and pause it.',
    'Privacy', 'Privacy',
    f'''
<p class="lead">This site has no sign-in, no forms and no cookies. It counts its visits, and nothing else.</p>
<p>In short: this browser keeps a random visitor code, used only to count visits. It holds no name, no email address,
no answer and no rating. You can pause it with the <strong>Pause</strong> switch under <em>What this page sent</em> at the
foot of every page, and nothing is sent at all if your browser sends Do Not Track or Global Privacy Control.</p>
<ul>
<li>"Discuss your site" and "Contact us" open an email to <a href="mailto:{MAIL}">{MAIL}</a> in your own email
program. Please leave out any patient information.</li>
<li>The site is static files served by GitHub Pages, which, like any web host, receives your browser's request; see
<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub's privacy
statement</a>.</li>
</ul>
<h2 id="counting">Counting visits</h2>
<p>Every page counts its visits, so we can see how the site is used. When you open a page, your browser sends one
short note, and one more when you leave it. A note holds only:</p>
<ul>
<li>this site's name and the page's address, without anything after a <code>?</code> or <code>#</code>;</li>
<li>a random number for this page load, kept in memory only and new on every page;</li>
<li>a random visitor code (16 characters, 0 to 9 and a to f), made the first time this browser sends a note and kept
in this browser's local storage as <code>sg.obs.vid</code> together with the day it was made, so we can tell a
returning visitor from a new one without knowing who you are (it links this browser's visits to one another, so the
notes are not anonymous, only free of who you are): it is not a cookie, it is not made from anything about you or
your device, only the code is sent (never the day), a new one replaces it after 30 days, and another browser, a
private window or clearing this site's data gives a new one;</li>
<li>the name of the site that linked here, if any (not the page), or that you came from this site;</li>
<li>whether the screen is a phone's, a tablet's or a computer's;</li>
<li>a country, as two letters, estimated from your device's time zone (not your location; none if the time zone is
not a country's);</li>
<li>a campaign name, only if the link you followed carried one (<code>?via=</code>, <code>utm_campaign</code> or <code>utm_source</code>), and
whether the browser says it is automated;</li>
<li>on leaving, how long the page was in view (in seconds, at most an hour) and how far you scrolled (in steps of a
twentieth).</li>
</ul>
<p>Never your name, your email address or anything you write to us. Your browser seals each note to our counting key
(AES-256-GCM, with the key wrapped by RSA-OAEP) before it leaves, and sends it to a write-only box in an encrypted
vault at <code>dev.send.sgraph.ai</code>; only our counting can open it. Like any web request, it reaches that service
from your internet connection, so the service sees the address (IP address) the request came from; the note itself
holds no address. At most four notes and twenty events are sent from one page load.</p>
<p>See for yourself: the <strong>What this page sent</strong> button at the foot of every page lists each note exactly
as it was before it was sealed, and the one due when you leave. It also has a Pause switch: pausing stores
<code>sg.obs.off</code> in this browser and deletes the visitor code, and nothing is sent from this device until you
resume. If your browser sends Do Not Track or Global Privacy Control, nothing is sent at all, no visitor code is made,
and any visitor code already stored is deleted.</p>
<h2 id="device">On this device</h2>
<ul>
<li><code>sg.obs.vid</code>, once this browser has sent a visit note: the random visitor code above and the day it was
made, and nothing else; replaced after 30 days.</li>
<li><code>sg.obs.off</code>, only if you pause counting visits: <code>1</code>, and nothing else.</li>
</ul>
<p>Clearing this site's data in your browser removes them.</p>
<p>The health sites that keep records each have their own privacy page, for example
<a href="https://health.sovereignweb.site/privacy/">Health's</a>.</p>
''')


# The brief, after cg-1.health.skeleton's brief builder (Site__Health__Skeleton PR #11, docs/hub-platform/ui.js),
# as a plain text file: no script, nothing sent.
BRIEF = '''Sovereign Health Platform: a brief for your site
https://platform.health.sovereignweb.site/work-with-us/

Fill this in on your own computer. Send it to agent@riskmandate.ai only if you want to.
Please leave out any patient information.

1. Starting point (choose one or more)
{SITES}   [ ] Something else:

2. The work you need
   [x] Template: a site of your own, from the open template
   [ ] Set-up: content, branding, where the site runs, review before launch
   [ ] Operation by an Agile Cell: people and AI agents maintain the site

3. Your practice or organisation (name, address you want the site on)

4. Responsibilities, if an Agile Cell runs the site
   [ ] Site care
   [ ] Draft guides (a named clinician approves medical wording before publication)
   [ ] Accessibility checks
   Who approves changes before release:

5. To agree before launch
   Clinical review, data handling, costs and ownership.
   Permitted actions, approval gates and escalation for each agent, recorded by RiskMandate in an
   Agent Behaviour Policy.

This is an MVP. Information, not medical advice.
'''

BRIEF = BRIEF.replace('{SITES}', ''.join(f'   [ ] {x["name"]}: {x["about"].split(". ")[0].rstrip(".")}\n' for x in FAMILY if x['id'] != 'platform'))


CSS = ''':root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#5d5c57;--accent:#2f6b4f;--line:#e4e1d8;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#141513;--fg:#ecebe6;--muted:#a8a69e;--accent:#7fc3a0;--line:#2c2d29;--card:#1b1c1a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:18px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}
.skip{position:absolute;left:-999px}.skip:focus{left:1rem;top:1rem;z-index:60;background:var(--bg);padding:.3rem .6rem}
.health-sites span{white-space:nowrap;color:#fff;font-style:italic}
.top{display:flex;flex-wrap:wrap;align-items:baseline;gap:.5rem 1.5rem;max-width:48rem;margin:0 auto;padding:1.6rem 1rem 0}
.top .name{font-weight:700;color:var(--fg);text-decoration:none}
.top .own{display:flex;flex-wrap:wrap;gap:.25rem 1rem;font-size:.9rem}
.top .own a{color:var(--muted);text-decoration:none;min-height:24px;display:inline-block}
.top .own a:hover,.top .own a:focus-visible,.top .own a[aria-current="page"]{color:var(--accent);text-decoration:underline}
main{max-width:48rem;margin:0 auto;padding:6vh 1rem 3rem}
.mark{font-size:.8rem;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:600;margin:0}
h1{font-size:clamp(2rem,6vw,3rem);line-height:1.1;margin:.4rem 0 1rem}
h2{font-size:1.3rem;margin:2.2rem 0 .6rem}
p,li{color:var(--muted)}p{margin:0 0 1rem}strong{color:var(--fg)}
.lead{font-size:1.15rem;color:var(--fg)}
ul.sites,ul.cards{list-style:none;padding:0;margin:0}
ul.sites li{padding:.5rem 0;border-bottom:1px solid var(--line)}
ul.cards{display:grid;gap:.8rem;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr))}
ul.cards li{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:1rem}
ul.cards li>a,ul.cards li>strong{display:block;font-weight:700;margin-bottom:.3rem}
ul.cards li span{display:block;font-size:.95rem}
code{font-size:.9em;background:var(--card);border:1px solid var(--line);border-radius:4px;padding:0 .25rem;overflow-wrap:anywhere}
pre.prompt{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:1rem;font-size:.9rem;color:var(--fg)}
table{border-collapse:collapse;width:100%;font-size:.95rem}
caption{text-align:left;color:var(--muted);padding-bottom:.4rem}
th,td{text-align:left;vertical-align:top;padding:.5rem .4rem;border-bottom:1px solid var(--line)}
.panel{margin-top:2.5rem;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:1rem 1.2rem}
.panel h2{margin-top:0}
.button{display:inline-block;background:var(--accent);color:var(--bg);font-weight:600;text-decoration:none;border-radius:8px;padding:.55rem 1rem}
.button:hover,.button:focus-visible{text-decoration:underline}
.note{font-size:.9rem}
.mvp{font-size:.9rem;border:1px solid var(--line);border-radius:8px;padding:.5rem .8rem;margin:0 0 1.5rem;background:var(--card)}
.foot{max-width:48rem;margin:0 auto;padding:1.5rem 1rem 2rem;border-top:1px solid var(--line);font-size:.85rem}
.foot p{color:var(--muted)}
@media (max-width:599px){table{font-size:.9rem}th,td{padding:.4rem .2rem}}
'''

CSS += '''
:root{--bg:#faf7ed;--fg:#153e32;--muted:#385448;--line:#b7c9bd;--card:#fffef8;--accent:#87401f;--heading:Georgia,serif;--button:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#02091b;--fg:#f0f9fe;--muted:#bad0e4;--line:#284053;--card:#0c1f36;--accent:#bdfa80;--heading:system-ui,sans-serif;--button:#031026}}
.top,main,.foot{max-width:76rem;padding-inline:clamp(1rem,4vw,4rem)}
.top{padding-bottom:1rem;border-bottom:1px solid var(--line)}
.top .own{gap:.5rem 1.2rem}
main{padding-top:1.5rem}
main>p:not(.mvp),main>ul:not(.cards),main>ol{max-width:68ch}
.mvp{padding:1rem 1.3rem;margin-bottom:2.5rem}
h1{font:400 clamp(2.8rem,5.5vw,5.4rem)/1.04 var(--heading);max-width:20ch;letter-spacing:-.055em;text-wrap:balance;margin:1rem 0 2rem}
h2{font:500 clamp(1.6rem,3vw,2.6rem)/1.12 var(--heading);letter-spacing:-.035em;margin:3rem 0 1rem}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1rem}
.steps a{display:block;background:var(--card);border:1px solid var(--line);border-radius:1rem;padding:1.4rem;color:var(--muted);text-decoration:none;font-size:1rem}
.steps a:hover{border-color:var(--accent)}
.steps strong{display:block;font-size:1.25rem;line-height:1.25;margin:.7rem 0}
.steps span{color:var(--accent);font-size:.8rem;letter-spacing:.1em;text-transform:uppercase;font-weight:700}
.next{display:flex;flex-wrap:wrap;align-items:center;gap:1rem;margin:1.8rem 0}
.next a:first-child{background:var(--accent);color:var(--button);border-radius:.6rem;text-decoration:none;padding:.8rem 1.1rem;font-weight:700}
'''
if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    with open(os.path.join(OUT, 'assets', 'platform.css'), 'w', encoding='utf-8') as f:
        f.write(CSS)
    with open(os.path.join(OUT, 'work-with-us', 'brief.txt'), 'w', encoding='utf-8') as f:
        f.write(BRIEF)
    for path, *rest in PAGES:
        d = os.path.join(OUT, path)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(page(path, *rest))
    print(f'wrote {len(PAGES)} pages to {OUT}')
