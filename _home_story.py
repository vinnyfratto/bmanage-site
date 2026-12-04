# The home page's hero story and problems box (Dec 3, from the reviewed mockup _Mockups/hero-a/, not in git).
# _build.py puts these into _home.html's {{STORY_*}} and {{PROBLEMS}} places.
#   Hero: the problem and the answer on the left; on the right a story per problem, in three parts: a thread where
#   Claude reads the group's brain, the brain with two sources flowing in, then Claude's answer. ?p=<id> opens on one.
#   Problems box: the problems on the left, the chosen one on the right with Without it / With AI Project Hub. #<id> opens on one.
# Group and project names are made-up examples. Each problem's id is the ad link, so don't rename one.
import html, re

e = html.escape


def ico(d, w=13):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{w}" height="{w}" aria-hidden="true">{d}</svg>'


DL = ico('<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>', 18)
I = {
    'group': ico('<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>'),
    'brain': ico('<circle cx="12" cy="12" r="9"/><path d="M12 3v18M8 8c1.5 1 1.5 3 0 4s-1.5 3 0 4M16 8c-1.5 1-1.5 3 0 4s1.5 3 0 4"/>'),
    'project': ico('<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'),
    'thread': ico('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9l3 3-3 3M12 15h5"/>'),
    'chat': ico('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>'),
    'bot': ico('<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01"/>'),
    'doc': ico('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>'),
    'link': ico('<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>', 12),
    'device': ico('<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>'),
    'clock': ico('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', 12),
}
KIND = {'project': 'Project', 'thread': 'Thread', 'chat': 'claude.ai chat', 'bot': 'Bot', 'doc': 'File', 'usage': 'Claude usage', 'device': 'Device'}

# Groups and their colors (a group's own color, as in the app). The names are made-up examples.
HARBOR = dict(name='Harbor Coffee', color='#b45309', sub='2 projects · 1 chat')
LEDGER = dict(name='Ledger', color='#0f766e', sub='1 project · 3 threads')
NORTHWIND = dict(name='Northwind Clinic', color='#15803d', sub='1 project · 214 threads')
TRAILHEAD = dict(name='Trailhead', color='#1d4ed8', sub='1 project · 2 chats')

# Each problem: the words people use, the answer, the pain as it happens (grey), and the group's flow chart.
# Pain pieces: ('you'|'cl'|'sys'|'err'|'term'|'note', text).
# Kids: (kind, title, sub, flag, reply) with flag '' | 'hl' (the one that uses the brain) | 'src' (where it came from) | 'bad'.
P = [
    dict(id='forgets', tab='Claude forgets', g=HARBOR,
         problem='I explain my project to Claude every single morning.',
         solution='Every new thread starts already knowing the project and what you decided.',
         detail='Each group (a client, a product) has a brain: what it is, what you decided, and what is going on now. AI Project Hub adds it to every Claude Code thread and bot run in the group, and keeps it current from your threads, chats, commits, and bot reports.',
         pain_h='Claude Code · harbor-store · Monday',
         pain=[('you', 'Pick up the checkout work from Friday.'),
               ('cl', 'Happy to help. What is this project, which checkout do you mean, and what did you decide last time?'),
               ('note', 'Third time this week.')],
         brain=[('About', 'Online store and ordering app', ''),
                ('Decided', 'Checkout ships before the spring menu (Nov 20)', 'new'),
                ('Now', 'Payment step, then the loyalty form', '')],
         shared='Shared with 2 projects, 41 threads', updated='Updated today',
         kids=[('project', 'harbor-store', '18 threads · 2 bots', '', ''),
               ('chat', 'Spring menu plan', 'claude.ai · Nov 20', 'src', ''),
               ('thread', 'New thread', 'harbor-store · just now', 'hl', 'Payment step next: checkout ships before the spring menu.')]),
    dict(id='compaction', tab='Compaction loses decisions', g=LEDGER,
         problem='After compaction, Claude suggested the fix we already threw out.',
         solution='Decisions live in the brain, outside the thread, so condensing never loses them.',
         detail='When a thread gets long, AI Project Hub suggests condensing it before Claude Code does it on its own, and shows how much each message saves. What you decided stays in the group\'s brain, so it is still there afterward.',
         pain_h='Claude Code · payouts-api',
         pain=[('sys', 'Context compacted'),
               ('cl', 'To stop double payouts, let\'s add a Redis lock around the transfer.'),
               ('you', 'We tried that Tuesday. It deadlocked under load.')],
         brain=[('About', 'Payouts service for the Ledger app', ''),
                ('Decided', 'No Redis lock on payouts: it deadlocked under load (Nov 18). Use a row lock.', 'new'),
                ('Now', 'Double-payout fix', '')],
         shared='Shared with 1 project, 3 threads', updated='Updated Nov 18',
         kids=[('project', 'payouts-api', '3 threads · 1 bot', '', ''),
               ('thread', 'Load test results', 'payouts-api · Nov 18', 'src', ''),
               ('thread', 'Fix double payouts', 'Condensed: 180K to 6K tokens', 'hl', 'Using a row lock, not Redis: it deadlocked on Nov 18.')]),
    dict(id='sessions', tab='Lost sessions', g=NORTHWIND,
         problem='I have 400 sessions and can\'t find the one from Tuesday.',
         solution='Every session from the Claude app and the terminal, by project, named and searchable.',
         detail='Threads from the Claude app and from the terminal are listed by project, newest first, with search. Rename, star, and archive them, put them in groups, and reply to any of them right there.',
         pain_h='Terminal · claude --resume',
         pain=[('term', '> (no title) · 2 days ago'), ('term', '  (no title) · 3 days ago'),
               ('term', '  fix the thing · 4 days ago'), ('term', '  (no title) · 5 days ago'),
               ('note', 'Which one was the invoice fix?')],
         brain=[('About', 'Patient portal for Northwind Clinic', ''),
                ('Now', 'Invoice PDF export, in the thread "Invoice PDF fix" (Tue)', 'new')],
         shared='Shared with 1 project, 214 threads', updated='Updated Tue',
         kids=[('project', 'patient-portal', '214 threads · 1 bot', '', ''),
               ('thread', 'Invoice PDF fix', 'Starred · Tue', 'hl', 'Found by searching "invoice".'),
               ('chat', 'Invoice email wording', 'claude.ai · Mon', '', '')]),
    dict(id='chats', tab='Chat and Code don\'t talk', g=TRAILHEAD,
         problem='My claude.ai chat and my Claude Code session have no idea about each other.',
         solution='Your claude.ai chats and Code threads share one brain for the project.',
         detail='Sign in to claude.ai once and your chats and Projects appear beside your code threads. Put them in a group, and what you settle in a chat reaches the brain your Claude Code threads use.',
         pain_h='Claude Code · trailhead-app',
         pain=[('you', 'Build the paywall screen.'),
               ('cl', 'What price should it show? I don\'t see pricing anywhere in the repo.'),
               ('note', 'You settled it yesterday, in a claude.ai chat.')],
         brain=[('About', 'Trail map app for iPhone and Android', ''),
                ('Decided', '$4.99 a month or $39 a year, from the claude.ai chat "Pricing" (Dec 1)', 'new'),
                ('Now', 'Paywall screen', '')],
         shared='Shared with 1 project, 2 chats, 26 threads', updated='Updated Dec 1',
         kids=[('chat', 'Pricing', 'claude.ai · Dec 1', 'src', ''),
               ('project', 'trailhead-app', '26 threads', '', ''),
               ('thread', 'Paywall screen', 'trailhead-app · new', 'hl', 'Building it at $4.99 a month or $39 a year.')]),
    dict(id='devices', tab='Stuck on one computer', g=HARBOR,
         problem='My Claude sessions are on my desktop. On my laptop, I start from zero.',
         solution='Link your laptop to your desktop and keep working in the same threads from anywhere.',
         detail='Sign in on your laptop and link it to your desktop with a six-digit number. Your projects, threads, groups, and bots are all there, and replies run on your desktop, so nothing is copied and nothing gets out of sync. What passes between them is encrypted end to end.',
         pain_h='Claude Code · laptop · coffee shop',
         pain=[('term', '> claude --resume'),
               ('term', '  No conversations found.'),
               ('note', 'The checkout thread is on your desktop at home.')],
         brain=[('About', 'Online store and ordering app', ''),
                ('Now', 'Payment step: cards done, receipt email next', 'new')],
         shared='Shared with 2 projects, 41 threads', updated='Updated 6:40 PM',
         kids=[('device', 'Office desktop', 'Primary device · online', 'src', ''),
               ('device', 'Laptop', 'Linked · just now', 'hl', 'Same thread, same brain, from the coffee shop.'),
               ('project', 'harbor-store', '18 threads · 2 bots', '', '')]),
    dict(id='bots', tab='Silent overnight runs', g=HARBOR,
         problem='My scheduled run failed overnight and nothing told me.',
         solution='Bots run on a schedule, even with the app closed, and every result lands in your Inbox.',
         detail='Describe a job in a sentence: a code review, a secrets check, a weekly summary. Bots run on a schedule even with the app closed, only read unless you allow more, and stop at a token limit. Failures land in the Inbox too, and what they find reaches the brain.',
         pain_h='Terminal · crontab -l',
         pain=[('term', '0 2 * * * claude -p "review today\'s commits"'),
               ('note', 'No output. No email. No idea.')],
         brain=[('About', 'Online store and ordering app', ''),
                ('Now', 'Nightly review flagged 2 issues in checkout (Dec 2)', 'new')],
         shared='Shared with 2 projects, 2 bots, 41 threads', updated='Updated 2:05 AM',
         kids=[('bot', 'Nightly code review', '2:04 AM · 2 findings', 'hl', 'Report in your Inbox.'),
               ('bot', 'Secrets watch', '3:00 AM · stopped at its token limit', 'bad', ''),
               ('project', 'harbor-store', '18 threads · 2 bots', '', '')]),
]


def piece(p, i):
    k, t = p
    cls = {'you': 'b you', 'cl': 'b cl', 'sys': 'sysl', 'err': 'errl', 'term': 'term', 'note': 'note'}[k]
    return f'<div class="{cls} a{i}">{e(t)}</div>'


def flow(x, n):
    """The group's chart. n = the step after the pain, for the hero's animation (no effect when static)."""
    g = x['g']
    rows = ''.join(f'<div class="br-row{" new a" + str(n + 2) if c == "new" else ""}"><b>{e(t)}</b> {e(v)}</div>' for t, v, c in x['brain'])
    kids = ''
    for kind, title, sub, flag, reply in x['kids']:
        step = n + 4 if flag == 'hl' else n + 3
        tag = {'hl': '<em>Uses the brain</em>', 'src': '<em class="src">Fed the brain</em>', 'bad': '<em class="bad">Failed</em>'}.get(flag, '')
        rep = f'<div class="k-reply a{n + 5}">{e(reply)}</div>' if reply else ''
        kids += f'''<div class="f-kid {flag} a{step}"><div class="k-lab">{I[kind]}{KIND[kind]}</div><b>{e(title)}</b><small>{e(sub)}</small>{tag}{rep}</div>'''
    meters = ''
    if x.get('meters'):
        meters = '<div class="f-usage a' + str(n + 5) + '"><div class="k-lab">' + I['clock'] + 'Today · Claude usage</div>' + ''.join(
            f'<div class="meter{" warn" if p >= 80 else ""}"><span>{e(l)}</span><i><u style="width:{p}%"></u></i><b>{p}%</b><small>{e(r)}</small></div>'
            for l, p, r in x['meters']) + '</div>'
    return f'''<div class="flow" style="--g:{g["color"]}">
        <div class="f-group a{n + 1}"><div class="f-lab">{I["group"]}Group</div><b>{e(g["name"])}</b><small>{e(g["sub"])}</small></div>
        <div class="f-stem a{n + 1}"></div>
        <div class="f-brain a{n + 1}"><div class="f-lab">{I["brain"]}Brain</div>{rows}
          <div class="br-foot"><span>{I["link"]}{e(x["shared"])}</span><span>{I["clock"]}{e(x["updated"])}</span></div></div>
        <svg class="f-bus a{n + 3}" viewBox="0 0 300 30" preserveAspectRatio="none" aria-hidden="true">
          <path d="M150 0 C150 18 50 12 50 30 M150 0 V30 M150 0 C150 18 250 12 250 30" vector-effect="non-scaling-stroke"/></svg>
        <div class="f-kids">{kids}</div>{meters}
      </div>'''



# Per problem: the thread, the prompt, the brain (rows; True = fed by the sources and lit), the two sources, Claude's answer.
# An answer is a list of paragraphs; `code` becomes code.
H = {
    'forgets': dict(project='harbor-store', thread='New thread', prompt='Pick up the checkout work from Friday.',
        rows=[('About', 'Online store and ordering app', False), ('Decided', 'Checkout ships before the spring menu (Nov 20)', True),
              ('Now', 'Payment step next, then the loyalty form', True)],
        src=[('chat', 'Spring menu plan', 'claude.ai · Nov 20'), ('thread', 'Checkout, part 1', 'harbor-store · Fri')],
        answer=['Picking up from Friday. Cart and address are done, so next is the payment step in `checkout/payment.ts`.',
                'Checkout has to ship before the spring menu, so I\'ll wire up cards first and leave Apple Pay for later. Then the loyalty form.']),
    'compaction': dict(project='payouts-api', thread='Fix double payouts', prompt='Still seeing double payouts. What\'s the fix?', sys='Thread condensed: 180K to 6K tokens',
        rows=[('About', 'Payouts service for the Ledger app', False), ('Decided', 'No Redis lock on payouts: it deadlocked under load (Nov 18)', True),
              ('Now', 'Double payouts traced to retries in transfer() (Dec 2)', True)],
        src=[('thread', 'Load test results', 'payouts-api · Nov 18'), ('bot', 'Nightly code review', 'Dec 2 · 1 finding')],
        answer=['The nightly review traced it to retries in `transfer()`.',
                'Not a Redis lock: that deadlocked under load on Nov 18. Instead, a row lock on the payout (`SELECT ... FOR UPDATE`) plus an idempotency key on each retry. Want me to write it?']),
    'sessions': dict(project='patient-portal', thread='New thread', prompt='Where did we land on the invoice PDF fix?',
        rows=[('About', 'Patient portal for Northwind Clinic', False), ('Decided', 'Invoices render on the server, not in the browser (Tue)', True),
              ('Now', 'Invoice PDF: page breaks fixed, fonts left', True)],
        src=[('thread', 'Invoice PDF fix', 'Starred · Tue'), ('chat', 'Invoice email wording', 'claude.ai · Mon')],
        answer=['From Tuesday\'s thread "Invoice PDF fix": invoices now render on the server, and the page breaks are fixed.',
                'What\'s left is the fonts. The clinic\'s logo font isn\'t embedded in `invoice-pdf.ts`. Want me to embed it now?']),
    'chats': dict(project='trailhead-app', thread='Paywall screen', prompt='Build the paywall screen.',
        rows=[('About', 'Trail map app for iPhone and Android', False), ('Decided', '$4.99 a month or $39 a year (Dec 1)', True),
              ('Decided', 'Show the yearly plan first, with "Save 35%"', True)],
        src=[('chat', 'Pricing', 'claude.ai · Dec 1'), ('doc', 'brand-guide.md', 'trailhead-app')],
        answer=['Building it with the pricing you settled in the claude.ai chat "Pricing": $4.99 a month or $39 a year.',
                'Yearly goes first with "Save 35%", per the brand guide. Starting with `PaywallScreen.tsx`.']),
    'devices': dict(project='harbor-store', thread='Checkout, part 2', prompt='On my laptop now. Where were we?', sys='Laptop, linked to Office desktop',
        rows=[('About', 'Online store and ordering app', False), ('Now', 'Payment step: cards done, receipt email next', True),
              ('Decided', 'Apple Pay waits until after the spring menu', True)],
        src=[('device', 'Office desktop', 'Primary device · online'), ('thread', 'Checkout, part 1', 'harbor-store · Fri')],
        answer=['Same thread you had open on your desktop. Cards work, and the last test passed at 6:40 PM.',
                'Next is the receipt email in `checkout/receipt.ts`. Apple Pay waits until after the spring menu. Want me to start it?']),
    'bots': dict(project='harbor-store', thread='New thread', prompt='Anything break overnight?',
        rows=[('About', 'Online store and ordering app', False), ('Now', 'Nightly review: 2 issues in checkout (Dec 3)', True),
              ('Now', 'Secrets watch stopped at its token limit (Dec 3)', True)],
        src=[('bot', 'Nightly code review', '2:04 AM · 2 findings'), ('bot', 'Secrets watch', '3:00 AM · stopped early')],
        answer=['Two things, both in your Inbox. The nightly review flagged a missing null check in `cart.ts` and an unhandled payment timeout.',
                'Secrets watch stopped at its token limit at 3:00 AM, so it didn\'t finish. Want me to fix the two findings first?']),
}


def md(t):
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', e(t))


def kid(kind, title, sub, cls):
    return f'<div class="f-kid {cls}"><div class="k-lab">{I[kind]}{KIND[kind]}</div><b>{e(title)}</b><small>{e(sub)}</small></div>'


def story(x):
    h, gr = H[x['id']], x['g']
    brain = gr['name']
    sysl = f'<div class="c-sys">{e(h["sys"])}</div>' if h.get('sys') else ''
    answer = ''.join(f'<p class="ap{i + 1}">{md(t)}</p>' for i, t in enumerate(h['answer']))
    rows = ''.join(f'<div class="br-row{" lit" if lit else ""}"><b>{e(t)}</b> {e(v)}</div>' for t, v, lit in h['rows'])
    (k1, t1, s1), (k2, t2, s2) = h['src']
    return f'''<div class="story" data-p="{x["id"]}" style="--g:{gr["color"]}">
      <div class="cap" aria-hidden="true"><p class="c1">{I["thread"]}<span><em>In your thread</em> You ask Claude a question</span></p><p class="c2">{I["brain"]}<span><em>Behind the scenes</em> Claude gets the {e(brain)} brain</span></p><p class="c3">{I["thread"]}<span><em>Back in your thread</em> Claude answers with it</span></p></div>
      <div class="v v-chat">
        <div class="th-h"><b>{e(h["thread"])}</b><span>{I["project"]}{e(h["project"])} · {e(brain)} group</span></div>
        <div class="th-body">{sysl}
          <div class="m you">{e(h["prompt"])}</div>
          <div class="m-status">{I["brain"]}Reading the {e(brain)} brain<i>.</i><i>.</i><i>.</i></div>
          <div class="m cl"><div class="m-lab">{I["brain"]}Used the {e(brain)} brain</div>{answer}</div>
        </div>
        <div class="th-reply"><span>Reply to Claude...</span><em>Send</em></div>
      </div>
      <div class="v v-brain flow">
        <div class="f-group"><div class="f-lab">{I["group"]}Group</div><b>{e(brain)}</b><small>{e(gr["sub"])}</small></div>
        <div class="f-stem"></div>
        <div class="f-brain"><div class="f-lab">{I["brain"]}Brain</div>{rows}
          <div class="br-foot"><span>{I["link"]}{e(x["shared"])}</span><span>{I["clock"]}Updated just now</span></div></div>
        <svg class="bus" viewBox="0 0 300 40" preserveAspectRatio="none" aria-hidden="true">
          <path class="ln in" d="M50 40 C50 18 150 22 150 0" vector-effect="non-scaling-stroke"/>
          <path class="ln in" d="M250 40 C250 18 150 22 150 0" vector-effect="non-scaling-stroke"/>
          <path class="ln out" d="M150 0 V40" vector-effect="non-scaling-stroke"/></svg>
        <div class="f-kids">{kid(k1, t1, s1, "src")}{kid("thread", h["thread"], h["project"] + " · now", "act")}{kid(k2, t2, s2, "src")}</div>
        <div class="legendline"><span class="li in"></span>Fed the brain<span class="li out"></span>Goes to your thread</div>
      </div>
    </div>'''



lines = ''.join(f'''<div data-p="{x["id"]}"><span class="lab">The problem</span><p class="hx-q">&ldquo;{e(x["problem"])}&rdquo;</p>
        <span class="lab sol">With AI Project Hub</span><p class="hx-a">{e(x["solution"])}</p></div>''' for x in P)
STORY_LINES = lines
STORY_STAGE = ''.join(story(x) for x in P) + '<span class="held" aria-hidden="true">Paused</span>'
STORY_NAV = ''.join(f'<button type="button" class="pick pn" data-p="{x["id"]}"><span>{i + 1:02d}</span><em>{e(x["tab"])}</em><i class="prog"></i></button>' for i, x in enumerate(P))

px_list = ''.join(f'''<button type="button" class="px-i" data-x="{x["id"]}" role="tab"><span class="px-n">{i + 1:02d}</span><span class="px-t"><em>{e(x["tab"])}</em>&ldquo;{e(x["problem"])}&rdquo;</span></button>''' for i, x in enumerate(P))
px_panels = ''.join(f'''<div class="px-p" data-x="{x["id"]}" id="{x["id"]}" role="tabpanel">
        <div class="px-copy"><p class="px-q">&ldquo;{e(x["problem"])}&rdquo;</p><span class="px-lab">With AI Project Hub</span><h3>{e(x["solution"])}</h3><p>{e(x["detail"])}</p></div>
        <div class="px-sw" role="group" aria-label="Before and after"><button type="button" class="px-b" data-v="pain">Without it</button><button type="button" class="px-b" data-v="fix">With AI Project Hub</button></div>
        <div class="px-v">
          <div class="px-pain"><div class="px-ph">{e(x["pain_h"])}</div>{"".join(piece(p, i + 1) for i, p in enumerate(x["pain"]))}</div>
          <div class="px-fix">{flow(x, 0)}</div>
        </div>
        <div class="px-foot"><a class="btn btn-blue" href="/account/signup/" data-dl>{DL}<span data-dl-label>Download free</span></a><button type="button" class="px-next">Next problem<span aria-hidden="true">&rarr;</span></button></div>
      </div>''' for x in P)
PROBLEMS = f'''<!-- Problems, one box: pick one on the left, see it on the right (ads land on #id) -->
<section class="ps-sec px-sec">
  <div class="wrap">
    <div class="sec-head"><span class="kicker">Sound familiar?</span><h2>What Claude Code users tell us, and what AI Project Hub does about it</h2></div>
    <div class="px" data-v="fix">
      <div class="px-l" role="tablist" aria-label="Problems">{px_list}</div>
      <div class="px-r">{px_panels}</div>
    </div>
  </div>
</section>'''

STORY_STYLE = '''<style>
/* the hero story and the problems box (_home_story.py) */
.px-pain .b { font-size:13.5px; line-height:1.45; padding:9px 12px; border-radius:10px; margin-bottom:9px; max-width:92%; }
.px-pain .b.you { background:#5b6475; color:#fff; margin-left:auto; border-bottom-right-radius:3px; }
.px-pain .b.cl { background:#fff; border:1px solid #e1e5ec; border-bottom-left-radius:3px; }
.px-pain .sysl { font-size:12px; color:#6b7689; text-align:center; border-top:1px dashed #c3cad6; padding-top:6px; margin:4px 0 10px; }
.px-pain .errl { font-size:13px; color:#9b2c1d; background:#fdecea; border-radius:6px; padding:8px 10px; margin-bottom:9px; }
.px-pain .term { font:12.5px/1.7 Consolas,'Cascadia Mono',monospace; color:#d7dde8; background:#0f1726; padding:0 12px; }
.px-pain .term.a1 { border-radius:6px 6px 0 0; padding-top:8px; }
.px-pain .note { font-size:13px; font-style:italic; color:#8a3b22; margin-top:12px; }
/* the group's flow chart, as the app draws it */
.flow { --g:#b45309; background-color:#e8ecf2; background-image:radial-gradient(#c4ccd8 1px, transparent 1.2px); background-size:14px 14px; border-radius:8px; padding:16px 14px; }
.f-lab { display:flex; align-items:center; justify-content:center; gap:6px; font-size:10.5px; font-weight:700; letter-spacing:1.2px; text-transform:uppercase; color:var(--g); margin-bottom:4px; }
.f-group { width:56%; margin:0 auto; background:#fff; border:2px solid var(--g); border-top-width:5px; border-radius:8px; text-align:center; padding:8px 10px 9px; box-shadow:0 0 0 4px color-mix(in srgb, var(--g) 14%, transparent), 0 4px 12px rgba(2,11,26,.08); }
.f-group b { display:block; font-size:15.5px; } .f-group small { font-size:11.5px; color:#6b7689; }
.f-stem { width:2px; height:18px; margin:0 auto; background:#a9b4c8; position:relative; }
.f-stem::before, .f-stem::after { content:""; position:absolute; left:-3px; width:8px; height:8px; border-radius:50%; background:#fff; border:2px solid #a9b4c8; box-sizing:border-box; }
.f-stem::before { top:-4px; } .f-stem::after { bottom:-4px; }
.f-brain { width:80%; margin:0 auto; background:#fff; border:1px solid #dde3ec; border-radius:8px; padding:9px 12px 8px; box-shadow:0 4px 12px rgba(2,11,26,.07); }
.f-brain .f-lab { justify-content:flex-start; margin-bottom:6px; }
.br-row { font-size:12.5px; line-height:1.4; padding:3px 6px; margin:0 -6px 2px; border-radius:4px; color:#26324a; }
.br-row b { font-weight:700; color:#0C1930; }
.br-row.new { background:#fff4d6; box-shadow:inset 3px 0 0 #f5b942; }
.br-foot { display:flex; justify-content:space-between; gap:8px; border-top:1px solid #e6ebf3; margin-top:7px; padding-top:6px; font-size:11px; color:#6b7689; }
.br-foot span { display:flex; align-items:center; gap:5px; }
.f-bus { display:block; width:100%; height:26px; overflow:visible; }
.f-bus path { fill:none; stroke:#a9b4c8; stroke-width:2; }
.f-kids { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; }
.f-kid { position:relative; background:#fff; border:1px solid #dde3ec; border-left:4px solid var(--g); border-radius:8px; padding:8px 10px 9px; font-size:12px; box-shadow:0 3px 10px rgba(2,11,26,.06); min-width:0; }
.f-kid::before { content:""; position:absolute; left:calc(50% - 4px); top:-5px; width:8px; height:8px; border-radius:50%; background:#fff; border:2px solid #a9b4c8; box-sizing:border-box; }
.k-lab { display:flex; align-items:center; gap:5px; font-size:10px; font-weight:700; letter-spacing:1px; text-transform:uppercase; color:var(--g); margin-bottom:3px; }
.f-kid em { display:block; margin-top:5px; font-style:normal; font-size:11px; font-weight:600; color:#1e3a8a; }
.f-kid em.src { color:#8a6d1f; } .f-kid em.bad { color:#b42318; }
.f-kid b { display:block; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.f-kid small { display:block; color:#6b7689; font-size:11px; }
.f-kid.hl { border-color:var(--g); box-shadow:0 0 0 2px var(--g), 0 6px 16px rgba(2,11,26,.12); }
.f-kid.bad { border-left-color:#b42318; }
.k-reply { margin-top:7px; font-size:12px; line-height:1.4; background:#f3f6fb; border-radius:6px; padding:6px 8px; color:#0C1930; }
.f-usage { margin-top:10px; background:#fff; border:1px solid #dde3ec; border-radius:8px; padding:8px 12px 4px; }
.f-usage .k-lab { color:#1e3a8a; }
.meter { display:grid; grid-template-columns:150px 1fr 36px; align-items:center; gap:10px; font-size:12px; margin:4px 0 8px; }
.meter i { height:6px; border-radius:3px; background:#e6ebf3; overflow:hidden; } .meter u { display:block; height:100%; background:#1e3a8a; }
.meter.warn u { background:#d98a1c; } .meter b { text-align:right; } .meter small { grid-column:1/-1; margin-top:-6px; color:#6b7689; font-size:11px; }
@keyframes pop { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }
@media (max-width: 900px) { .f-kids { grid-template-columns:1fr; } .f-bus, .f-kid::before { display:none; } .f-kid { margin-top:8px; } }
/* hero A with the chat */
.hx { padding:118px 0 120px; --dur:15s; }
.hx .wrap { position:relative; z-index:2; max-width:1280px; }
.hx .wave { height:110px; }
.hx .hero-pill { margin-bottom:18px; }
.hx-k { font-size:15px !important; font-weight:600 !important; letter-spacing:.4px; color:#9fc3ff; line-height:1.4 !important; margin:0 0 18px !important; max-width:none !important; }
.hx .lab { display:block; font-size:11.5px; font-weight:700; letter-spacing:1.6px; text-transform:uppercase; color:#B8C2D3; margin-bottom:8px; }
.hx .lab.sol { color:#7fb6ff; }
.hx-q { font-size:clamp(28px,3vw,40px); line-height:1.15; font-weight:600; color:#fff; margin:0 0 22px !important; max-width:none !important; }
.hx-a { font-size:19px !important; line-height:1.45 !important; color:#e6eeff !important; margin:0 !important; max-width:none !important; }
.hx .hero-ctas { margin-top:26px; }
.hx .btn { padding:14px 26px; font-size:15.5px; }
.hx-trust { color:#B8C2D3 !important; font-size:13.5px; margin:12px 0 0 !important; max-width:none !important; }
.a-grid { display:grid; grid-template-columns:1fr 1.1fr; gap:56px; align-items:center; }
.stack { display:grid; }
.stack > * { grid-area:1/1; align-self:center; opacity:0; visibility:hidden; transition:opacity .4s, visibility 0s .4s; }
.stack > .on { opacity:1; visibility:visible; transition:opacity .4s; }
/* the strip of problems */
.pnav { display:grid; grid-template-columns:repeat(6,1fr); margin-top:36px; }
.pick { font:inherit; cursor:pointer; background:none; border:0; color:inherit; text-align:left; position:relative; }
.pn { padding:12px 10px 10px; color:#9fb0cc; font-size:13.5px; line-height:1.3; border-top:1px solid rgba(255,255,255,.16); }
.pn span { display:block; font-size:11px; font-weight:700; color:#6f84a8; margin-bottom:2px; }
.pn em { font-style:normal; }
.pn:hover, .pn.on { color:#fff; } .pn.on span { color:#7fb6ff; } .pn.on em { font-weight:600; }
.prog { position:absolute; left:0; top:-1px; height:2px; width:0; background:#fff; }
.pn.on .prog { animation:fill var(--dur) linear forwards; }
.tick { position:absolute; width:1px; height:1px; opacity:0; }
.tick.run { animation:fill var(--dur) linear forwards; }
@keyframes fill { from { width:0; } to { width:100%; } }
.hx.hold .tick, .hx.hold .prog, .hx.hold .story.on, .hx.hold .story.on * { animation-play-state:paused !important; }
.held { position:absolute; right:0; top:14px; font-size:12px; font-weight:600; color:#B8C2D3; opacity:0; transition:opacity .2s; pointer-events:none; }
.hx.hold .held { opacity:1; }
/* the story: thread, brain, thread */
.stage { display:grid; position:relative; }
.story { grid-area:1/1; position:relative; height:530px; opacity:0; visibility:hidden; transition:opacity .4s, visibility 0s .4s; }
.story.on { opacity:1; visibility:visible; transition:opacity .4s; }
/* the caption: one line saying what the story shows right now */
.cap { position:absolute; left:0; right:0; top:0; height:50px; display:grid; }
.cap p { grid-area:1/1; align-self:center; display:flex; align-items:center; gap:9px; margin:0 !important; max-width:none !important; font-size:14.5px !important; line-height:1.3 !important; color:#fff !important; opacity:0; }
.cap svg { flex:none; width:18px; height:18px; color:#7fb6ff; }
.cap em { font-style:normal; font-weight:700; color:#7fb6ff; margin-right:4px; }
.story.on .c1 { animation:cap1 var(--dur) both; }
.story.on .c2 { animation:cap2 var(--dur) both; }
.story.on .c3 { animation:cap3 var(--dur) both; }
@keyframes cap1 { 0% { opacity:0; transform:translateY(4px); } 2%, 13% { opacity:1; transform:none; } 15%, 100% { opacity:0; transform:translateY(-4px); } }
@keyframes cap2 { 0%, 14% { opacity:0; transform:translateY(4px); } 16%, 52% { opacity:1; transform:none; } 54%, 100% { opacity:0; transform:translateY(-4px); } }
@keyframes cap3 { 0%, 53% { opacity:0; transform:translateY(4px); } 55%, 100% { opacity:1; transform:none; } }
.v { position:absolute; inset:50px 0 0 0; border-radius:10px; box-shadow:0 18px 50px rgba(0,0,0,.35); color:#0C1930; text-align:left; opacity:0; }
.story.on .v-chat { animation:chatview var(--dur) both; }
.story.on .v-brain { animation:brainview var(--dur) both; }
@keyframes chatview { 0%, 13% { opacity:1; transform:none; } 16%, 52% { opacity:0; transform:scale(.98); } 55%, 100% { opacity:1; transform:none; } }
@keyframes brainview { 0%, 13% { opacity:0; transform:scale(.98); } 16%, 52% { opacity:1; transform:none; } 55%, 100% { opacity:0; transform:scale(.98); } }
/* the thread, as the app draws it */
.v-chat { background:#fff; display:flex; flex-direction:column; overflow:hidden; }
.th-h { display:flex; align-items:baseline; justify-content:space-between; gap:12px; padding:14px 18px 11px; border-bottom:3px solid var(--g); }
.th-h b { font-size:16px; }
.th-h span { display:flex; align-items:center; gap:6px; font-size:12.5px; color:#6b7689; white-space:nowrap; }
.th-body { flex:1; padding:18px 18px 8px; background:#f6f8fb; overflow:hidden; }
.m { font-size:14.5px; line-height:1.55; border-radius:10px; margin-bottom:12px; }
.m.you { background:#1e3a8a; color:#fff; padding:10px 14px; max-width:78%; margin-left:auto; border-bottom-right-radius:3px; }
.m.cl { background:#fff; border:1px solid #e1e5ec; padding:12px 14px 4px; }
.m.cl p { margin:0 0 9px !important; color:#0C1930 !important; font-size:14.5px; max-width:none !important; }
.m code { font:12.5px Consolas,'Cascadia Mono',monospace; background:#eef2f8; border-radius:4px; padding:1px 5px; }
.m-lab, .m-status { display:flex; align-items:center; gap:6px; font-size:11.5px; font-weight:700; letter-spacing:.6px; text-transform:uppercase; color:var(--g); margin-bottom:8px; }
.m-status { padding:2px 4px; }
.m-status i { font-style:normal; animation:dot 1.2s infinite; } .m-status i:nth-child(3) { animation-delay:.2s; } .m-status i:nth-child(4) { animation-delay:.4s; }
@keyframes dot { 0%, 100% { opacity:.2; } 50% { opacity:1; } }
.c-sys { font-size:12px; color:#6b7689; text-align:center; border-top:1px dashed #c3cad6; padding-top:6px; margin:0 0 14px; }
.th-reply { display:flex; justify-content:space-between; align-items:center; margin:10px 14px 14px; border:1px solid #d5dbe5; border-radius:8px; padding:10px 12px; font-size:13.5px; color:#8a93a3; }
.th-reply em { font-style:normal; font-size:12.5px; font-weight:600; color:#fff; background:#1e3a8a; border-radius:5px; padding:4px 12px; }
/* thread timing: prompt, reading, (brain), answer */
.story.on .m.you { animation:pop .4s .3s both; }
.story.on .c-sys { animation:pop .4s .1s both; }
.story.on .m-status { animation:status var(--dur) both; }
@keyframes status { 0%, 6% { opacity:0; height:auto; } 8%, 52% { opacity:1; } 54%, 100% { opacity:0; height:0; margin:0; padding:0; overflow:hidden; } }
.story.on .m.cl { animation:pop .4s 8.4s both; }
.story.on .ap1 { animation:pop .5s 8.8s both; }
.story.on .ap2 { animation:pop .5s 10s both; }
/* the brain */
.v-brain { padding:16px 16px 12px; display:flex; flex-direction:column; justify-content:center; }
.v-brain .f-group { width:52%; }
.v-brain .f-brain { width:86%; }
.v-brain .br-row { font-size:13px; }
.v-brain .f-kids { align-items:start; }
.bus { display:block; width:100%; height:36px; overflow:visible; }
.ln { fill:none; stroke-width:2; stroke-dasharray:6 5; opacity:0; }
.ln.in { stroke:#d99a1c; } .ln.out { stroke:#1e3a8a; stroke-width:2.5; }
.story.on .ln.in { animation:show .3s 3.4s forwards, flow .7s linear infinite; }
.story.on .ln.out { animation:show .3s 5.2s forwards, flow .7s linear infinite; }
@keyframes show { to { opacity:1; } }
@keyframes flow { from { stroke-dashoffset:22; } to { stroke-dashoffset:0; } }
.f-kid.src { border-left-color:#d99a1c; }
.f-kid.src .k-lab { color:#a86f0c; }
.story.on .v-brain .f-group { animation:pop .4s 2.3s both; }
.story.on .v-brain .f-stem { animation:pop .4s 2.4s both; }
.story.on .v-brain .f-brain { animation:pop .4s 2.6s both; }
.story.on .f-kid.src { animation:pop .4s 3s both; }
.story.on .br-row.lit { animation:lit .8s 4.2s both; }
@keyframes lit { from { background:transparent; box-shadow:none; } 40% { background:#ffe08a; } to { background:#fff4d6; box-shadow:inset 3px 0 0 #f5b942; } }
.story.on .f-kid.act { animation:pop .4s 4.9s both, ring .5s 5.6s both; }
@keyframes ring { to { border-color:#1e3a8a; box-shadow:0 0 0 2px #1e3a8a, 0 6px 16px rgba(2,11,26,.12); } }
.legendline { display:flex; align-items:center; justify-content:center; gap:8px; margin-top:12px; font-size:11.5px; color:#6b7689; }
.li { width:22px; height:0; border-top:2px dashed; } .li.in { border-color:#d99a1c; } .li.out { border-color:#1e3a8a; margin-left:14px; }
@media (prefers-reduced-motion: reduce) { .story.on *, .story.on .v { animation:none !important; opacity:1; } .story.on .v-chat { display:none; } .ln { opacity:1; } .cap { display:none; } }
@media (max-width: 900px) { .story { height:700px; } .v-brain { padding:12px 10px 10px; justify-content:flex-start; } .v-brain .f-group { width:70%; } .v-brain .f-brain { width:100%; } }
@media (max-width: 900px) { .a-grid { grid-template-columns:1fr; } .pnav { grid-template-columns:repeat(3,1fr); } }
/* the two hero buttons are always the same size: side by side on a tablet, stacked full width on a phone (Dec 3) */
@media (max-width: 900px) { .hx .hero-ctas { display:grid; grid-template-columns:1fr 1fr; grid-auto-rows:1fr; gap:12px; max-width:520px; } .hx .hero-ctas .btn { width:100%; padding:15px 16px; } }
@media (max-width: 600px) { .hx .hero-ctas { grid-template-columns:1fr; gap:10px; max-width:360px; margin:26px auto 0; } }
/* the problems box */
/* the problems box */
.px { display:grid; grid-template-columns:minmax(280px, 380px) 1fr; background:#fff; border:1px solid #e1e6ee; border-radius:12px; box-shadow:0 18px 50px rgba(2,11,26,.08); overflow:hidden; margin-top:10px; text-align:left; }
.px-l { background:#f6f8fb; border-right:1px solid #e6ebf3; padding:10px 0; }
.px-i { display:flex; gap:14px; width:100%; font:inherit; text-align:left; background:none; border:0; border-left:3px solid transparent; padding:14px 20px 14px 17px; cursor:pointer; color:#3c4a63; }
.px-i + .px-i { border-top:1px solid #e6ebf3; }
.px-n { flex:none; font-size:12px; font-weight:700; color:#8a93a3; padding-top:2px; }
.px-t { font-size:14.5px; line-height:1.4; }
.px-t em { display:block; font-style:normal; font-size:11px; font-weight:700; letter-spacing:1.2px; text-transform:uppercase; color:#8a93a3; margin-bottom:3px; }
.px-i:hover { background:#eef2f8; color:#0C1930; }
.px-i.on { background:#fff; border-left-color:#1e3a8a; color:#0C1930; font-weight:600; margin-right:-1px; position:relative; }
.px-i.on .px-n, .px-i.on em { color:#1e3a8a; }
.px-r { display:grid; padding:28px 32px 26px; min-width:0; }
.px-p { grid-area:1/1; display:flex; flex-direction:column; opacity:0; visibility:hidden; transition:opacity .3s, visibility 0s .3s; min-width:0; }
.px-p.on { opacity:1; visibility:visible; transition:opacity .3s; }
.px-q { display:none; }
.px-lab { display:block; font-size:11.5px; font-weight:700; letter-spacing:1.6px; text-transform:uppercase; color:#1e3a8a; margin-bottom:8px; }
.px-copy h3 { font-size:22px; line-height:1.3; margin:0 0 8px; color:#0C1930; }
.px-copy p { font-size:15.5px; line-height:1.6; color:#3c4a63; margin:0 !important; max-width:none !important; }
.px-sw { display:flex; gap:22px; border-bottom:1px solid #e6ebf3; margin:22px 0 14px; }
.px-b { font:inherit; font-size:13.5px; color:#6b7689; background:none; border:0; padding:6px 0 9px; cursor:pointer; position:relative; }
.px-b:hover { color:#0C1930; }
.px[data-v="pain"] .px-b[data-v="pain"], .px[data-v="fix"] .px-b[data-v="fix"] { color:#0C1930; font-weight:600; }
.px[data-v="pain"] .px-b[data-v="pain"]::after, .px[data-v="fix"] .px-b[data-v="fix"]::after { content:""; position:absolute; left:0; right:0; bottom:-1px; height:2px; background:#1e3a8a; }
.px[data-v="pain"] .px-b[data-v="pain"]::after { background:#8a93a3; }
.px-v { display:grid; flex:1; }
.px-pain, .px-fix { grid-area:1/1; transition:opacity .25s; }
.px[data-v="fix"] .px-pain, .px[data-v="pain"] .px-fix { opacity:0; visibility:hidden; }
.px-pain { background:#f5f6f8; border:1px solid #e6e9ef; border-radius:8px; padding:14px 16px; align-self:start; }
.px-ph { font-size:12px; color:#8a93a3; margin-bottom:12px; }
.px-fix .flow { padding:18px 16px; }
.px-foot { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-top:20px; }
.px-next { font:inherit; font-size:14px; font-weight:600; color:#1e3a8a; background:none; border:0; cursor:pointer; display:flex; align-items:center; gap:6px; padding:8px 0; }
.px-next:hover { text-decoration:underline; }
@media (max-width: 900px) {
  .px { grid-template-columns:1fr; }
  .px-l { display:flex; overflow-x:auto; padding:0; border-right:0; border-bottom:1px solid #e6ebf3; scrollbar-width:none; }
  .px-i { flex:none; width:auto; gap:6px; border-left:0; border-bottom:2px solid transparent; padding:12px 14px; }
  .px-i + .px-i { border-top:0; }
  .px-i.on { border-bottom-color:#1e3a8a; margin:0; }
  .px-n { padding-top:0; font-size:11px; }
  .px-t { font-size:0; white-space:nowrap; }
  .px-t em { display:inline; font-size:13.5px; letter-spacing:0; text-transform:none; margin:0; color:inherit; }
  .px-q { display:block; font-size:19px !important; line-height:1.3 !important; font-weight:600; color:#0C1930 !important; margin:0 0 16px !important; }
  .px-r { padding:20px 16px; }
}
</style>'''

STORY_SCRIPT = '''<script>
(function () {
  var hero = document.querySelector('.hx'); if (!hero) return;
  var ids = [].map.call(hero.querySelectorAll('.pick'), function (b) { return b.dataset.p; }), id = ids[0];
  var tick = hero.querySelector('.tick'), stage = hero.querySelector('.stage');
  function restart(el, cls) { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); }
  function show(p) {
    id = p;
    hero.querySelectorAll('[data-p]').forEach(function (el) { if (el.dataset.p === id) restart(el, 'on'); else el.classList.remove('on'); });
    restart(tick, 'run');
  }
  function next() { show(ids[(ids.indexOf(id) + 1) % ids.length]); }
  hero.querySelectorAll('.pick').forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.p); }); });
  tick.addEventListener('animationend', function (ev) { if (ev.target === tick) next(); });
  // Pause only while a mouse is over the story itself. Touch screens never pause (a tap leaves :hover stuck on).
  var mouse = window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (mouse) {
    stage.addEventListener('mouseenter', function () { hero.classList.add('hold'); });
    stage.addEventListener('mouseleave', function () { hero.classList.remove('hold'); });
  }
  // A safety net: if the timer ever stops without moving on (a missed event, a tab put to sleep), move on anyway.
  setInterval(function () {
    if (document.hidden || hero.classList.contains('hold') || !tick.getAnimations) return;
    var a = tick.getAnimations()[0];
    if (!a || a.playState === 'finished' || a.playState === 'idle') next();
  }, 1000);
  // ?p=<id> opens on one problem (one ad per problem).
  var m = /[?#&]p=([a-z]+)/.exec(location.search + location.hash);
  show(m && ids.indexOf(m[1]) >= 0 ? m[1] : ids[0]);
})();
(function () {
  var box = document.querySelector('.px'); if (!box) return;
  var items = [].slice.call(box.querySelectorAll('.px-i')), panels = [].slice.call(box.querySelectorAll('.px-p'));
  function pick(id) {
    items.forEach(function (b) { var on = b.dataset.x === id; b.classList.toggle('on', on); b.setAttribute('aria-selected', on);
      if (on && innerWidth <= 900) box.querySelector('.px-l').scrollLeft = b.offsetLeft - 16; });
    panels.forEach(function (p) { p.classList.toggle('on', p.dataset.x === id); });
  }
  items.forEach(function (b) { b.addEventListener('click', function () { pick(b.dataset.x); }); });
  box.querySelectorAll('.px-b').forEach(function (b) { b.addEventListener('click', function () { box.dataset.v = b.dataset.v; }); });
  box.querySelectorAll('.px-next').forEach(function (b) { b.addEventListener('click', function () {
    var i = items.findIndex(function (x) { return x.classList.contains('on'); }); pick(items[(i + 1) % items.length].dataset.x); box.dataset.v = 'fix';
  }); });
  var h = location.hash.slice(1);
  pick(items.some(function (b) { return b.dataset.x === h; }) ? h : items[0].dataset.x);
})();
</script>'''
