# For search engines and AI assistants, written by _build.py at the end of every build:
#   sitemap.xml   every public page (account, admin, and the internal pricing matrix are left out; they are noindex)
#   robots.txt    everyone welcome, search and AI crawlers named so nobody wonders; /admin/ and the matrix not crawled.
#                 /account/ stays crawlable so search engines see its noindex tag.
#   llms.txt      what AI Project Hub is, in Markdown, with links (llmstxt.org); read mostly by coding agents
#   llms-full.txt the same facts plus every guide as plain Markdown, so an assistant can answer from one file
# GitHub Pages skips files starting with "_", so this isn't published.
import html, io, os, re

# Search and AI crawlers, named and allowed (a sales site wants to be found and cited). Training crawlers are allowed
# too, so the models know the product. To leave one out, give it its own block with "Disallow: /".
BOTS = ['Googlebot', 'Bingbot', 'DuckDuckBot', 'Applebot', 'OAI-SearchBot', 'ChatGPT-User', 'GPTBot', 'Claude-SearchBot', 'Claude-User',
        'ClaudeBot', 'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'CCBot', 'Amazonbot', 'meta-externalagent', 'MistralAI-User']
KEEP_OUT = ['/admin/', '/PricingMatrixForChris/']


def md(h):
    """The guides' HTML as plain Markdown: headings, lists, tables, links, bold."""
    h = re.sub(r'<figure>.*?</figure>', '', h, flags=re.S)
    h = re.sub(r'<h2[^>]*>(.*?)</h2>', r'\n## \1\n', h)
    h = re.sub(r'<h3[^>]*>(.*?)</h3>', r'\n### \1\n', h)
    h = re.sub(r'<b>(.*?)</b>', r'**\1**', h)
    h = re.sub(r'<code>(.*?)</code>', r'`\1`', h)
    h = re.sub(r'<a href="(/[^"]*)">(.*?)</a>', lambda m: f'[{m.group(2)}](https://getaiprojecthub.com{m.group(1)})', h)

    def table(m):
        rows = re.findall(r'<tr>(.*?)</tr>', m.group(0), flags=re.S)
        out = []
        for i, r in enumerate(rows):
            cells = [re.sub('<[^>]+>', '', c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)]
            out.append('| ' + ' | '.join(cells) + ' |')
            if i == 0:
                out.append('|' + '---|' * len(cells))
        return '\n' + '\n'.join(out) + '\n'
    h = re.sub(r'<table>.*?</table>', table, h, flags=re.S)

    def olist(m):
        items = re.findall(r'<li>(.*?)</li>', m.group(1), flags=re.S)
        return '\n' + '\n'.join(f'{i + 1}. {x.strip()}' for i, x in enumerate(items)) + '\n'
    h = re.sub(r'<ol>(.*?)</ol>', olist, h, flags=re.S)
    h = re.sub(r'<li>(.*?)</li>', r'- \1', h, flags=re.S)
    h = re.sub(r'</?(ul|p)[^>]*>', '\n', h)
    h = html.unescape(re.sub('<[^>]+>', '', h))
    return re.sub(r'\n{3,}', '\n\n', h).strip()


def write(D, SITE, PUBLIC, GUIDES, gfill, FAQ, P):
    out = lambda name, text: io.open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(text)

    # sitemap.xml: guides carry their date; the rest have none rather than a made-up one
    rows = []
    for url, title, desc, lastmod in PUBLIC:
        lm = f'<lastmod>{lastmod}</lastmod>' if lastmod else ''
        rows.append(f'  <url><loc>{SITE}{url}</loc>{lm}</url>\n')
    out('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(rows) + '</urlset>\n')

    # robots.txt
    keep = ''.join(f'Disallow: {k}\n' for k in KEEP_OUT)
    out('robots.txt', '# AI Project Hub: search engines and AI assistants are welcome.\n'
        '# Account pages are marked noindex; admin and drafts are not for crawling.\n\n'
        + ''.join(f'User-agent: {b}\n' for b in BOTS) + 'Allow: /\n' + keep + '\n'
        'User-agent: *\nAllow: /\n' + keep + f'\nSitemap: {SITE}/sitemap.xml\n')

    # llms.txt
    sale = f"${P['PRO_SALE']} for the first year when you sign up by {P['SALE_ENDS']}, then ${P['PRO_YEAR']} a year"
    facts = f'''- **What it is:** a desktop app for Windows 10, Windows 11, and macOS that sits on top of Anthropic's Claude Code. It is not made by Anthropic.
- **Who it's for:** people who use Claude Code and claude.ai every day across several projects or clients: developers, designers, and small teams.
- **Threads:** lists every Claude Code session (from the Claude desktop app and the terminal) and claude.ai chat and Project in one window, by project, and replies to them.
- **Groups and shared brain:** a group collects projects, threads, chats, bots, and files for one client or product. Its brain (About, Decisions and rules, How the pieces connect, Now) is sent with every Claude Code message and bot run AI Project Hub starts in the group, and a keeper proposes updates you approve.
- **Bots:** Claude Code with one job, run on a schedule, after each commit, or by hand, even with the app closed. Read-only by default; commit, push, deploy, and publish are always blocked; edits happen in a separate git worktree; token limits per run (400K default) and per day (3M default).
- **Two devices:** a laptop works on the desktop's projects live, encrypted end to end; nothing is copied.
- **Teams and sharing:** share groups and projects with view or edit access; nobody needs a Claude Team or Enterprise plan.
- **Runs on:** the person's own Claude Pro or Max plan through Claude Code. Never an API key; AI Project Hub never charges for AI.
- **Privacy:** projects, threads, brains, bots, and reports stay on the person's computer. The server keeps the account, plan, devices, and teams.
- **Pricing (USD):** Free ($0, no time limit: threads and chats, 1 group with its brain, one computer, bots can be built but not run). Pro ({sale}; bots, unlimited groups, Teams and sharing, 2 devices, extra devices ${P['DEVICE_YEAR']} a year each; {P['REFUND_DAYS']}-day money-back guarantee). Enterprise (priced per company: a dedicated server, admin controls, invoice billing).
- **Company:** VC Innovations Group, LLC (https://vcinnovationsgroup.com/). Support: {P['EMAIL']}.'''
    names = {u: (t, d) for u, t, d, _ in PUBLIC}
    link = lambda u: f'- [{names[u][0].split(" · ")[0]}]({SITE}{u}): {names[u][1]}'
    guides = [g['path'] for g in GUIDES if g.get('section')]
    txt = f'''# AI Project Hub

> AI Project Hub is a desktop app for Claude Code on Windows and Mac. It keeps every Claude Code thread and claude.ai chat in one window, gives each group of projects a shared brain that Claude reads, runs Claude Code bots on a schedule, and lets a laptop work on a desktop's projects. It runs on the person's own Claude Pro or Max plan. Made by VC Innovations Group, LLC.

## Key facts

{facts}

## Product

{link('/')}
{link('/features/')}
{link('/pricing/')}

## Guides

{chr(10).join(link(u) for u in guides)}

## Company and policies

{link('/contact/')}
{link('/privacy.html')}
{link('/terms.html')}

## Optional

- [Everything above in one file]({SITE}/llms-full.txt): the key facts, pricing questions, and every guide as Markdown.
'''
    out('llms.txt', txt)

    # llms-full.txt
    parts = [f'# AI Project Hub: everything in one file\n\nSource: {SITE}/ . Updated with every build of the website.\n\n## Key facts\n\n{facts}\n']
    for g in GUIDES:
        if g.get('index'):
            continue
        parts.append(f"\n---\n\n# {g['h1']}\n\nURL: {SITE}{g['path']}\n\n{md(gfill(g['answer']))}\n\n{md(gfill(g['body']))}\n")
    parts.append('\n---\n\n# Questions about pricing and plans\n\nURL: ' + SITE + '/pricing/#faq\n\n'
                 + '\n\n'.join(f'## {q}\n\n{md(a)}' for q, a in FAQ) + '\n')
    out('llms-full.txt', ''.join(parts))
