# The Features page and the guides: plain, first-hand pages written to answer what people search for and what AI
# assistants are asked ("run Claude Code on a schedule", "manage Claude Code sessions", "memory across Claude threads").
# _build.py renders them (page hero, the article, related guides, a closing call to action), and puts them in
# sitemap.xml, llms.txt, and llms-full.txt. Facts must match the app (its app/ui/help.ts): change both together.
# Start every page with a one or two sentence answer, keep facts exact (prices come from _build.py's constants),
# and say plainly what the app does not do. No em-dashes, US English.

UPDATED_ISO = '2026-12-02'
UPDATED = 'December 2, 2026'

SHOT = '<figure><picture><source srcset="/assets/shots/{n}.webp" type="image/webp" /><img src="/assets/shots/{n}.png" alt="{a}" width="{w}" height="{h}" loading="lazy" /></picture><figcaption>{c}</figcaption></figure>'
BOTFLOW = SHOT.format(n='bot-flow', a='A bot in AI Project Hub drawn as a flow: When, Where, Its job, Rules, May do, Results', w=1424, h=861,
                      c='A bot is drawn as six steps. Click a step to change it.')
LAPTOP = SHOT.format(n='laptop-large', a='A code reviewer bot in AI Project Hub on a laptop', w=995, h=651,
                     c='A code reviewer bot, with its schedule and last run.')
DEVICES = SHOT.format(n='hero-devices', a='AI Project Hub on a desktop, a tablet, and a laptop', w=1080, h=724,
                      c='The same projects and threads on your desktop and your laptop.')

GUIDES = [
    # ------------------------------------------------------------------ features
    {
        'path': '/features/', 'nav': 'Features', 'section': None, 'kicker': 'Features',
        'title': 'Features · AI Project Hub, the desktop app for Claude Code',
        'h1': 'Everything AI Project Hub does',
        'desc': 'Every Claude Code thread and claude.ai chat in one window, groups with a shared brain, scheduled Claude Code bots, two linked devices, and sharing.',
        'answer': 'AI Project Hub is a desktop app for Windows and Mac that sits on top of Claude Code. It lists every Claude Code thread and claude.ai chat you have, groups them by client or product with a shared brain Claude reads, runs bots on a schedule, and lets your laptop work on your desktop\'s projects. The AI runs on your own Claude Pro or Max plan.',
        'body': '''
<h2 id="threads">Every Claude thread in one window</h2>
<p>The Projects page lists every Claude Code session on your account: the ones started in the Claude desktop app and the ones started in a terminal, by project folder. Add your chats with one sign-in and your claude.ai chats and Projects show beside them.</p>
<ul>
<li><b>Reply from AI Project Hub.</b> A reply continues the same Claude Code session, so it shows in the Claude app too. Pick what Claude may do (Ask before changes, Plan only, Edit files, Auto, Full access), the model, and the effort for each message.</li>
<li><b>Claude asks first.</b> When Claude wants to run a command or change a file, a popup lets you allow it, always allow it, or say no.</li>
<li><b>A better reply box.</b> Paste pictures, mention files with @, use lists and formatting, and queue a message while Claude works.</li>
<li><b>Files Claude mentions are links.</b> Click one to read it with an outline, search, and highlighting, or open it in VS Code, Cursor, or File Explorer.</li>
<li><b>Long threads condensed.</b> A tip says when a thread is long and how many tokens each message would save; condensing is Claude Code's own /compact.</li>
<li><b>Your names, stars, and archive.</b> Rename, star, or archive any thread without changing the Claude app's own records.</li>
</ul>
<p>More: <a href="/guides/manage-claude-code-sessions/">How to manage all your Claude Code sessions in one place</a>.</p>

<h2 id="groups">Groups</h2>
<p>A group holds everything for one client, product, or task: project folders, Claude Code threads, claude.ai chats and Projects, bots, and files. Anything can be in more than one group. Each group is drawn as a chart, with its projects in columns and their threads, bots, and files under them. Focus on a group and every list shows only its things.</p>
<p>The Free version includes 1 group. Pro has no limit.</p>

<h2 id="brain">A shared brain for each group</h2>
<p>A group's brain is one page: what the group is about, what was decided, how the pieces connect, and what is happening now. Every Claude Code message and bot run that AI Project Hub starts in the group gets it, so Claude starts with the background instead of asking again.</p>
<ul>
<li><b>Catches up on day one.</b> A new brain reads the group's project notes, history, threads, and reports.</li>
<li><b>Keeps up, with your approval.</b> A keeper looks at what happened each day or week and proposes updates you apply or dismiss.</li>
<li><b>Decisions travel.</b> Something settled in a claude.ai chat reaches the next Claude Code message in every project of the group.</li>
</ul>
<p>More: <a href="/guides/shared-memory-for-claude/">How to give Claude a memory that spans threads and projects</a>.</p>

<h2 id="bots">Bots that run Claude Code for you</h2>
<p>A bot does one job, like reviewing new commits every night, researching a topic each week, or watching for secrets in code. Describe it in a sentence or start from a template, test it once, and turn it on.</p>
''' + BOTFLOW + '''
<ul>
<li><b>Schedules.</b> On a schedule, after each commit, or only when you run it. Runs happen even with AI Project Hub closed.</li>
<li><b>Careful by default.</b> A bot only reads until you allow more. It never commits, pushes, deploys, or publishes, and one that may edit works in its own copy of the project (a git worktree).</li>
<li><b>Limits you set.</b> Each run has a token limit (400K by default) and all bots share a daily limit (3M by default).</li>
<li><b>Results in one inbox.</b> Findings land in your Inbox; open one in your editor, fix it with Claude, or mark it not an issue.</li>
<li><b>Skills, plugins, and connectors.</b> A bot can use the Claude Code skills and connectors you pick for it, and nothing else.</li>
</ul>
<p>Running bots needs Pro. On Free you can build one to see how it works. More: <a href="/guides/schedule-claude-code/">How to run Claude Code on a schedule</a>.</p>

<h2 id="devices">Two devices, one set of projects</h2>
<p>Pick your desktop as the primary device and link your laptop. From the laptop you see and continue the desktop's projects, threads, groups, and bots, live. Nothing is copied to the laptop: Claude works in the desktop's folders on its Claude plan. What goes between them is encrypted end to end.</p>
<p>Pro includes 2 devices; more are $5 a year each. More: <a href="/guides/claude-code-on-two-computers/">How to use Claude Code from your laptop on your desktop's projects</a>.</p>

<h2 id="sharing">Teams and sharing</h2>
<p>Make a team, invite people by email, and share a group or project with each person as Can view or Can edit. Nobody needs a Claude Team or Enterprise plan: each person uses their own Claude plan. Shared work is read live from your computer, never copied to our server. Teammates can't reply in your threads or run your bots.</p>

<h2 id="usage">Claude usage at a glance</h2>
<p>Today shows how much of your Claude plan you have used in this 5-hour session and this week, with when each resets, plus your bots' tokens today. AI Project Hub also keeps a local log of every Claude call it starts, in tokens, with no message text.</p>

<h2 id="safety">Private by design</h2>
<ul>
<li>Your projects, threads, groups, brains, bots, and reports stay on your computer. Our server keeps your account, plan, devices, and teams.</li>
<li>AI Project Hub runs Anthropic's own Claude Code, signed in to your own Claude account. It never uses an API key and never sees your Claude password.</li>
<li>Files that look like secrets are never shown or sent, and run logs have keys taken out.</li>
</ul>

<h2 id="requirements">What you need</h2>
<table>
<thead><tr><th>Need</th><th>Details</th></tr></thead>
<tbody>
<tr><td>A computer</td><td>Windows 10 or 11, or a Mac</td></tr>
<tr><td>A Claude plan</td><td>Claude Pro or Max, with Claude Code (the Claude desktop app includes it)</td></tr>
<tr><td>An AI Project Hub account</td><td>Free, or Pro for ${PRO_SALE} your first year (then ${PRO_YEAR} a year)</td></tr>
</tbody>
</table>
''',
        'related': ['/guides/getting-started/', '/guides/schedule-claude-code/', '/guides/shared-memory-for-claude/'],
    },
    # ------------------------------------------------------------------ guides index
    {
        'path': '/guides/', 'nav': 'Guides', 'section': None, 'kicker': 'Guides', 'index': True,
        'title': 'Guides · Claude Code with AI Project Hub',
        'h1': 'Guides',
        'desc': 'Step-by-step guides for Claude Code users: schedule Claude Code runs, manage every session in one place, give Claude a shared memory, and work from two computers.',
        'answer': 'Short, practical guides for people who use Claude Code and claude.ai every day, written by the people who build AI Project Hub.',
        'body': '',
        'related': [],
    },
    # ------------------------------------------------------------------ getting started
    {
        'path': '/guides/getting-started/', 'section': 'Guides', 'kicker': 'Guide',
        'title': 'Getting started with AI Project Hub · Set up in a few minutes',
        'h1': 'Getting started with AI Project Hub',
        'desc': 'Set up AI Project Hub on Windows or Mac in a few minutes: make an account, connect Claude Code, add your claude.ai chats, then make your first group and bot.',
        'answer': 'Make a free account, download AI Project Hub for Windows or Mac from your account page, and follow its three first-run steps: sign in, connect Claude Code, and add your claude.ai chats. Your Claude Code threads show at once.',
        'body': '''
<h2>Before you start</h2>
<ul>
<li>Windows 10 or 11, or a Mac.</li>
<li>A Claude Pro or Max plan. AI Project Hub runs Claude Code on your computer under your own Claude account and never uses an API key.</li>
<li>Claude Code. The Claude desktop app includes it; if it isn't on your computer, AI Project Hub links to Anthropic's setup page and finds it once it's installed.</li>
</ul>

<h2>1. Download the app</h2>
<p><a href="/account/signup/" data-dl><span data-dl-label>Download AI Project Hub free</span></a> for your computer, Windows or Mac, and open it. You make your account in the app with Google, GitHub, or email (or <a href="/account/signup/">on the website</a>). The Free version has no time limit and needs no card.</p>

<h2>2. The three first-run steps</h2>
<ol>
<li><b>Your account.</b> Continue with Google or GitHub, or sign in with the email and password you made on the website.</li>
<li><b>Connect Claude.</b> Link my Claude account opens Claude Code's own sign-in in its own window. AI Project Hub never sees your password.</li>
<li><b>Add your chats.</b> One more sign-in, just once, brings in your claude.ai chats and Projects. They live on claude.ai, not in Claude Code, so they are linked separately. You can skip it and add them later.</li>
</ol>
<p>AI Project Hub then opens on <b>Today</b>: your Claude usage, your most recent threads, your groups, and your bots' day.</p>

<h2>3. Find your threads</h2>
<p>Open <b>Projects</b>. Every folder you have worked in with Claude Code is there, with its threads, newest first. Click a thread to read it and reply; the reply continues the same session.</p>

<h2>4. Make a group and give it a brain</h2>
<p>Open <b>Groups</b>, make one for a client or product, and add its project folders, threads, and chats. Click <b>Give it a brain</b>: it catches up on what the group already holds, and from then on Claude starts every message in the group with that background.</p>

<h2>5. Make your first bot (Pro)</h2>
<p>On Today, describe what the bot should do in a sentence and click <b>Create bot</b>, or press Ctrl+N and pick a template, like a code reviewer. Click <b>Test run</b> to watch each step, then turn it on. What it finds lands in your Inbox.</p>
''',
        'related': ['/guides/manage-claude-code-sessions/', '/guides/shared-memory-for-claude/', '/guides/schedule-claude-code/'],
    },
    # ------------------------------------------------------------------ schedule
    {
        'path': '/guides/schedule-claude-code/', 'section': 'Guides', 'kicker': 'Guide',
        'title': 'How to run Claude Code on a schedule (Windows and Mac)',
        'h1': 'How to run Claude Code on a schedule',
        'desc': 'Run Claude Code every night or after each commit on Windows or Mac, read-only by default, with token limits and one inbox. Compared with a cron script.',
        'answer': 'To run Claude Code on a schedule, either write a script that calls <code>claude -p</code> and start it from cron or Windows Task Scheduler, or make a bot in AI Project Hub: describe the job, pick when it runs, and it runs Claude Code in your project on your own Claude plan, read-only by default, with a token limit and results in one inbox.',
        'body': '''
<h2>Option 1: a script and your system's scheduler</h2>
<p>Claude Code can run without a window: <code>claude -p "your prompt"</code> answers once and exits. Put that in a script inside your project folder and have cron (Mac, Linux) or Task Scheduler (Windows) start it. It works, and it costs nothing extra. You then look after the rest yourself:</p>
<ul>
<li>which tools Claude may use (set with flags such as <code>--allowedTools</code> or a permission mode, since nobody is there to approve a request),</li>
<li>a limit on how many tokens a run may use,</li>
<li>where the results go and how you notice them,</li>
<li>skipping a run when nothing changed, and</li>
<li>keeping edits away from the branch you work on.</li>
</ul>

<h2>Option 2: a bot in AI Project Hub</h2>
<p>A bot is Claude Code with one job and its own rules. You fill in six steps:</p>
''' + BOTFLOW + '''
<table>
<thead><tr><th>Step</th><th>What you set</th></tr></thead>
<tbody>
<tr><td>When</td><td>On a schedule (like weekdays at 2:00 AM), after each commit, or only when you run it</td></tr>
<tr><td>Where</td><td>One project, a group of projects, every project, or none (research)</td></tr>
<tr><td>Its job</td><td>What to do, in plain words, plus the model and effort</td></tr>
<tr><td>Rules</td><td>Checks it always follows, like US English or no secrets in code</td></tr>
<tr><td>May do</td><td>Read files, run commands, use the web, skills, or connectors. Read-only unless you give it more</td></tr>
<tr><td>Results</td><td>Where its report goes and when to tell you</td></tr>
</tbody>
</table>
<p>Click <b>Test run</b> to watch every step before it runs on its own, then turn it on.</p>

<h2>Runs with the app closed</h2>
<p>On Windows, one Windows task starts AI Project Hub at each bot's time, runs what is due with only its tray icon, and quits. On a Mac, a launchd agent does the same while you're logged in. A run missed while the computer was off or asleep starts when it's back. On Windows you can let it wake the PC.</p>

<h2>What keeps a scheduled run safe</h2>
<ul>
<li>A bot only reads until you allow more.</li>
<li>It never commits, pushes, deploys, or publishes. Those are blocked, not just discouraged.</li>
<li>A bot that may edit files works in its own git worktree, never on your working branch.</li>
<li>Files that look like secrets are always denied, and run logs have keys taken out.</li>
<li>Each run has a token limit (400K by default), all bots share a daily limit (3M by default), and quiet hours keep them off when you're using Claude yourself.</li>
<li>A bot that reviews commits skips the run when nothing new was committed, so it uses no tokens.</li>
</ul>

<h2>A script or a bot?</h2>
<table>
<thead><tr><th></th><th>Script + cron or Task Scheduler</th><th>AI Project Hub bot</th></tr></thead>
<tbody>
<tr><td>Cost</td><td>Free</td><td>Pro, ${PRO_SALE} your first year</td></tr>
<tr><td>Set up</td><td>Write and test the script yourself</td><td>Describe the job or pick a template</td></tr>
<tr><td>What Claude may do</td><td>Whatever your flags allow</td><td>Read-only until you allow more; commit, push, and deploy always blocked</td></tr>
<tr><td>Token limits</td><td>Build your own</td><td>Per run and per day</td></tr>
<tr><td>Results</td><td>Log files</td><td>An inbox, with Fix with Claude</td></tr>
<tr><td>Runs on</td><td>Your Claude plan</td><td>Your Claude plan, never an API key</td></tr>
<tr><td>Full control of every flag</td><td>Yes</td><td>The common ones, picked for you</td></tr>
</tbody>
</table>

<h2>Ideas for bots</h2>
<ul>
<li><b>Code reviewer:</b> reads the commits since its last run every night and reports problems.</li>
<li><b>Secrets watch:</b> checks new code for keys and passwords.</li>
<li><b>Topic researcher:</b> searches the web for news on a topic each week and writes a short report.</li>
<li><b>House rules check:</b> makes sure new text follows your style, like US English.</li>
</ul>
''',
        'related': ['/guides/getting-started/', '/features/', '/guides/shared-memory-for-claude/'],
    },
    # ------------------------------------------------------------------ sessions
    {
        'path': '/guides/manage-claude-code-sessions/', 'section': 'Guides', 'kicker': 'Guide',
        'title': 'How to manage all your Claude Code sessions and claude.ai chats in one place',
        'h1': 'Manage all your Claude Code sessions in one place',
        'desc': 'Every Claude Code session from the Claude app and the terminal, plus your claude.ai chats, in one list by project. Find, rename, and reply from one window.',
        'answer': 'AI Project Hub lists every Claude Code session on your computer, the ones started in the Claude desktop app and the ones started in a terminal, grouped by project folder, with your claude.ai chats and Projects beside them. You can search, rename, star, archive, and reply to any of them from one window.',
        'body': '''
<h2>Why threads get lost</h2>
<p>Claude Code keeps each session as a transcript in its own folder, the Claude desktop app keeps its own list, and claude.ai chats live online. After a few weeks of work across several projects, finding the thread where something was settled means opening all three.</p>

<h2>One list, by project</h2>
<p>The Projects page in AI Project Hub reads all of them:</p>
<ul>
<li><b>Claude Code sessions from the Claude app</b>, with their titles, stars, and archive.</li>
<li><b>Sessions started in a terminal</b>, from Claude Code's own transcripts.</li>
<li><b>claude.ai chats and Projects</b>, live, after one sign-in to claude.ai (or from a Claude data export).</li>
<li><b>Groups from the Claude app's sidebar</b>, as a menu, in the app's own order.</li>
</ul>
<p>A project is where a thread lives: a code folder or a claude.ai Project. Every folder you have worked in with Claude Code is added by itself. Search covers titles; All threads and Starred sit at the top.</p>

<h2>Continue any thread</h2>
<p>Open a thread to read it as a conversation, with each run of tool calls folded into one line you can open. The reply box continues the same session, so the Claude app shows the reply after a refresh. For each message pick what Claude may do, the model, and the effort. When Claude asks to do something, a popup lets you allow it, always allow it, or say no.</p>

<h2>Keep it tidy without touching Claude's files</h2>
<p>Rename, star, and archive are kept by AI Project Hub, so the Claude app's own records never change. A project can take a friendlier name too; its folder is never renamed. Right-click anything for what you can do with it.</p>

<h2>Organize by client with groups</h2>
<p>Put threads, chats, folders, and files for one client or product in a group, and give it a shared brain so Claude starts each message with the background. See <a href="/guides/shared-memory-for-claude/">how the shared brain works</a>.</p>

<h2>Is it included in Free?</h2>
<p>Yes. Your Claude Code threads and claude.ai chats, with replies, are in the Free version, on one computer.</p>
''',
        'related': ['/guides/shared-memory-for-claude/', '/guides/claude-code-on-two-computers/', '/features/'],
    },
    # ------------------------------------------------------------------ shared memory
    {
        'path': '/guides/shared-memory-for-claude/', 'section': 'Guides', 'kicker': 'Guide',
        'title': 'How to give Claude a memory across threads and projects',
        'h1': 'Give Claude a memory that spans threads and projects',
        'desc': 'Stop re-explaining your project to Claude. CLAUDE.md, claude.ai Projects, and group brains compared for keeping decisions across threads and chats.',
        'answer': 'Claude starts each new thread without what you decided in the last one. CLAUDE.md gives Claude Code the notes for one project, and a claude.ai Project gives chats shared knowledge. A group brain in AI Project Hub spans several projects and your claude.ai chats, is kept current by a keeper you approve, and is sent with every Claude Code message and bot run AI Project Hub starts in that group.',
        'body': '''
<h2>Three ways to give Claude background</h2>
<table>
<thead><tr><th></th><th>CLAUDE.md</th><th>claude.ai Project knowledge</th><th>AI Project Hub group brain</th></tr></thead>
<tbody>
<tr><td>Reaches</td><td>Claude Code in that folder</td><td>Chats in that Project</td><td>Claude Code messages and bot runs started from AI Project Hub in the group</td></tr>
<tr><td>Covers</td><td>One project</td><td>One Project</td><td>Several projects, threads, and claude.ai chats</td></tr>
<tr><td>Kept current by</td><td>You, by hand</td><td>You, by hand</td><td>A keeper that proposes updates you apply</td></tr>
<tr><td>Lives in</td><td>Your repository</td><td>claude.ai</td><td>Your computer, never in a repository</td></tr>
</tbody>
</table>
<p>They work together. Keep build steps and code rules in CLAUDE.md; use the brain for what crosses projects: decisions, how the pieces connect, and what is going on now.</p>

<h2>What a brain holds</h2>
<p>One Markdown page with four parts:</p>
<ul>
<li><b>About:</b> what the group is for.</li>
<li><b>Decisions and rules:</b> what was agreed, so it isn't argued again.</li>
<li><b>How the pieces connect:</b> which project talks to which.</li>
<li><b>Now:</b> what is in progress.</li>
</ul>
<p>It is kept short so it doesn't crowd Claude's context, and you can edit it like any page.</p>

<h2>How it stays current</h2>
<ol>
<li><b>Catch up.</b> A new brain reads what the group already holds: each project's notes and history, the group's threads and chats, and bot reports. Deep research reads more, for a larger group, and asks first because it uses more tokens.</li>
<li><b>The keeper.</b> Every day, every week, or when you ask, it reads what happened (commits, reports, threads) and proposes a new Now section and new decisions.</li>
<li><b>You approve.</b> Apply or dismiss each proposal, or let it apply on its own.</li>
</ol>

<h2>What it does not do</h2>
<ul>
<li>Messages you send from the Claude app or a terminal don't get the brain; only those sent from AI Project Hub do. Nothing is written into your projects.</li>
<li>Messages sent to claude.ai don't carry it, though the keeper reads the group's chats.</li>
</ul>

<h2>Try it on Free</h2>
<p>The Free version includes 1 group with its brain. Pro has unlimited groups.</p>
''',
        'related': ['/guides/manage-claude-code-sessions/', '/guides/getting-started/', '/features/'],
    },
    # ------------------------------------------------------------------ two computers
    {
        'path': '/guides/claude-code-on-two-computers/', 'section': 'Guides', 'kicker': 'Guide',
        'title': 'How to use Claude Code on your laptop with your desktop\'s projects',
        'h1': 'Use Claude Code from your laptop on your desktop\'s projects',
        'desc': 'Continue your desktop\'s Claude Code threads from your laptop, live and encrypted end to end, without copying projects or syncing folders. Windows and Mac.',
        'answer': 'Link your laptop to your desktop in AI Project Hub and the laptop shows the desktop\'s projects, threads, groups, and bots, live. Claude keeps working in the desktop\'s folders on its Claude plan, nothing is copied to the laptop, and everything between the two is encrypted end to end.',
        'body': '''
''' + DEVICES + '''
<h2>Why not just sync the folders?</h2>
<p>Claude Code's threads are tied to the folder and computer they started on. Syncing project folders with a cloud drive doesn't bring the threads, the Claude app's records, or a running answer with it, and two computers editing the same folder can clash.</p>

<h2>How linking works</h2>
<ol>
<li>On the computer with your projects, open Settings, Devices and pick <b>Primary device</b>. Keep AI Project Hub open or in the tray there.</li>
<li>On your laptop, signed in to the same account, pick <b>Linked device</b>, name it, and pick the primary. It shows a number.</li>
<li>The primary asks <b>Link a new device?</b> with the same number. Check they match and link it.</li>
</ol>
<p>That's once. After that the laptop connects by itself whenever both are on.</p>

<h2>What you can do from the laptop</h2>
<ul>
<li>Read and reply in the desktop's threads, with Claude working on the desktop.</li>
<li>See and change groups, brains, and bots.</li>
<li>Open a file Claude mentions; the laptop opens a copy.</li>
</ul>
<p>Things that would open a window on the desktop's screen, like File Explorer or a sign-in, aren't available from the laptop, and bots run only on the primary.</p>

<h2>Private between your devices</h2>
<p>Each message is encrypted on one device with a key only those two devices can work out (ECDH and AES-256-GCM), so our server passes it along without being able to read it.</p>

<h2>What it needs</h2>
<ul>
<li>Pro, which includes 2 devices. Each device past 2 is $5 a year.</li>
<li>The desktop on, with AI Project Hub open or in the tray (the menu bar on a Mac).</li>
</ul>
''',
        'related': ['/guides/manage-claude-code-sessions/', '/features/', '/guides/getting-started/'],
    },
]
