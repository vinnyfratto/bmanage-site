# Writes the site's pages with one shared header and footer:  python _build.py
# (GitHub Pages skips files starting with "_", so this script isn't published.)
import io, os
D = os.path.dirname(os.path.abspath(__file__))
EMAIL = 'support@vcinnovationsgroup.com'
UPDATED = 'November 27, 2026'

# The price list, in one place (docs/02-subscriptions.md in the app repo).
PRO_YEAR, PRO_SALE, SALE_ENDS = 39, 29, 'January 31, 2027'  # Vinny, Nov 27: two tiers, Pro and Enterprise (contact us)
REFUND_DAYS = 30
DEVICE_YEAR, MAX_EXTRA = 5, 20  # Vinny, Dec 1: the add-on, devices past Pro's 2, $5 a year each (never in the monthly figure)

GOOGLE = '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.6 13.2l7.9 6.2C12.4 13.6 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M46.1 24.6c0-1.6-.1-3.1-.4-4.6H24v8.7h12.4c-.5 2.9-2.2 5.3-4.6 6.9l7.4 5.8c4.3-4 6.9-9.9 6.9-16.8z"/><path fill="#FBBC05" d="M10.5 28.6c-.5-1.4-.8-2.9-.8-4.6s.3-3.2.8-4.6l-7.9-6.2C.9 16.6 0 20.2 0 24s.9 7.4 2.6 10.8l7.9-6.2z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.4-5.8c-2.1 1.4-4.8 2.3-8.5 2.3-6.3 0-11.6-4.1-13.5-9.9l-7.9 6.2C6.6 42.6 14.6 48 24 48z"/></svg>'
GITHUB = '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="#313131" d="M8 0C3.6 0 0 3.6 0 8c0 3.5 2.3 6.5 5.5 7.6.4.1.5-.2.5-.4v-1.4c-2.2.5-2.7-1-2.7-1-.4-.9-.9-1.2-.9-1.2-.7-.5.1-.5.1-.5.8.1 1.2.8 1.2.8.7 1.2 1.9.9 2.3.7.1-.5.3-.9.5-1.1-1.8-.2-3.6-.9-3.6-3.9 0-.9.3-1.6.8-2.1-.1-.2-.4-1 .1-2.1 0 0 .7-.2 2.2.8.6-.2 1.3-.3 2-.3s1.4.1 2 .3c1.5-1 2.2-.8 2.2-.8.4 1.1.2 1.9.1 2.1.5.6.8 1.3.8 2.1 0 3.1-1.9 3.7-3.6 3.9.3.3.6.8.6 1.5v2.2c0 .2.1.5.6.4C13.7 14.5 16 11.5 16 8c0-4.4-3.6-8-8-8z"/></svg>'


SITE = 'https://getaiprojecthub.com'
SOCIAL = SITE + '/assets/brand/social-card.png'  # 1200x630, made by _make-images.py
ORG = {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'VC Innovations Group, LLC', 'url': 'https://vcinnovationsgroup.com/',
       'logo': SITE + '/assets/brand/logo-mark-512.png', 'email': EMAIL,
       'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL, 'url': SITE + '/contact/', 'availableLanguage': 'English'}}
WEBSITE = {'@type': 'WebSite', '@id': SITE + '/#website', 'name': 'AI Project Hub', 'url': SITE + '/', 'inLanguage': 'en-US', 'publisher': {'@id': SITE + '/#org'}}


def ld_json(path, title, desc, extra=()):
    """The page's structured data (schema.org JSON-LD): who we are, the site, this page, its breadcrumb, and extras."""
    import json
    url = SITE + path
    web = {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-US',
           'isPartOf': {'@id': SITE + '/#website'}, 'publisher': {'@id': SITE + '/#org'}, 'primaryImageOfPage': SOCIAL}
    if path != '/':
        crumbs = [('Home', '/')] + [(c[0], c[1]) for c in CRUMBS.get(path, [(title.split(' · ')[0], path)])]
        web['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(crumbs)]}
    graph = [ORG, WEBSITE, web] + list(extra)
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>'


CRUMBS = {}  # path -> [(name, path)] past Home, when the title alone isn't the right name


def head(title, desc, robots='', path='/', ld=()):
    indexed = 'noindex' not in robots
    robots = robots or 'index, follow, max-image-preview:large, max-snippet:-1'
    url = SITE + path
    seo = f'''
  <link rel="canonical" href="{url}" />
  <meta property="og:site_name" content="AI Project Hub" />
  <meta property="og:url" content="{url}" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="AI Project Hub: a shared brain for your Claude projects, on a desktop, a tablet, and a laptop" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="{SOCIAL}" />
  <link rel="alternate" type="text/plain" title="AI Project Hub for AI assistants (llms.txt)" href="/llms.txt" />
  {ld_json(path, title, desc, ld)}''' if indexed else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <!-- Google Search Console: proves getaiprojecthub.com is ours (needed for Google sign-in brand verification). Keep it. -->
  <meta name="google-site-verification" content="gZs-N-mG1hgnbAYeKJ3I3-_aKPQKovTtpEwuGJue6WQ" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta name="robots" content="{robots}" />
  <meta name="theme-color" content="#081529" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:type" content="website" />
  <meta property="og:image" content="{SOCIAL}" />{seo}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/assets/brand/favicon-32.png" type="image/png" sizes="32x32" />
  <link rel="apple-touch-icon" href="/assets/brand/favicon-180.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/style.css" />
  <script src="/assets/bm-config.js" defer></script>
  <script src="/assets/bm-track.js" defer></script>
  <script src="/assets/bm-download.js" defer></script>
  <script type="module" src="/assets/bm-auth.js"></script>
</head>
<body>
'''


def header(on=''):
    links = [('/', 'Overview', 'home'), ('/#features', 'Features', 'features'), ('/pricing/', 'Pricing', 'pricing'), ('/privacy.html', 'Privacy', 'privacy'), ('/terms.html', 'Terms', 'terms')]
    nav = ''.join(f'\n        <a href="{h}"{" class=\"on\"" if k == on else ""}>{l}</a>' for h, l, k in links)
    return f'''  <header>
    <div class="wrap nav">
      <a class="brand" href="/" aria-label="AI Project Hub, home">
        <img class="logo" src="/assets/brand/logo.svg" alt="AI Project Hub" width="273" height="64" />
      </a>
      <nav class="nav-links">{nav}
      </nav>
      <div class="nav-cta">
        <a class="btn btn-ghost" href="/account/login/" data-bm-account>Log in</a>
        <a class="btn btn-primary" href="/account/signup/" data-dl data-dl-short><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" width="16" height="16" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg><span data-dl-label>Download free</span></a>
      </div>
    </div>
  </header>
'''


FOOTER = f'''  <footer>
    <div class="wrap">
      <div class="foot-grid">
        <div class="foot-brand">
          <a class="brand" href="/" aria-label="AI Project Hub, home">
            <img class="logo" src="/assets/brand/logo-dark.svg" alt="AI Project Hub" width="273" height="64" />
          </a>
          <a class="by" href="https://vcinnovationsgroup.com/">by VC Innovations Group, LLC</a>
        </div>
        <div class="foot-links">
          <div class="foot-col">
            <h4>AI Project Hub</h4>
            <a href="/">Overview</a>
            <a href="/#features">Features</a>
            <a href="/pricing/">Pricing</a>
            <a href="/account/">Your account</a>
            <a href="/privacy.html">Privacy Statement</a>
            <a href="/terms.html">Terms of Service</a>
          </div>
          <div class="foot-col">
            <h4>Studio</h4>
            <a href="https://vcinnovationsgroup.com/">vcinnovationsgroup.com</a>
          </div>
          <div class="foot-col">
            <h4>Contact</h4>
            <a href="/contact/">Contact us</a>
          </div>
        </div>
      </div>
      <div class="foot-bottom">
        <span>© 2026 VC Innovations Group, LLC. All rights reserved.</span>
        <span>AI Project Hub · under development</span>
      </div>
    </div>
  </footer>
</body>
</html>
'''

def qty_box(key, hidden=False):
    """Device Qty: - [2] +, never under the 2 that Pro includes. assets/bm-auth.js (qtyBox) runs it."""
    return f'''<div class="qty" id="{key}"{' hidden' if hidden else ''}>
      <label for="{key}-in">Device Qty</label>
      <div class="qty-ctl"><button type="button" data-step="-1" aria-label="One device fewer">&minus;</button><input id="{key}-in" type="text" inputmode="numeric" maxlength="2" value="2" autocomplete="off" /><button type="button" data-step="1" aria-label="One device more">+</button></div>
      <span class="qty-note" aria-live="polite">Included</span>
    </div>'''


OAUTH = f'''    <div class="oauth">
      <button type="button" class="btn btn-oauth" data-provider="google">{GOOGLE}Continue with Google</button>
      <button type="button" class="btn btn-oauth" data-provider="github">{GITHUB}Continue with GitHub</button>
    </div>
    <div class="or-line">or with email</div>
'''


# ---------- the new design's shell (Nov 28): ticker, header over a dark band, footer. Styles: /site.css ----------
import time
BUILD = time.strftime('%Y%m%d%H%M')


def new_head(title, desc, robots='', path='/', ld=()):
    h = head(title, desc, robots, path, ld)
    h = h.replace('family=Noto+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400', 'family=Heebo:wght@400;500;600;700;800')
    # a new build changes the address, so browsers fetch the new styles and script instead of an old saved copy
    h = h.replace('href="/style.css"', f'href="/site.css?v={BUILD}"')
    return h.replace('src="/assets/bm-auth.js"', f'src="/assets/bm-auth.js?v={BUILD}"')


def ticker():  # not shown since Dec 3 (Vinny: no scrolling bar); kept in case it comes back
    # The guarantee first (Chris, Nov 28), then the holiday price with its monthly figure.
    ends = SALE_ENDS.replace(' ', '&nbsp;')
    month = f'{PRO_SALE / 12:.2f}'
    g = f'<b>{REFUND_DAYS}-day money-back guarantee:</b>&nbsp;cancel within {REFUND_DAYS} days of your first payment and get a refund. <a href="/pricing/">Subscribe Today</a>'
    h = f'<b>Holiday price:</b>&nbsp;your first year of Pro is <b>&nbsp;${PRO_SALE}&nbsp;</b>(about ${month} a month), regularly ${PRO_YEAR} a year. Sign up by {ends}. <a href="/pricing/">Subscribe Today</a>'
    spans = [f'<span>{g}</span>'] + [f'<span aria-hidden="true">{x}</span>' for x in [h, g, h, g, h, g, h]]
    return '<div class="topbar" role="region" aria-label="Offer"><div class="ticker">' + ''.join(spans) + '</div></div>\n'


def new_header(on=''):
    links = [('/', 'Home', 'home'), ('/features/', 'Features', 'features'), ('/guides/', 'Guides', 'guides'), ('/pricing/', 'Pricing', 'pricing'), ('/pricing/#faq', 'Questions', 'faq')]
    nav = ''.join(f'<a href="{h}"{" class=\"on\"" if k == on else ""}>{l}</a>' for h, l, k in links)
    mnav = ''.join(f'<a href="{h}">{l}</a>' for h, l, k in links)
    return f'''
<header>
  <div class="wrap nav">
    <a class="logo" href="/" aria-label="AI Project Hub, home"><img src="/assets/brand/logo-dark.svg" alt="AI Project Hub" width="273" height="64" /></a>
    <nav class="nav-links">
      {nav}
    </nav>
    <div class="nav-cta">
      <a class="btn btn-line" href="/account/login/" data-bm-account>Log in</a>
      <a class="btn btn-blue" href="/account/signup/" data-dl data-dl-short><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" width="16" height="16" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg><span data-dl-label>Download free</span></a>
      <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" onclick="var h=this.closest('header');h.classList.toggle('open');this.setAttribute('aria-expanded',h.classList.contains('open'))"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    </div>
    <nav class="mnav" onclick="if(event.target.tagName==='A')this.closest('header').classList.remove('open')">{mnav}<hr /><a href="/account/login/" data-bm-account>Log in</a></nav>
  </div>
</header>

'''


# the header is see-through over the dark band at the top; once the page moves, it gets its own background
STUCK = """<script>(function(){var b=document.querySelector('.sitebar');function f(){b.classList.toggle('scrolled',window.scrollY>8)}addEventListener('scroll',f,{passive:true});f()})()</script>

"""


WAVE = '<svg class="wave" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true"><path fill="#ffffff" d="M790.5,93.1c-59.3-5.3-116.8-18-192.6-50c-29.6-12.7-76.9-31-100.5-35.9c-23.6-4.9-52.6-7.8-75.5-5.3c-10.2,1.1-22.6,1.4-50.1,7.4c-27.2,6.3-58.2,16.6-79.4,24.7c-41.3,15.9-94.9,21.9-134,22.6C72,58.2,0,25.8,0,25.8V100h1000V65.3c0,0-51.5,19.4-106.2,25.7C839.5,97,814.1,95.2,790.5,93.1z"/></svg>'
WASH = '<img class="wash" src="/assets/brand/logo-mark.svg" alt="" style="{}" />'


def page_hero(kicker='', h1='', lede='', extra='', bare=False):
    # The band at the top of every page but the home page: the home hero's colors, our washed-out mark, and the wave.
    inner = ''
    if kicker: inner += f'\n    <span class="kicker">{kicker}</span>'
    if h1: inner += f'\n    <h1>{h1}</h1>'
    if lede: inner += f'\n    <p class="lede">{lede}</p>'
    return f'''<section class="page-hero{' bare' if bare else ''}">
  {WASH.format('right:-170px;top:-120px;width:640px;height:640px;opacity:.06')}
  <div class="wrap">{inner}{extra}
  </div>
  {WAVE}
</section>
'''


ENT = io.open(os.path.join(D, '_ent.html'), encoding='utf-8').read().replace('{{EMAIL}}', EMAIL)
NEW_FOOTER = f'''
<footer>
  {WASH.format('left:-200px;top:-120px')}
  <div class="wrap">
    <div class="f-grid">
      <div><img src="/assets/brand/logo-dark.svg" alt="AI Project Hub" width="273" height="64" /><p>A desktop app for Claude, by VC Innovations Group, LLC.</p></div>
      <div><h4>AI Project Hub</h4><a href="/">Overview</a><a href="/features/">Features</a><a href="/pricing/">Pricing</a><a href="/account/">Your account</a></div>
      <div><h4>Guides</h4><a href="/guides/getting-started/">Getting started</a><a href="/guides/schedule-claude-code/">Run Claude Code on a schedule</a><a href="/guides/manage-claude-code-sessions/">Manage Claude Code sessions</a><a href="/guides/shared-memory-for-claude/">A shared memory for Claude</a><a href="/guides/claude-code-on-two-computers/">Claude Code on two computers</a></div>
      <div><h4>Company</h4><a href="https://vcinnovationsgroup.com/">vcinnovationsgroup.com</a><a href="/privacy.html">Privacy Statement</a><a href="/terms.html">Terms of Service</a><a href="/contact/">Contact us</a></div>
    </div>
    <div class="f-bottom"><span>&copy; 2026 VC Innovations Group, LLC. All rights reserved.</span><span>AI Project Hub</span></div>
    <p class="legal-line">Not affiliated with Anthropic. Claude is a trademark of Anthropic, PBC.</p>
  </div>
</footer>
{ENT}
</body>
</html>
'''


PUBLIC = []  # the pages search engines and AI assistants should find (sitemap.xml, llms.txt)


def page(path, title, desc, body, on='', robots='', legacy=False, ld=(), lastmod=''):
    full = os.path.join(D, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    url = '/' + path.replace('index.html', '')
    if 'noindex' not in robots:
        PUBLIC.append((url, title, desc, lastmod))
    if legacy:  # the internal pricing matrix keeps the old look (style.css)
        html = head(title, desc, robots, url, ld) + header(on) + body + FOOTER
    else:
        html = new_head(title, desc, robots, url, ld) + '<div class="sitebar">\n' + new_header(on).rstrip() + '\n</div>\n' + STUCK + body + NEW_FOOTER
    io.open(full, 'w', encoding='utf-8', newline='\n').write(html)


# ---------- shared bits for the home and pricing pages ----------
YES = '<span class="yes" aria-label="Included">&#10003;</span>'
NO = '<span class="no" aria-label="Not included">&ndash;</span>'

# The plans: Free (Vinny, Nov 30), Pro, and Enterprise; Contact us opens the Enterprise form. One block for the
# home and pricing pages. The app says the same words (its app/src/pricing.ts): change both together.
PLANS = '''
    <div class="plans three">
      <div class="plan">
        <h3>Free</h3>
        <p class="for">For getting to know AI Project Hub on one computer.</p>
        <div class="price"><strong>$0</strong></div>
        <p class="monthly">No card needed</p>
        <p class="app-only">The AI runs on the Claude plan you already have.</p>
        <p class="sub">No time limit. Upgrade to Pro whenever you like.</p>
        <ul>
          <li>Your Claude Code threads and claude.ai chats in one window</li>
          <li>1 group, with its shared brain</li>
          <li>Build bots to see how they work (they aren't saved and can't run)</li>
          <li>One computer</li>
          <li class="not">No running bots</li>
          <li class="not">No Teams or sharing</li>
          <li class="not">No second computer</li>
        </ul>
        <a class="btn btn-line" href="/account/signup/" data-dl><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" width="18" height="18" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg><span data-dl-label>Download free</span></a>
      </div>
      <div class="plan main">
        <span class="tag">Holiday price</span>
        <h3>Pro</h3>
        <p class="for">For one person keeping their own work organized.</p>
        <div class="price"><s>$39</s><strong>$29</strong><small>/ year</small></div>
        <p class="monthly">About $2.42 a month your first year</p>
        <p class="app-only">You pay for the app only; the AI runs on the Claude plan you already have.</p>
        <p class="sub">Regularly $39/year. Holiday price for sign-ups through January 31, 2027.</p>
        <ul>
          <li>Shared brain, groups, bots, and all your Claude work in one window</li>
          <li>Use it on up to two devices, kept in sync</li>
          <li>Share threads, projects, and groups with people you invite; no business Claude account needed</li>
        </ul>
        <div class="addon">
          <p class="addon-h"><b>Add-on: extra devices</b><span>$5 a year each</span></p>
          <small>2 devices are included. Add more when you sign up or any time after. Part way through a year, you pay only for the months left.</small>
        </div>
        <a class="btn btn-blue" href="/account/signup/?plan=pro">Get Pro</a>
        <p class="refund"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>30-day money-back guarantee</p>
      </div>
      <div class="plan">
        <h3>Enterprise</h3>
        <p class="for">For companies that want every team working from the same notes.</p>
        <div class="price"><strong style="font-size:40px">Let's talk</strong></div>
        <p class="sub">Priced for your company, by seats and departments.</p>
        <ul>
          <li>Everything in Pro, for every seat</li>
          <li>A dedicated server that keeps your company's threads available</li>
          <li>Admin controls, onboarding help, and priority support</li>
          <li>Invoice billing</li>
        </ul>
        <a class="btn btn-line" href="#" onclick="document.getElementById('ent').classList.add('open');return false">Contact us</a>
      </div>
    </div>
    <p class="note">Free has no time limit. On Pro, cancel within 30 days of your first payment for a full refund.</p>
'''

COMPARE = [  # each row: Free, Pro, Enterprise. Free's column is what the app's locks allow (its app/src/plans.ts).
    ('Your Claude work', None),
    ('Every Claude Code thread, from the Claude app and the terminal', (YES, YES, YES)),
    ('claude.ai chats and Projects, live', (YES, YES, YES)),
    ('Reply in a thread: pictures, lists, a queue, Claude asks first', (YES, YES, YES)),
    ('File viewer for files Claude mentions', (YES, YES, YES)),
    ('Bots', None),
    ('Build a bot from a template or plain words, to see how it works', (YES, YES, YES)),
    ('Save bots and run them, test runs included', (NO, YES, YES)),
    ('Schedules, after each commit, and runs with the app closed', (NO, YES, YES)),
    ('Inbox, run history, and house rules for your bot runs', (NO, YES, YES)),
    ('Skills, plugins, and connectors in bot runs', (NO, YES, YES)),
    ('Organize and share', None),
    ('Groups: projects, threads, bots, and files by client or task', ('1 group', 'Unlimited', 'Unlimited')),
    ('Group brains: shared background for runs and replies', ('In your 1 group', YES, YES)),
    ('Teams: make or join one', (NO, YES, YES)),
    ('Share threads, projects, and groups with people you invite', (NO, YES, YES)),
    ('Your company', None),
    ('A dedicated server that hosts your threads, always available', (NO, NO, YES)),
    ('Groups across departments, teams, or the whole company', (NO, NO, YES)),
    ('Shared company, department, and team knowledge in linked threads, projects, and bots', (NO, NO, YES)),
    ('Admin controls, onboarding help, and priority support', (NO, NO, YES)),
    ('Invoice billing', (NO, NO, YES)),
    ('Devices', None),
    ('Devices included', ('1', '2', '2 per seat')),
    ('Add-on: more devices', (NO, f'${DEVICE_YEAR} a year each', 'Ask us')),
    ("Use your laptop with your desktop's work, live", (NO, YES, YES)),
]


def compare_table():
    rows = []
    for label, cells in COMPARE:
        if cells is None:
            rows.append(f'<tr class="grp"><th colspan="4">{label}</th></tr>')
        else:
            rows.append(f'<tr><th scope="row">{label}</th>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>')
    body = '\n          '.join(rows)
    return f'''<div class="table-wrap">
        <table class="compare compare-3">
          <thead><tr><th></th><th>Free</th><th class="hl">Pro</th><th>Enterprise</th></tr></thead>
          <tbody>
          {body}
          </tbody>
        </table>
      </div>'''


# ---------- structured data: the app (home, pricing, features) ----------
import datetime
APP = {
    '@type': 'SoftwareApplication', '@id': SITE + '/#app', 'name': 'AI Project Hub', 'url': SITE + '/',
    'applicationCategory': 'DeveloperApplication', 'applicationSubCategory': 'Claude Code desktop app',
    'operatingSystem': 'Windows 10, Windows 11, macOS',
    'description': 'A desktop app for Claude Code and claude.ai: every Claude Code thread and claude.ai chat in one window, groups with a shared brain Claude reads, bots that run Claude Code on a schedule, two linked devices, and sharing. Runs on your own Claude Pro or Max plan.',
    'softwareRequirements': 'Claude Code and a Claude Pro or Max plan',
    'image': SOCIAL, 'screenshot': [SITE + '/assets/shots/hero-devices.png', SITE + '/assets/shots/bot-flow.png', SITE + '/assets/shots/laptop-large.png'],
    'publisher': {'@id': SITE + '/#org'}, 'author': {'@id': SITE + '/#org'},
    'featureList': ['Every Claude Code session from the Claude app and the terminal in one list', 'claude.ai chats and Projects, live, with replies',
                    'Groups of projects, threads, chats, bots, and files', 'A shared brain per group, kept current by a keeper you approve',
                    'Bots that run Claude Code on a schedule or after each commit, read-only by default', 'Runs with the app closed',
                    'Token limits per run and per day', 'Two linked devices, encrypted end to end', 'Teams and sharing with view or edit access'],
    'offers': [
        {'@type': 'Offer', 'name': 'Free', 'price': '0', 'priceCurrency': 'USD', 'url': SITE + '/pricing/', 'availability': 'https://schema.org/InStock'},
        {'@type': 'Offer', 'name': 'Pro, first year (holiday price)', 'price': str(PRO_SALE), 'priceCurrency': 'USD', 'url': SITE + '/pricing/',
         'availability': 'https://schema.org/InStock', 'priceValidUntil': datetime.datetime.strptime(SALE_ENDS, '%B %d, %Y').date().isoformat(),
         'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': str(PRO_SALE), 'priceCurrency': 'USD', 'billingDuration': 'P1Y', 'unitText': 'year'}},
        {'@type': 'Offer', 'name': 'Pro', 'price': str(PRO_YEAR), 'priceCurrency': 'USD', 'url': SITE + '/pricing/', 'availability': 'https://schema.org/InStock',
         'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': str(PRO_YEAR), 'priceCurrency': 'USD', 'billingDuration': 'P1Y', 'unitText': 'year'}},
    ],
}


# ---------- home ----------
# The home page is its own design (Vinny, Nov 28: the Virtuware template's layout, mocked up in _Mockups/virtuware/):
# _home.html holds its styles and body; the prices, dates, and email come from the constants at the top.
HOME = io.open(os.path.join(D, '_home.html'), encoding='utf-8').read().replace('{{PLANS}}', PLANS.strip('\n'))
for k, v in {'SALE': PRO_SALE, 'YEAR': PRO_YEAR, 'ENDS_NB': SALE_ENDS.replace(' ', '&nbsp;'), 'ENDS': SALE_ENDS, 'REFUND': REFUND_DAYS, 'EMAIL': EMAIL}.items():
    HOME = HOME.replace('{{' + k + '}}', str(v))
import _home_story  # the hero story and the problems box (Dec 3)
for k in ('STORY_STYLE', 'STORY_LINES', 'STORY_STAGE', 'STORY_NAV', 'PROBLEMS', 'STORY_SCRIPT'):
    assert HOME.count('{{' + k + '}}') == 1, k
    HOME = HOME.replace('{{' + k + '}}', getattr(_home_story, k))
assert '{{' not in HOME
HOME = HOME.replace('<div class="offset-img"><img src="/assets/shots/laptop-large.png"', '<div class="offset-img"><picture><source srcset="/assets/shots/laptop-large.webp" type="image/webp" /><img src="/assets/shots/laptop-large.png"', 1)
HOME = HOME.replace('width="995" height="651" loading="lazy" /></div>', 'width="995" height="651" loading="lazy" /></picture></div>', 1)
assert HOME.count('<picture>') == 1
page('index.html', 'AI Project Hub · A shared brain for Claude Code and claude.ai',
     'Desktop app for Claude Code on Windows and Mac: every Code thread and claude.ai chat in one place, a shared brain per project, and bots that run on a schedule.',
     HOME, 'home', ld=[APP])

# ---------- pricing ----------
PROMO_BAND = HOME[HOME.index('<section class="promo">'):HOME.index('</section>', HOME.index('<section class="promo">')) + 10].replace('href="#pricing"', 'href="/account/signup/?plan=pro"')

# The questions, from the reviewed mockup (Nov 29).
FAQ = [
    ('Do I need a Claude plan?', 'Yes, Claude Pro or Max. AI Project Hub runs Claude Code on your computer under your own Claude account (the Claude desktop app includes it). It never uses an API key and never charges for AI.'),
    ('I mostly use claude.ai. Is it for me?', 'Yes. Your claude.ai chats and Projects show next to your Claude Code threads, and you can reply from AI Project Hub. Chats in a group feed its shared brain; the brain is sent with Claude Code threads and bots.'),
    ('How does the holiday price work?', 'Sign up by January 31, 2027 and your first year is $29. It renews at $39 a year.'),
    ('Is there a free version?', "Yes. Free has your Claude Code threads and claude.ai chats, 1 group with its shared brain, and one computer, with no time limit and no card. You can build bots to see how they work, but they aren't saved and can't run, and Teams and sharing need Pro. There's no timed trial of Pro, but it has a 30-day money-back guarantee: cancel within 30 days of your first payment and you get a full refund."),
    ('What happens if my Pro plan ends?', "Your account goes back to Free, and nothing you made is deleted. Saved bots stop running until you're on Pro again. If you have more than one group, the oldest one that isn't archived stays open and the others are locked. Archive it to open the next one; after a change like that, it stays put for 30 days. The computer you added first keeps working, and you can switch to another."),
    ('What are the two devices?', "Pro works on up to two devices, like a desktop and a laptop. Link them once and your work stays in sync, whichever one you're on. Free works on one."),
    ('Can I use more than two devices?', "Yes, with Pro and the add-on: $5 a year for each device past the two Pro includes. Pick it when you subscribe, or add it any time from the app or your account page. Added part way through a year, you pay only for the months left, counting the one you're in, and it renews with Pro. Take one off and it works until your renewal, with no refund for the rest of that year."),
    ("Is this allowed under Anthropic's terms? Will it affect my Claude account?", "AI Project Hub runs Anthropic's own Claude Code on your computer, signed in to your own Claude account, the same as running it yourself. It never shares your account or uses an API key, and your usage counts against your plan like any Claude Code session. Anthropic's terms and usage policies still apply to what you ask Claude to do."),
    ('Is there a Mac version?', 'Yes. AI Project Hub runs on Windows 10 and 11 and on Mac. Your account page offers the download for your computer, on Free or Pro.'),
    ('Where does my data live?', 'On your computer. Projects, threads, groups, brains, bots, and reports stay there. Our server keeps only your account, plan, devices, and teams. When your laptop works on your desktop, everything between them is encrypted end to end.'),
    ('What if my desktop is off?', "Your laptop can't reach it until it's back on, since your work and Claude Code run on the desktop. Scheduled bots run whenever the desktop is on, even with AI Project Hub closed, and a missed run starts when it's back."),
    ('Can I share threads with someone else?', 'Yes, with Pro. Invite people by email and share threads, projects, and groups with them. Nobody needs a business Claude account; each person uses their own Claude plan. The people you invite need Pro too.'),
]
import re as _re
FAQ_LD = {'@type': 'FAQPage', '@id': SITE + '/pricing/#faq', 'mainEntity': [
    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': _re.sub('<[^>]+>', '', a)}} for q, a in FAQ]}
FAQ_HTML = '\n'.join(f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))

page('pricing/index.html', 'AI Project Hub pricing · Free, Pro, and Enterprise', f'AI Project Hub is free to start. Pro is ${PRO_SALE} your first year, then ${PRO_YEAR} a year: bots, unlimited groups, Teams, and two devices. Windows or Mac.',
     page_hero('Pricing', 'Download free. Upgrade when you\'re ready.',
               'Free is for getting to know AI Project Hub on one computer. Pro adds running bots, unlimited groups, Teams, and a second device. Enterprise adds a server for your company, so departments and teams work from the same notes. The AI runs on the Claude plan you already have.',
               PLANS) + f'''
<section class="plain" id="compare">
  <div class="wrap">
    <div class="sec-head"><span class="kicker">Compare</span><h2>Free, Pro, and Enterprise, side by side</h2></div>
    {compare_table()}
  </div>
</section>

<section class="dark alt" id="faq">
  {WASH.format('left:-200px;bottom:-200px')}
  <div class="wrap faq-grid">
    <div>
      <span class="kicker">Questions</span>
      <h2>Before you buy</h2>
      <p style="margin-top:14px">Still wondering about something? <a class="text-link" style="color:var(--blue2)" href="/contact/">Write to us</a>.</p>
      <div class="underline"></div>
    </div>
    <div class="faq">
{FAQ_HTML}
    </div>
  </div>
</section>

{PROMO_BAND}
''', 'pricing', ld=[{'@type': 'SoftwareApplication', '@id': SITE + '/#app', 'name': 'AI Project Hub', 'operatingSystem': APP['operatingSystem'], 'applicationCategory': APP['applicationCategory'], 'offers': APP['offers']}, FAQ_LD])

# ---------- privacy ----------
# From "20261128-VC_Innovations_Group_Privacy_Statement.docx" (Vinny, Nov 28). Keep it word for word with that document.
PRIVACY_EMAIL = 'privacy@vcinnovationsgroup.com'
PRIVACY_DATE = 'November 28, 2026'
LEGAL_UPDATED = 'December 4, 2026'  # AI Project Hub notices: the Free plan; refunds from the first payment
PM = f'<a href="mailto:{PRIVACY_EMAIL}">{PRIVACY_EMAIL}</a>'


def ptable(head_cells, rows):
    th = ''.join(f'<th>{h}</th>' for h in head_cells)
    body = ''.join('<tr>' + f'<th>{r[0]}</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>' for r in rows)
    return f'<div class="table-wrap ptable-wrap"><table class="ptable"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


COLLECT = ptable(['Category', 'Examples', 'Source', 'Purpose', 'Retention'], [
    ('Account and profile information', 'Name, email address, organization name, job title, username, and password (stored in hashed form)', "You, or your organization's administrator", 'Creating and managing accounts, authentication, customer support', 'Life of your account; deleted within 30 days of account closure'),
    ('Third-party sign-in data', 'Name, email address, and profile ID from Google, GitHub, or another sign-in provider a Product supports, if you choose that method', 'The sign-in provider, with your authorization', 'Authentication, account creation', 'Life of your account; deleted within 30 days of account closure'),
    ('Business contact and sales information', 'Name, company, title, business email, phone number, and our communications with you', 'You; events; public business sources', 'Responding to inquiries, sales, marketing about our Products', '24 months after our last interaction, unless you become a Customer'),
    ('Billing information', 'Billing contact, billing address, plan and purchase history, card brand and last four digits. Full card numbers are collected by our payment processor', 'You; our payment processor', 'Billing, fraud prevention, tax and accounting', '7 years after the transaction, for tax and accounting requirements'),
    ('Customer Content', 'Files, documents, prompts, AI-generated outputs, project data, and data from integrations you connect', 'Customers and Authorized Users', 'Providing the Services (see Sections 3 and 5)', 'As directed by the Customer; deleted within 30 days after the account or Customer Agreement ends, unless the Customer Agreement says otherwise'),
    ('Usage and device data', 'IP address, browser and device type, operating system, app version, log and diagnostic data, features used, pages viewed, timestamps', 'Your device, automatically', 'Operating, securing, troubleshooting, and improving the Services', '13 months'),
    ('Approximate location', 'City or region inferred from IP address', 'Your device, automatically', 'Security, fraud prevention, localization', '13 months'),
    ('Connection and security logs', 'IP address, device identifier, timestamps, sign-in attempts, and connection events (such as when a device connects to our servers). Logs do not include the content of your messages or files', 'Your device, automatically', 'Security, fraud and abuse prevention, troubleshooting, and keeping the Services running', '90 days, or longer if needed to investigate a specific security incident or comply with law'),
    ('Support and feedback', 'Support requests, messages, survey responses, and ratings you give AI outputs', 'You', 'Customer support, improving the Services', '3 years after the request is resolved'),
])

SHARE = ptable(['Recipient', 'What We Share', 'Why'], [
    ('Sub-processors and service providers (cloud hosting, AI Providers, email delivery, analytics, customer support tools)', 'The information each provider needs to perform its function, which may include Customer Content', 'To operate, secure, and improve the Services, under contracts that limit their use of the information and require confidentiality and security'),
    ('Your organization (for organization accounts)', "Your account information, your activity in the organization's workspace, and content you create there", 'The Customer controls its workspace; its administrators can view and manage Authorized User accounts and activity'),
    ('Payment processor', 'Billing information you provide at checkout', 'To process payments for your subscription'),
    ('Third-party integrations you enable', 'The information you direct us to send', "To carry out the integration; the third party's own privacy policy governs what it receives"),
    ('Sign-in providers', 'Authentication tokens, if you sign in with those services', 'To verify your identity and let you log in'),
    ('Professional advisers', 'Information as reasonably needed', 'Legal, accounting, audit, and insurance services, under confidentiality obligations'),
    ('Legal and safety authorities', 'Information as required to comply with law, enforce our terms, or protect rights and safety', 'Legal compliance and protection of users, the public, and the Company'),
])

page('privacy.html', 'Privacy Statement · AI Project Hub', 'How VC Innovations Group, LLC collects, uses, discloses, and protects personal information for AI Project Hub and its other applications.', f'''
{page_hero('VC Innovations Group, LLC', 'Privacy Statement', extra='<p class="meta">Applies to AI Project Hub and other applications operated by VC Innovations Group, LLC<br />Effective Date: ' + PRIVACY_DATE + ' · Last Updated: ' + LEGAL_UPDATED + '</p>')}
  <section class="legal">
    <div class="wrap">
      <div class="prose">
        <p>VC Innovations Group, LLC, a Texas limited liability company ("VC Innovations Group, LLC," "Company," "we," "us," or "our"), builds and operates software applications, websites, and related services, including AI Project Hub. Each application is a "Product," and our Products together with our websites, support, and communications are the "Services." This Privacy Statement explains how we collect, use, disclose, and protect personal information in connection with the Services, and describes the choices and rights available to you.</p>
        <p>Our Products are built mainly for businesses and entrepreneurs, though individuals can use them too. The person or organization that signs up for a Product and agrees to its terms is our "Customer." That can be a company, or it can be you, if you sign up on your own. The people a Customer allows to use the Services, such as its employees, contractors, or collaborators, are "Authorized Users." Files, prompts, and other material that Customers and Authorized Users put into the Services, along with what the Services produce from it, are "Customer Content." We handle Customer Content differently from other information, as Section 3 explains.</p>
        <p>This Privacy Statement applies to every Product that links to it. A Product may also have a Product Notice that adds details specific to that Product (see Section 2). Some Products, such as WhereTo Trips, have their own standalone privacy statement, which applies to that Product instead of this one.</p>
        <p>The Services are available worldwide, unless a Product Notice says otherwise. We are based in the United States, and this Privacy Statement is written to meet U.S. federal and state requirements, including the California Consumer Privacy Act ("CCPA"), as amended by the California Privacy Rights Act ("CPRA"), and similar state laws, as well as the EU General Data Protection Regulation ("GDPR"), the UK GDPR, and the Swiss Federal Act on Data Protection. Section 12.4 describes additional rights for individuals outside the United States.</p>
        <p>Your use of the Services is also subject to our <a href="/terms.html">Terms of Service</a> or, if your organization has signed one, its written agreement with us, including any data processing addendum (the "Customer Agreement"). If the Customer Agreement conflicts with this Privacy Statement about Customer Content, the Customer Agreement controls.</p>

        <h2 id="s1">1. Scope and Eligibility</h2>
        <p>This Privacy Statement applies to personal information we collect from visitors to our websites, prospective customers, Customers, Authorized Users, and anyone who contacts us. It does not apply to:</p>
        <ul>
          <li>Customer Content that we process on a business Customer's behalf, which is governed by the Customer Agreement and that Customer's own privacy practices (see Section 3);</li>
          <li>the practices of third parties we do not own or control (see Section 7 and Section 10); or</li>
          <li>personal information about our own employees, contractors, and job applicants, which is covered by a separate notice.</li>
        </ul>
        <p>The Services are intended for individuals who are at least 18 years of age. By using the Services, you represent that you are at least 18 years old. We do not knowingly collect personal information from individuals under 18. If we learn that we have, we will take reasonable steps to delete it promptly. If you believe this has happened, please contact us using the information in Section 15.</p>

        <h2 id="s2">2. Product Notices</h2>
        <p>Each Product may have a Product Notice that supplements this Privacy Statement with information specific to that Product, such as additional categories of data, Product-specific sub-processors, or features that work differently. Product Notices are available in the Product and on this page. Where a Product Notice and this Privacy Statement conflict, the Product Notice controls for that Product only. The Product Notice for AI Project Hub is in <a href="#appendix-a">Appendix A</a>.</p>

        <h2 id="s3">3. Our Role: Customer Content and Information We Control</h2>
        <h3>3.1 Customer Content</h3>
        <p>When Customers and Authorized Users upload files, enter prompts, connect third-party tools, or create projects in the Services, we process that Customer Content to provide the Services. Some Products, including AI Project Hub, are built so that most Customer Content stays on your own devices or your organization's own servers and never reaches us. This Privacy Statement applies to Customer Content only to the extent we receive, store, or can access it. Who is responsible for it depends on the type of account.</p>
        <p><b>Organization accounts.</b> When a business or other organization is the Customer, we process Customer Content on its behalf and under its instructions, acting as its "service provider" or "processor" under applicable privacy laws. The Customer decides what goes into the Services, who can access it, and how long it is kept, and is responsible for giving any notices and obtaining any consents the law requires. If you are an Authorized User of an organization account, or your information appears in an organization's Customer Content, please direct privacy requests to that organization. If we receive a request directly, we will refer it to the Customer where we can identify it and will assist the Customer as the Customer Agreement and applicable law require.</p>
        <p><b>Individual accounts.</b> If you sign up on your own, you are the Customer, and you control your Customer Content. We handle it as described in this Privacy Statement and the applicable Terms of Service, and you can make privacy requests about it directly to us under Section 12.</p>
        <h3>3.2 Information We Control</h3>
        <p>We decide how and why to use account and profile information, billing information, information about visitors to our websites, usage and device data, support communications, and marketing information. For this information we act as a "business" or "controller" under applicable privacy laws. The rest of this Privacy Statement mainly describes how we handle this information, and also explains how we treat Customer Content where noted.</p>

        <h2 id="s4">4. Information We Collect</h2>
        <p>We collect the categories of personal information described below, depending on how you use the Services.</p>
      </div>
      {COLLECT}
      <div class="prose">
        <h3>4.1 Account Creation and Authentication</h3>
        <p>You may create an account yourself, or your organization's administrator may create one for you by giving us your name and email address. You may sign in in the following ways:</p>
        <ul>
          <li><b>Direct registration:</b> you create a username and password, which we store using industry-standard hashing. We never store your password in plain text and cannot view it.</li>
          <li><b>Google or GitHub sign-in:</b> the provider shares limited profile information you authorize (typically your name, email address, and profile identifier) so that we can create and verify your account. We do not receive your password for that provider.</li>
          <li><b>Single sign-on, where a Product offers it:</b> If your organization uses single sign-on, its identity provider confirms your identity to us and may share your name, email address, and role.</li>
        </ul>
        <p>Your use of a third-party sign-in service is also governed by that provider's privacy policy and terms.</p>
        <h3>4.2 Payment Information</h3>
        <p>If you buy a paid plan, payment is processed by Stripe, our payment processor. Card details are entered into its secure, PCI-DSS-compliant payment interface. We do not collect or store your full card number or card verification value (CVV). We receive only a token, the card brand, the last four digits, the expiration date, and the billing address, which we use to manage your subscription and invoices. Our payment processor's handling of payment data is governed by its own privacy policy.</p>
        <h3>4.3 Automatically Collected Information</h3>
        <p>When you use the Services, we automatically collect certain technical information, including device and browser type, operating system, app version, IP address, language settings, log and diagnostic data, and general usage data such as features used and pages viewed. This information helps us operate, secure, troubleshoot, and improve the Services. Our servers also keep connection and security logs, including IP addresses, so we can detect unauthorized access, prevent fraud and abuse, investigate incidents, and keep the Services running. Section 10 describes the cookies and similar technologies we use.</p>
        <h3>4.4 Information from Integrations</h3>
        <p>Some Products let you connect third-party services, such as Google Drive, Microsoft 365, Slack, or GitHub. When you connect one, we access the data you authorize, within the permissions you grant, to provide the feature you requested. We treat data obtained through an integration as Customer Content. You can disconnect an integration at any time in the Product settings or in the third-party service.</p>
        <h3>4.5 Sensitive Information</h3>
        <p>You do not need to give us sensitive personal information to use the Services. Your account log-in credentials in combination with your password are sensitive personal information under California law, and we use them only to authenticate you and secure your account. Please do not upload to the Services health information, payment card or bank account numbers, government identification numbers, biometric data, or information about children, unless your Customer Agreement expressly allows it and you have any consents the law requires.</p>

        <h2 id="s5">5. AI Features</h2>
        <p>Many of our Products include features powered by artificial intelligence, including large language models provided by third parties such as Anthropic ("AI Providers"). AI features work in one of two ways, and each Product Notice says which applies.</p>
        <p><b>Your own AI account.</b> Some Products, including AI Project Hub, connect to an AI service account that you hold yourself, such as a Claude subscription. Your prompts and content go from your device to that AI Provider under your own agreement with it, and that provider's terms and privacy policy govern how it handles them. We do not receive that content, and the AI Provider is not our sub-processor for it.</p>
        <p><b>AI provided through us.</b> Where a Product sends Customer Content to an AI Provider on our behalf, the relevant content, such as your prompt, files you select, and project context, is sent to the AI Provider to generate a response, which is returned to you in the Product. In that case the AI Provider acts as our sub-processor, and the commitments below apply.</p>
        <ul>
          <li><b>No model training.</b> We do not use Customer Content to train or fine-tune AI models, and our agreements with AI Providers do not permit them to use Customer Content to train their models.</li>
          <li><b>Retention by AI Providers.</b> AI Providers may keep inputs and outputs for a limited period, up to 30 days, to detect abuse and keep their services safe, and then delete them, unless a shorter or zero-retention arrangement applies.</li>
          <li><b>Service improvement.</b> We may use aggregated or de-identified information about how AI features are used, such as which features are used, response times, error rates, and ratings you give, to improve the Services. We do not attempt to re-identify de-identified information.</li>
          <li><b>Human access.</b> Our personnel access Customer Content only when needed to provide support you request, investigate security incidents or abuse, or comply with law.</li>
          <li><b>Accuracy.</b> AI-generated output can be inaccurate, incomplete, or out of date. Please review it before relying on it.</li>
          <li><b>No significant automated decisions.</b> We do not use AI to make decisions about you that produce legal or similarly significant effects.</li>
        </ul>

        <h2 id="s6">6. How We Use Information</h2>
        <p>We use the personal information described above for the following purposes:</p>
        <ol>
          <li>To provide, operate, and maintain the Services and your account.</li>
          <li>To process Customer Content to deliver the features you request, including AI features, as described in Section 5 and the Customer Agreement.</li>
          <li>To manage billing, payments, and subscriptions.</li>
          <li>To communicate with you, including service announcements, security alerts, and responses to support requests.</li>
          <li>To send you information about our Products where the law allows, with the option to unsubscribe at any time.</li>
          <li>To detect, investigate, and prevent fraud, abuse, and security incidents.</li>
          <li>To maintain, debug, analyze, and improve the Services and develop new Products, using aggregated or de-identified information where practical.</li>
          <li>To comply with legal obligations and enforce our terms.</li>
          <li>For any other purpose with your consent or at your direction.</li>
        </ol>
        <p>We use Customer Content only for purposes 2, 6, and 8, and only as the Customer Agreement permits. We do not use Customer Content for marketing.</p>

        <h2 id="s7">7. Disclosures to Third Parties</h2>
        <p>We disclose personal information only in the circumstances described below.</p>
      </div>
      {SHARE}
      <div class="prose">
        <p>We may also disclose information if required by law, subpoena, or other legal process, if we believe in good faith that disclosure is necessary to protect the rights, property, or safety of VC Innovations Group, LLC, our users, or the public, or in connection with a merger, acquisition, financing, or sale of company assets, subject to standard confidentiality protections.</p>
        <p>We do not sell personal information, and we do not share personal information for cross-context behavioral advertising.</p>
        <p>We maintain a current list of the sub-processors that may process Customer Content, available on request at {PM}, and we notify Customers of new sub-processors as the Customer Agreement requires.</p>

        <h2 id="s8">8. Data Storage and Processing Location</h2>
        <p>We store personal information and Customer Content on infrastructure located in the United States, provided by Supabase. Some sub-processors, including AI Providers, may process information in other countries. Wherever personal information is processed outside the United States, we require by contract that the recipient maintain appropriate safeguards to protect it.</p>

        <h2 id="s9">9. Data Retention</h2>
        <p>We retain personal information for as long as your account remains active or as needed to provide the Services, fulfill the purposes described in this Privacy Statement, comply with our legal obligations, resolve disputes, and enforce our agreements. When information is no longer needed, we securely delete, anonymize, or otherwise dispose of it in accordance with our written data retention schedule. The retention period for each category is set out in the table in Section 4.</p>
        <p>We keep Customer Content according to the Customer's instructions and the Customer Agreement. Customers can export their Customer Content before their account ends. After an account or Customer Agreement ends, we delete Customer Content within 30 days, and copies in backups are overwritten within 90 days, unless the law requires us to keep it longer.</p>

        <h2 id="s10">10. Cookies and Similar Technologies</h2>
        <p>We use cookies and similar technologies that are needed to run the Services, such as keeping you signed in, securing your account, and remembering your preferences. Where a Product or its website uses an analytics tool to understand how the Services are used, its Product Notice names it. We do not use advertising cookies, pixels, or SDKs inside our desktop applications. Our websites may use analytics and advertising technologies to measure traffic and ads and to show our ads to people who visited; the Product Notice for each website describes them and how to opt out. Our websites honor the Global Privacy Control browser signal as a request to opt out of any sale or sharing of personal information. Where required by applicable law, we will provide additional notice and obtain consent for non-essential technologies.</p>

        <h2 id="s11">11. Data Security</h2>
        <p>We implement administrative, technical, and physical safeguards designed to protect personal information against unauthorized access, alteration, disclosure, or destruction, including encryption of data in transit and at rest, access controls based on least privilege, logging and monitoring, and security reviews of our sub-processors. If we become aware of a security incident affecting personal information, we will notify affected Customers and individuals as the Customer Agreement and applicable law require. No method of transmission or storage is completely secure, and we cannot guarantee absolute security.</p>

        <h2 id="s12">12. Your Privacy Rights</h2>
        <p>Depending on where you live, you may have certain rights regarding your personal information under applicable law, which may include the right to:</p>
        <ul>
          <li>Access the personal information we hold about you.</li>
          <li>Correct inaccurate or incomplete information.</li>
          <li>Delete your personal information, subject to certain exceptions.</li>
          <li>Opt out of the sale or sharing of your personal information and of targeted advertising.</li>
          <li>Receive a copy of your information in a portable format (data portability).</li>
          <li>Opt out of profiling that produces legal or similarly significant effects, and limit the use of sensitive personal information, where those rights apply to you.</li>
          <li>Not be discriminated against for exercising your privacy rights.</li>
        </ul>
        <p>These rights apply to information we control. For Customer Content in an organization account, please contact the organization, as explained in Section 3.1.</p>
        <p>To exercise any of these rights, please contact us using the information in Section 15. We will respond to verifiable requests within the timeframes required by applicable law. You may use an authorized agent to submit a request on your behalf. We will ask the agent for written authorization signed by you, and we may ask you to verify your identity with us directly before we act. If we decline to act on your request, we will tell you why, and you may appeal by replying to our response or by writing to {PM} with "Appeal" in the subject line. We will respond to an appeal within 45 days and explain the reasons for our decision. You may also lodge a complaint with your state attorney general or other applicable regulator at any time, including if an appeal is denied.</p>
        <h3>12.1 Notice for U.S. State Residents</h3>
        <p>Residents of certain U.S. states, including California, Colorado, Connecticut, Texas, Virginia, Utah, and others with comprehensive privacy laws, may have additional rights to the extent those laws apply. In California, these rights also cover information collected in a business context, such as information about employees of our business Customers.</p>
        <p>In the past 12 months, we have collected the following categories of personal information, as described in Section 4: identifiers (such as name, email address, and IP address); commercial information (such as plan and purchase history); internet or other electronic network activity (such as usage data); approximate geolocation; professional or employment-related information (such as organization and job title); and sensitive personal information (account log-in credentials). We do not sell or share personal information, and we use sensitive personal information only as necessary to provide the Services, so we are not required to offer a separate right to limit its use.</p>
        <h3>12.2 Marketing Choices</h3>
        <p>You can unsubscribe from marketing emails at any time using the link in any marketing email or by contacting us. We will still send you service-related messages, such as security alerts and billing notices, while you have an account.</p>
        <h3>12.3 Access, Correction, and Account Deletion</h3>
        <p>To request access to, correction of, or deletion of your personal information, or to request deletion of your account, email us at {PM}. If your account is managed by an organization, some changes may need to be made by its administrator, and deleting your user account does not delete Customer Content that belongs to the organization.</p>
        <p>When we delete an account, we may keep limited information where we are required or permitted to, such as:</p>
        <ul>
          <li>Transaction and billing records we must keep to comply with tax, accounting, or other legal obligations.</li>
          <li>Information needed to resolve disputes, enforce our terms, or investigate suspected fraud or abuse.</li>
          <li>Information already provided to an integration or other third party at your direction, which that party controls under its own privacy policy.</li>
        </ul>
        <p>We will verify your identity before processing a deletion request (typically by confirming the request comes from the email address associated with your account) and will complete verified requests within the timeframe required by applicable law, generally within 45 days, which may be extended where the law permits. We will let you know if any information must be kept and why.</p>
        <h3>12.4 Individuals Outside the United States</h3>
        <p><b>European Economic Area, United Kingdom, and Switzerland.</b> For personal information we control, VC Innovations Group, LLC is the controller. We rely on the following legal bases:</p>
        <ul>
          <li><b>Contract:</b> to create and run your account and provide the Services you or your organization signed up for.</li>
          <li><b>Legitimate interests:</b> to secure, troubleshoot, and improve the Services (including by keeping connection and security logs such as IP addresses), prevent fraud and abuse, and market our Products to business contacts, where those interests are not overridden by your rights.</li>
          <li><b>Legal obligation:</b> to keep tax and accounting records and respond to lawful requests.</li>
          <li><b>Consent:</b> where the law requires it, such as for certain marketing emails or non-essential cookies. You can withdraw consent at any time.</li>
        </ul>
        <p>You have the right to access, correct, and delete your personal information, to restrict or object to our processing of it (including objecting to direct marketing at any time), and to receive it in a portable format. You can make a request using the contact details in Section 15, and we will respond within one month, which the law allows us to extend in some cases. You may also lodge a complaint with your local data protection authority or, in the UK, the Information Commissioner's Office.</p>
        <p><b>International transfers.</b> We are based in the United States and store information there. When we transfer personal information from the EEA, the UK, or Switzerland to the United States or another country, we rely on the European Commission's standard contractual clauses, the UK International Data Transfer Addendum, or another lawful transfer mechanism. You can ask us for a copy of the relevant safeguards.</p>
        <p><b>Other countries.</b> If you live in another country with privacy laws, such as Canada, Brazil, Australia, or Japan, you may have similar rights under local law. Contact us using the details in Section 15 and we will respond as that law requires.</p>

        <h2 id="s13">13. Children's Privacy</h2>
        <p>The Services are not directed to, and are not intended for use by, individuals under the age of 18. We do not knowingly collect personal information from children, and we do not sell or share the personal information of consumers under 16 years of age. See Section 1 for additional information.</p>

        <h2 id="s14">14. Changes to This Privacy Statement</h2>
        <p>We may update this Privacy Statement or any Product Notice from time to time to reflect changes in our practices, technology, legal requirements, or other factors. We will post the updated version with a revised "Last Updated" date. Where required by law or the Customer Agreement, we will provide additional notice, such as by email or in the Product, or obtain consent before material changes take effect. Your continued use of the Services after an update means the revised Privacy Statement applies to you.</p>

        <h2 id="s15">15. Contact Us</h2>
        <p>If you have questions, concerns, or requests about this Privacy Statement or our data practices, please contact us at:</p>
        <p><b>VC Innovations Group, LLC</b><br />Attn: Privacy Department<br />Email: {PM}<br />Mailing Address: 518 Benedict Ct, San Antonio, TX 78258, USA</p>

        <h2 id="appendix-a">Appendix A: AI Project Hub Product Notice</h2>
        <p class="meta">Effective Date: {PRIVACY_DATE}</p>
        <p>This Product Notice supplements the VC Innovations Group, LLC Privacy Statement for AI Project Hub. Terms defined in the Privacy Statement have the same meaning here. Where this notice and the Privacy Statement conflict, this notice controls for AI Project Hub.</p>
        <h3>A.1 About AI Project Hub</h3>
        <p>AI Project Hub is a desktop app for Windows and Mac, for people and companies who build with Claude Code. It organizes Claude Code threads, claude.ai chats, bots, and files into project groups, and lets you work on the same projects from more than one device. It is available as a Free plan with limited features, a Pro plan for individuals, and an Enterprise plan for companies, and is offered worldwide.</p>
        <h3>A.2 What Stays on Your Devices</h3>
        <p>AI Project Hub is designed so that your work stays with you. Your projects and code, bots and their runs and reports, Claude threads, and Claude account stay on your own computer. On the Enterprise plan, threads are kept on a server that your company runs. We do not receive or store this content.</p>
        <p>When you use AI Project Hub from a second device, messages between your devices pass through our relay server encrypted end to end, so we cannot read them. The relay delivers messages and does not store their content. Like our other servers, it keeps connection and security logs, such as IP addresses, device identifiers, and connection times, as described in Section 4 of the Privacy Statement.</p>
        <h3>A.3 What We Store</h3>
        <p>Our servers keep only what we need to run your account: your name, email address, and sign-in method; your plan and billing details; the names of your devices and the app version they run; your teams and roles; email addresses of people you invite (invitation codes are stored only as a one-way fingerprint); and the time each device last checked in. Passwords are stored only as a one-way hash. This information is hosted by Supabase in the United States and encrypted at rest.</p>
        <h3>A.4 AI Processing</h3>
        <p>AI Project Hub runs Claude Code under your own Claude Pro or Max subscription. It does not use an API key from us and does not charge for AI use. Your prompts and content go from your device to Anthropic under your own agreement with Anthropic, whose terms and privacy policy govern how it handles them. We do not receive that content, and the commitments in Section 5 of the Privacy Statement about AI provided through us do not apply.</p>
        <h3>A.5 Sign-In, Payment, and Cookies</h3>
        <p>You can sign in with an email address and password, or with Google or GitHub. If you use Google or GitHub, we receive only your name and email address. Payments are handled by Stripe, which collects your card details; we never store them. The AI Project Hub website keeps you signed in using your browser's local storage. It also uses PostHog to count visits and see which pages, buttons, and campaigns people use, and it may use advertising pixels (such as Google Ads, Meta, Reddit, or LinkedIn) to measure our ads and show them to people who visited. These tools may set cookies or similar identifiers. They never receive what you type, your passwords, or your payment details. They do not run if your browser sends Do Not Track or Global Privacy Control; you can also turn them off by emailing us at the address below.</p>
        <h3>A.6 Retention and Deletion</h3>
        <p>Account information is kept for as long as your account is open. You can ask us to delete your account and the information we hold by emailing us, and we will do so within 30 days, except for records we must keep by law. Content on your own devices or your company's server is under your control, and you can delete it at any time.</p>
        <h3>A.7 Contact</h3>
        <p>Questions about AI Project Hub can be sent to {PM}.</p>
      </div>
    </div>
  </section>
''', 'privacy')

# ---------- terms ----------
# The Terms of Service (Nov 29): _terms.html, made from VC_Innovations_Group_Terms_of_Service_DRAFT_v2_20261129.docx.
TERMS_DATE = 'November 28, 2026'
page('terms.html', 'Terms of Service · AI Project Hub', 'The Terms of Service for AI Project Hub and the other applications of VC Innovations Group, LLC.', page_hero('VC Innovations Group, LLC', 'Terms of Service', extra='<p class="meta">Applies to AI Project Hub and other applications operated by VC Innovations Group, LLC<br />Effective Date: ' + TERMS_DATE + ' · Last Updated: ' + LEGAL_UPDATED + '</p>') + '''
  <section class="legal">
    <div class="wrap">
      <div class="prose">
''' + io.open(os.path.join(D, '_terms.html'), encoding='utf-8').read() + '''
      </div>
    </div>
  </section>
''', 'terms')

BAND = page_hero(bare=True)

# ---------- account: sign up ----------
page('account/signup/index.html', 'Create your AI Project Hub account', 'Create your AI Project Hub account.', f'''
{BAND}  <main class="acct">
  <div class="acct-card" data-bm-page="signup">
    <ol class="steps" id="bm-steps" hidden></ol>
    <span class="kicker" id="su-kicker">Get started</span>
    <h1 id="su-title">Create your account</h1>
    <p class="acct-sub" id="su-sub">One account works in the AI Project Hub app and on this website.</p>
    <div id="bm-alert" class="alert" role="status" aria-live="polite"></div>
    <div id="su-start">
    {qty_box('buy-qty', True)}
{OAUTH}    <form id="bm-signup-form" novalidate>
      <div class="field"><label for="su-name">Your name</label><input id="su-name" name="name" type="text" autocomplete="name" required /></div>
      <div class="field"><label for="su-email">Email</label><input id="su-email" name="email" type="email" autocomplete="email" required /></div>
      <div class="field"><label for="su-password">Password <span class="hint">(min. 8 characters)</span></label>
        <div class="pw-field"><input id="su-password" name="password" type="password" autocomplete="new-password" minlength="8" required /><button type="button" class="pw-toggle" aria-label="Show password"></button></div></div>
      <label class="agree"><input type="checkbox" name="marketing_opt_in" /><span>Send me AI Project Hub news and product updates by email. (optional)</span></label>
      <button type="submit" class="btn btn-primary" id="su-submit">Create account</button>
    </form>
    <p class="fine">By continuing, you agree to the <a href="/terms.html">Terms of Service</a> and <a href="/privacy.html">Privacy Statement</a>.</p>
    </div>
    <div class="inbox" id="su-inbox" hidden>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/></svg>
      <h2>Check your inbox</h2>
      <p>We sent a link to <b id="su-inbox-email"></b>. Open it on this computer to finish creating your account<span id="su-inbox-next">, and it brings you straight to checkout</span>.</p>
      <p class="fine">Nothing there after a minute? Check spam, or send it again.</p>
      <button type="button" class="btn btn-ghost" id="su-resend">Send the link again</button>
      <p class="acct-links"><a href="#" id="su-restart">Use a different email</a></p>
    </div>
    <p class="acct-links" id="su-login">Already have an account? <a href="/account/login/" data-keep-query>Log in</a></p>
  </div>
  </main>
''', robots='noindex, follow')

# ---------- account: log in ----------
page('account/login/index.html', 'Log in to AI Project Hub', 'Log in to your AI Project Hub account.', f'''
{BAND}  <main class="acct">
  <div class="acct-card" data-bm-page="login">
    <ol class="steps" id="bm-steps" hidden></ol>
    <span class="kicker" id="li-kicker">Welcome back</span>
    <h1>Log in</h1>
    <p class="acct-sub" id="li-sub">Use the same account as the AI Project Hub app.</p>
    <div id="bm-alert" class="alert" role="status" aria-live="polite"></div>
    {qty_box('buy-qty', True)}
{OAUTH}    <form id="bm-login-form" novalidate>
      <div class="field"><label for="li-email">Email</label><input id="li-email" name="email" type="email" autocomplete="email" required /></div>
      <div class="field"><label for="li-password">Password</label>
        <div class="pw-field"><input id="li-password" name="password" type="password" autocomplete="current-password" required /><button type="button" class="pw-toggle" aria-label="Show password"></button></div></div>
      <button type="submit" class="btn btn-primary">Log in</button>
    </form>
    <p class="acct-links"><a href="/account/reset/">Forgot password?</a><span class="sep">·</span>New here? <a href="/account/signup/" data-keep-query>Create an account</a></p>
  </div>
  </main>
''', robots='noindex, follow')

# ---------- account: reset ----------
page('account/reset/index.html', 'Reset your AI Project Hub password', 'Reset the password for your AI Project Hub account.', f'''
{BAND}  <main class="acct">
  <div class="acct-card" data-bm-page="reset">
    <span class="kicker">Account</span>
    <h1>Reset your password</h1>
    <p class="acct-sub">We'll email you a link to set a new one. Signed up with Google or GitHub? Just log in with it.</p>
    <div id="bm-alert" class="alert" role="status" aria-live="polite"></div>
    <form id="bm-reset-request-form" novalidate>
      <div class="field"><label for="rs-email">Email</label><input id="rs-email" name="email" type="email" autocomplete="email" required /></div>
      <button type="submit" class="btn btn-primary">Send reset link</button>
    </form>
    <form id="bm-reset-set-form" novalidate style="display:none">
      <div class="field"><label for="rs-password">New password <span class="hint">(min. 8 characters)</span></label>
        <div class="pw-field"><input id="rs-password" name="password" type="password" autocomplete="new-password" minlength="8" required /><button type="button" class="pw-toggle" aria-label="Show password"></button></div></div>
      <button type="submit" class="btn btn-primary">Set new password</button>
    </form>
    <p class="acct-links"><a href="/account/login/">Back to log in</a></p>
  </div>
  </main>
''', robots='noindex, follow')

# ---------- contact (Nov 29): the form sends from our server (Edge Function site-contact) to support@, Reply-To the person ----------
page('contact/index.html', 'Contact us · AI Project Hub', 'Questions about AI Project Hub, billing, or a problem with the app? Write to us and we reply within one business day.', f'''
{BAND}  <main class="acct">
  <div class="acct-card" data-bm-page="contact">
    <span class="kicker">Contact</span>
    <h1>Write to us</h1>
    <p class="acct-sub">Questions, billing, or a problem with the app: we read every message and reply within one business day.</p>
    <div id="bm-alert" class="alert" role="status" aria-live="polite"></div>
    <form id="bm-contact-form" novalidate>
      <div class="field"><label for="ct-name">Your name</label><input id="ct-name" name="name" autocomplete="name" maxlength="120" required /></div>
      <div class="field"><label for="ct-email">Email</label><input id="ct-email" name="email" type="email" autocomplete="email" maxlength="254" required /></div>
      <div class="field"><label for="ct-topic">What is it about?</label><select id="ct-topic" name="topic"><option>A question</option><option>Billing or my plan</option><option>A problem with the app</option><option>Something else</option></select></div>
      <div class="field"><label for="ct-message">Message</label><textarea id="ct-message" name="message" rows="6" maxlength="5000" required></textarea></div>
      <div class="hp" aria-hidden="true"><label for="ct-website">Leave this empty</label><input id="ct-website" name="website" tabindex="-1" autocomplete="off" /></div>
      <button type="submit" class="btn btn-primary">Send</button>
    </form>
    <div class="thanks" id="bm-contact-done" hidden>
      <h2>Thanks, it's on its way</h2>
      <p class="acct-sub">We'll reply to <b id="ct-sent-to"></b> within one business day.</p>
      <p class="acct-links"><a href="/">Back to the home page</a></p>
    </div>
    <p class="fine">Or email <a href="mailto:{EMAIL}">{EMAIL}</a>. For privacy requests, <a href="mailto:privacy@vcinnovationsgroup.com">privacy@vcinnovationsgroup.com</a>.</p>
  </div>
  </main>
''')

# ---------- account: my account ----------
page('account/index.html', 'My account · AI Project Hub', 'Your AI Project Hub account: profile, plan and billing, downloads, devices, and sign-in.', f'''
{BAND}  <main class="acct acct-wide">
  <div class="acct-card" data-bm-page="account">
    <ol class="steps" id="bm-steps" hidden></ol>
    <p id="bm-gate" class="acct-sub">Loading your account...</p>
    <div class="handoff" id="bm-handoff" hidden>
      <span class="spin" aria-hidden="true"></span>
      <h2 id="ho-title">Taking you to secure checkout</h2>
      <p id="ho-text">Stripe handles your card; we never see it. You come right back here when you're done.</p>
      <div id="ho-choose" hidden>{qty_box('ho-qty')}
        <div class="code-box"><label for="ho-code">Promo code <i>(optional)</i></label>
          <div class="code-row"><input id="ho-code" type="text" maxlength="40" autocomplete="off" autocapitalize="characters" spellcheck="false" /><button type="button" class="btn btn-ghost" id="ho-apply">Apply</button></div>
          <p class="code-msg" id="ho-code-msg" role="status" aria-live="polite"></p></div>
        <button type="button" class="btn btn-primary" id="ho-continue">Continue to payment</button><a class="text-link" href="/account/">Go to your account</a></div>
      <div id="ho-alert" class="alert" role="status" aria-live="polite"></div>
      <div class="ho-actions" id="ho-actions" hidden><button type="button" class="btn btn-primary" id="ho-retry">Try again</button><a class="text-link" href="/account/">Go to your account</a></div>
    </div>
    <div id="bm-account" style="display:none">
      <div class="acct-top" id="acct-top">
        <span class="avatar" id="acct-avatar" aria-hidden="true"></span>
        <div><span class="kicker">My account</span><h1 id="acct-name"></h1><p class="acct-sub" id="acct-email"></p></div>
      </div>
      <nav class="acct-nav" aria-label="On this page"><a href="#sec-profile">Profile</a><a href="#sec-plan">Plan and billing</a><a href="#sec-dl">Download</a><a href="#sec-devices">Devices</a><a href="#sec-security">Sign-in</a><a href="#sec-email">Emails</a><a href="/account/enterprise/" id="nav-enterprise" hidden>Enterprise</a><a href="/admin/" id="nav-admin" hidden>Admin</a></nav>
      <div id="acct-alert" class="alert" role="status" aria-live="polite"></div>
      <div id="acct-invite" class="acct-row" hidden><div><span class="lbl">Enterprise invite</span><span class="val"></span></div><a class="btn btn-primary btn-small" href="/account/enterprise/">View invite</a></div>

      <section class="acct-sec" id="sec-profile">
        <h2 class="acct-section">Profile</h2>
        <div class="acct-row">
          <div><span class="lbl">Name</span><span class="val" id="pf-name"></span></div>
          <button type="button" class="btn btn-ghost btn-small" id="pf-name-edit">Edit</button>
        </div>
        <form class="acct-form" id="pf-name-form" hidden novalidate>
          <div class="field"><label for="pf-name-in">Your name</label><input id="pf-name-in" name="name" type="text" autocomplete="name" maxlength="120" required /></div>
          <div class="form-actions"><button type="submit" class="btn btn-primary btn-small">Save</button><button type="button" class="btn btn-ghost btn-small" data-cancel>Cancel</button></div>
        </form>
        <div class="acct-row">
          <div><span class="lbl">Email</span><span class="val" id="pf-email"></span><small class="hint" id="pf-email-hint"></small></div>
          <button type="button" class="btn btn-ghost btn-small" id="pf-email-edit">Change</button>
        </div>
        <form class="acct-form" id="pf-email-form" hidden novalidate>
          <div class="field"><label for="pf-email-in">New email</label><input id="pf-email-in" name="email" type="email" autocomplete="email" required /></div>
          <p class="hint">We'll send a link to the new address. Your email changes once you open it.</p>
          <div class="form-actions"><button type="submit" class="btn btn-primary btn-small">Send the link</button><button type="button" class="btn btn-ghost btn-small" data-cancel>Cancel</button></div>
        </form>
        <div class="acct-row"><div><span class="lbl">Member since</span><span class="val" id="acct-since"></span></div></div>
      </section>

      <section class="acct-sec" id="sec-plan">
        <h2 class="acct-section">Plan and billing</h2>
        <dl class="acct-facts">
          <dt>Plan</dt><dd id="acct-plan"></dd>
          <dt>Status</dt><dd id="acct-status"></dd>
          <dt id="acct-renew-row">Renews</dt><dd id="acct-renew"></dd>
          <dt id="acct-refund-row">Refund</dt><dd id="acct-refund"></dd>
        </dl>
        <div class="acct-billing" id="acct-billing" style="display:none">
          <div id="bm-bill-alert" class="alert" role="status" aria-live="polite"></div>
          <p class="acct-sub" id="acct-bill-text"></p>
          <div id="acct-buy-addon" style="display:none">{qty_box('buy-more')}</div>
          <button type="button" class="btn btn-primary" id="bm-buy" style="display:none">Get Pro</button>
          <button type="button" class="btn btn-ghost" id="bm-manage" style="display:none">Manage billing</button>
        </div>
        <p class="fine">Manage billing opens Stripe, where you can change your card, get receipts, or cancel. Cancel within {REFUND_DAYS} days of your first payment for a full refund. We never see or keep your card.</p>
      </section>

      <section class="acct-sec" id="sec-dl">
        <h2 class="acct-section" id="dl">Download AI Project Hub</h2>
        <div class="acct-dl" id="acct-dl">
          <div class="dl-buttons" id="dl-buttons">
            <a class="dl-btn" id="dl-win" href="#"><svg class="os" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 3h8.6v8.6H3zM12.4 3H21v8.6h-8.6zM3 12.4h8.6V21H3zM12.4 12.4H21V21h-8.6z"/></svg><span><small>Download for</small>Windows</span></a>
            <a class="dl-btn" id="dl-mac" href="#"><svg class="os" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.37 12.73c-.02-2.35 1.92-3.48 2-3.54-1.09-1.6-2.79-1.82-3.39-1.84-1.44-.15-2.82.85-3.55.85-.74 0-1.86-.83-3.06-.81-1.57.02-3.02.92-3.83 2.33-1.64 2.84-.42 7.04 1.17 9.35.78 1.13 1.7 2.39 2.91 2.35 1.17-.05 1.61-.75 3.02-.75 1.41 0 1.81.75 3.04.73 1.26-.02 2.05-1.15 2.82-2.28.89-1.3 1.25-2.57 1.27-2.63-.03-.01-2.43-.93-2.45-3.71zM14.07 5.83c.64-.78 1.08-1.86.96-2.94-.93.04-2.06.62-2.72 1.4-.6.69-1.12 1.79-.98 2.85 1.04.08 2.1-.53 2.74-1.31z"/></svg><span><small>Download for</small>Mac</span></a>
          </div>
          <p class="acct-sub dl-meta" id="dl-meta"></p>
          <div class="acct-note" id="dl-note"></div>
        </div>
      </section>

      <section class="acct-sec" id="sec-devices">
        <h2 class="acct-section">Devices</h2>
        <p class="acct-sub"><span id="acct-devices"></span>. Sign in to the app on a computer and it shows here. Remove one you no longer use to free its place.</p>
        <ul class="acct-pcs" id="acct-pcs"></ul>
        <div class="addon" id="acct-addon" style="display:none">
          <p class="addon-h"><b>Add-on: extra devices</b><span>${DEVICE_YEAR} a year each</span></p>
          {qty_box('acct-qty')}
          <p id="bm-extra-text" aria-live="polite"></p>
          <button type="button" class="btn btn-primary btn-small" id="bm-extra-apply" style="display:none"></button>
          <div id="bm-extra-alert" class="alert" role="status" aria-live="polite"></div>
          <small>Added part way through a year, you pay only for the months left, and they renew with Pro. Taken off, they work until your renewal, with no refund.</small>
        </div>
      </section>

      <section class="acct-sec" id="sec-security">
        <h2 class="acct-section">Sign-in and security</h2>
        <div class="acct-row"><div><span class="lbl">Signs in with</span><span class="val" id="acct-provider"></span></div></div>
        <div class="acct-row">
          <div><span class="lbl">Password</span><span class="val" id="pw-val"></span></div>
          <button type="button" class="btn btn-ghost btn-small" id="pw-edit">Change</button>
        </div>
        <form class="acct-form" id="pw-form" hidden novalidate>
          <div class="field"><label for="pw-new">New password <span class="hint">(min. 8 characters)</span></label>
            <div class="pw-field"><input id="pw-new" type="password" autocomplete="new-password" minlength="8" required /><button type="button" class="pw-toggle" aria-label="Show password"></button></div></div>
          <div class="field"><label for="pw-again">Type it again</label><input id="pw-again" type="password" autocomplete="new-password" minlength="8" required /></div>
          <div class="form-actions"><button type="submit" class="btn btn-primary btn-small">Save password</button><button type="button" class="btn btn-ghost btn-small" data-cancel>Cancel</button></div>
        </form>
        <div class="acct-row">
          <div><span class="lbl">Signed in</span><span class="val">On this browser</span><small class="hint">Sign out everywhere also signs out every other browser where you used this account on the website.</small></div>
          <div class="row-btns"><button type="button" class="btn btn-ghost btn-small" id="bm-signout">Sign out</button><button type="button" class="btn btn-ghost btn-small" id="bm-signout-all">Sign out everywhere</button></div>
        </div>
      </section>

      <section class="acct-sec" id="sec-email">
        <h2 class="acct-section">Emails</h2>
        <label class="agree"><input type="checkbox" id="pf-news" /><span>Send me AI Project Hub news and product updates. <small class="hint" id="pf-news-state"></small></span></label>
        <p class="fine">We always send emails about your account, like sign-in links, receipts, and security notices.</p>
      </section>

      <section class="acct-sec danger" id="sec-delete">
        <h2 class="acct-section">Delete your account</h2>
        <p class="fine">We delete your account and everything we keep about you within 30 days. Your projects, threads, and bots stay on your computers. If you have Pro, cancel it in Manage billing first so you aren't charged again.</p>
        <a class="btn btn-ghost btn-small" id="pf-delete" href="mailto:privacy@vcinnovationsgroup.com?subject=Delete%20my%20AI%20Project%20Hub%20account">Ask us to delete my account</a>
        <div class="del-confirm" id="pf-del-box" hidden><p class="fine">We will email you to confirm, then delete it within 30 days. Anything you want us to know? <small class="hint">(optional)</small></p><textarea id="pf-del-note" rows="2" maxlength="2000"></textarea><div class="row-btns"><button type="button" class="btn btn-small btn-danger" id="pf-del-send">Send the request</button><button type="button" class="btn btn-ghost btn-small" id="pf-del-cancel">Keep my account</button></div></div>
        <div id="pf-del-alert" class="alert" role="status" aria-live="polite"></div>
      </section>
    </div>
  </div>
  </main>
''', robots='noindex, follow')
# ---------- Features and the guides (_guides.py) ----------
from _guides import GUIDES, UPDATED as G_UPDATED, UPDATED_ISO as G_ISO
GBY = {g['path']: g for g in GUIDES}


def gfill(t):
    return t.replace('${PRO_SALE}', f'${PRO_SALE}').replace('${PRO_YEAR}', f'${PRO_YEAR}')


def gcard(path):
    g = GBY[path]
    return f'<a class="g-card" href="{path}"><b>{g["h1"]}</b><span>{gfill(g["desc"])}</span><em>Read the guide &rarr;</em></a>'


for g in GUIDES:
    CRUMBS[g['path']] = [('Guides', '/guides/'), (g['h1'], g['path'])] if g.get('section') else [(g['nav'], g['path'])]
    desc = gfill(g['desc'])
    if g.get('index'):
        article = '<div class="g-cards">' + ''.join(gcard(x['path']) for x in GUIDES if x.get('section')) + '</div>'
        ld = [{'@type': 'CollectionPage', '@id': SITE + g['path'] + '#list', 'name': g['h1'], 'url': SITE + g['path'],
               'hasPart': [{'@type': 'TechArticle', 'name': x['h1'], 'url': SITE + x['path']} for x in GUIDES if x.get('section')]}]
        hero = page_hero(g['kicker'], g['h1'], gfill(g['answer']))
    else:
        related = ''.join(gcard(r) for r in g['related'])
        rel = '<h2 class="g-rel-h">Related guides</h2><div class="g-cards">' + related + '</div>' if related else ''
        article = f'''<div class="prose guide">
        <p class="meta">Updated {G_UPDATED} &middot; By the AI Project Hub team at VC Innovations Group, LLC</p>
        <p class="answer">{gfill(g["answer"])}</p>
{gfill(g["body"])}
        <div class="g-cta"><div><b>Try AI Project Hub free</b><span>Windows or Mac. No card needed. Pro is ${PRO_SALE} your first year, with a {REFUND_DAYS}-day money-back guarantee.</span></div><a class="btn btn-blue" href="/account/signup/" data-dl><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" width="18" height="18" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg><span data-dl-label>Download free</span></a><a class="g-link" href="/pricing/">See pricing</a></div>
      </div>
      {rel}'''
        ld = [{'@type': 'TechArticle', '@id': SITE + g['path'] + '#article', 'headline': g['h1'], 'description': desc, 'url': SITE + g['path'],
               'datePublished': G_ISO, 'dateModified': G_ISO, 'inLanguage': 'en-US', 'image': SOCIAL,
               'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'}, 'about': {'@id': SITE + '/#app'},
               'mainEntityOfPage': {'@id': SITE + g['path'] + '#page'}}]
        hero = page_hero(g['kicker'], g['h1'])
    page(g['path'].strip('/') + '/index.html', g['title'], desc, hero + f'''
<section class="legal">
  <div class="wrap">
      {article}
  </div>
</section>
''', 'features' if g['path'] == '/features/' else 'guides', ld=ld, lastmod=G_ISO)


# ---------- pricing matrix for Chris (internal: not linked, not indexed) ----------
page('PricingMatrixForChris/index.html', 'AI Project Hub pricing matrix (draft)', 'Internal draft: AI Project Hub plans and prices next to similar tools.',
     io.open(os.path.join(D, '_pricing-matrix.html'), encoding='utf-8').read(), robots='noindex, nofollow', legacy=True)
# ---------- /admin/: website analytics for the admins in the server's admins table (not linked, not indexed) ----------
os.makedirs(os.path.join(D, 'admin'), exist_ok=True)
io.open(os.path.join(D, 'admin', 'index.html'), 'w', encoding='utf-8', newline='\n').write(
    io.open(os.path.join(D, '_admin.html'), encoding='utf-8').read().replace('{{BUILD}}', BUILD))
# ---------- /account/enterprise/: a company's people, roles, and groups, for accounts with a seat (not indexed) ----------
os.makedirs(os.path.join(D, 'account', 'enterprise'), exist_ok=True)
io.open(os.path.join(D, 'account', 'enterprise', 'index.html'), 'w', encoding='utf-8', newline='\n').write(
    io.open(os.path.join(D, '_enterprise.html'), encoding='utf-8').read().replace('{{BUILD}}', BUILD))
# ---------- for search engines and AI assistants: sitemap.xml, robots.txt, llms.txt, llms-full.txt (_seo.py) ----------
import _seo
_seo.write(D, SITE, PUBLIC, GUIDES, gfill, FAQ, dict(PRO_SALE=PRO_SALE, PRO_YEAR=PRO_YEAR, SALE_ENDS=SALE_ENDS, REFUND_DAYS=REFUND_DAYS, DEVICE_YEAR=DEVICE_YEAR, EMAIL=EMAIL))
print('built')
