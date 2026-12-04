// getaiprojecthub.com/account/enterprise/: a company's People, Roles, and Groups (supabase/enterprise.sql in the app
// repo). The server decides everything: this page only draws what enterprise_view answers and asks it to make changes.
// What it greys out here, the server refuses anyway.
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const cfg = window.BM_SUPABASE;
const supabase = createClient(cfg.url, cfg.key, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: 'pkce' } });
const LOGIN = '/account/login/?next=/account/enterprise/';

const PERMS = [
  ['billing', 'Manage billing and seats', ''],
  ['roles', 'Create and change roles', ''],
  ['people', 'Add and remove people', ''],
  ['groups', 'Create groups and assign people', ''],
  ['company', 'Edit the company brain', 'Used once company brains arrive'],
  ['brains', 'Edit brains of their groups', 'Also needed to choose a group\'s Editors'],
  ['approve', 'Approve suggestions', 'Used once company brains arrive'],
  ['suggest', 'Use brains and suggest changes', 'Everyone has this'],
];
const COLORS = ['#1e3a8a', '#0e7490', '#15803d', '#b45309', '#c2410c', '#be123c', '#0f766e', '#475569'];

let orgs = [], orgId = '', v = null, tab = 'people', sel = '', working = false, signedIn = '';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const dis = (ok) => (ok ? '' : 'disabled');
const count = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const may = (k) => v.me.perms.includes(k);
const canChange = (k) => v.org.active && may(k);
const role = (id) => v.roles.find((r) => r.id === id);
const person = (email) => v.people.find((p) => p.email === email) || { email, name: '' };
/** a role the person signed in may hand out, or act on: nothing in it they don't have */
const within = (r) => r.perms.every(may);
const lastOwner = (p) => p.accepted && role(p.role).key === 'owner' && v.people.filter((x) => x.accepted && x.role === p.role).length === 1;
const day = (t) => new Date(t).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
const initials = (p) => (p.name || p.email).split(/[ @._-]+/).filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join('');
const who = (p) => `<div class="who"><span class="av">${esc(initials(p))}</span><div>${esc(p.name || p.email)}<small>${esc(p.email)}</small></div></div>`;
const head = (h, p, btn = '') => `<div class="head"><div><h1>${h}</h1><p>${p}</p></div><span class="sp"></span>${btn}</div>`;
const dot = (c) => `<span class="dot" style="background:${esc(c)}"></span>`;

let timer;
function toast(t) { $('#toast').textContent = t; clearTimeout(timer); timer = setTimeout(() => { $('#toast').textContent = ''; }, 6000); }
function say(html) { $('#nav').hidden = true; $('#main').innerHTML = `<div class="msg">${html}</div>`; }

/** asks the server to change something; it answers with the page's new facts. A refusal is shown, nothing changes. */
async function change(fn, args) {
  if (working) return false;
  working = true; document.body.classList.add('busy');
  const { data, error } = await supabase.rpc(fn, { p_org: orgId, ...args });
  working = false; document.body.classList.remove('busy');
  if (error) { toast(error.message || 'That didn\'t work. Try again.'); await load(true); return false; }
  // null: the person took their own seat away
  if (data === null) { location.reload(); return true; }
  v = data; draw();
  if (fn === 'enterprise_person_add' || fn === 'enterprise_person_invite') sendMail(args.p_email);
  return true;
}

/** asks the server to send the invite now; if that fails it still goes within 5 minutes */
function sendMail(email) {
  toast(`Invite on its way to ${email}.`);
  supabase.functions.invoke('send-notices', { body: {} }).catch(() => {});
}

async function load(quiet) {
  const { data, error } = await supabase.rpc('enterprise_view', { p_org: orgId });
  if (error) { say(`<h2>Can't open your company</h2><p>${esc(error.message)}</p><p><a href="/account/">Back to My account</a></p>`); return; }
  v = data;
  if (!quiet) tab = location.hash.slice(1) in views ? location.hash.slice(1) : 'people';
  draw();
}

const views = {
  people() {
    const can = canChange('people'), full = v.people.length >= v.org.seats;
    return head('People', 'Everyone with a seat. Each person has one role and any number of groups.',
      `<div><small>${v.people.length} of ${count(v.org.seats, 'seat', 'seats')} used</small><div class="seats"><b style="width:${Math.min(100, (v.people.length / v.org.seats) * 100)}%"></b></div></div>
       <button class="pri" data-a="invite" ${dis(can && !full)}>Add people</button>`)
      + (may('people') ? '' : '<div class="note">Your role can see people but not change them.</div>')
      + `<div class="card scroll"><table><tr><th>Person</th><th>Role</th><th>Groups</th><th>Status</th><th></th></tr>${v.people.map((p) => {
        const mine = can && within(role(p.role)), movable = mine && !lastOwner(p);
        const groups = v.groups.map((g) => ({ g, m: g.members.find((x) => x.email === p.email) })).filter((x) => x.m);
        return `<tr><td>${who(p)}</td>
          <td><select data-c="role" data-id="${esc(p.email)}" ${dis(movable)} title="${lastOwner(p) ? 'There is always at least one Owner' : ''}">${v.roles.filter((r) => r.id === p.role || within(r)).map((r) => `<option value="${r.id}" ${r.id === p.role ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select></td>
          <td>${groups.map(({ g, m }) => `<span class="chip">${dot(g.color)}${esc(g.name)}${m.level === 'editor' ? ' · Editor' : ''}</span>`).join('')}
            ${canChange('groups') && v.groups.length ? `<button class="link" data-a="assign" data-id="${esc(p.email)}">Assign</button>` : ''}</td>
          <td>${p.accepted ? '<span class="state ok">Active</span>' : `<span class="state wait">${p.invited_at ? `Invited ${esc(day(p.invited_at))}` : 'Invite not sent'}</span>
            <button class="link" data-a="send" data-id="${esc(p.email)}" ${dis(mine)}>${p.invited_at ? 'Send again' : 'Send invite'}</button>`}</td>
          <td><button class="link bad" data-a="remove" data-id="${esc(p.email)}" ${dis(movable)}>Remove</button></td></tr>`;
      }).join('')}</table></div>`;
  },
  roles() {
    const can = canChange('roles');
    return head('Roles', 'What each role may do. Make your own for jobs the four built-in roles don\'t fit.',
      `<button class="pri" data-a="newrole" ${dis(can)}>New role</button>`)
      + `<div class="note">The four built-in roles can't be changed. Nobody can give out a permission they don't have.</div>
      <div class="card scroll"><table class="perm"><tr><th>May</th>${v.roles.map((r) => `<th>${esc(r.name)}<br>${r.key ? '<small>Built in</small>' : `<button class="link" data-a="renamerole" data-id="${r.id}" ${dis(can && within(r))}>Rename</button><button class="link bad" data-a="delrole" data-id="${r.id}" ${dis(can && within(r))}>Delete</button>`}</th>`).join('')}</tr>
      ${PERMS.map(([k, label, hint]) => `<tr><td>${label}<small>${hint}</small></td>${v.roles.map((r) => `<td><input type="checkbox" aria-label="${esc(r.name)}: ${esc(label)}" data-c="perm" data-id="${r.id}" data-k="${k}" ${r.perms.includes(k) ? 'checked' : ''} ${dis(!r.key && can && within(r) && k !== 'suggest' && may(k))}></td>`).join('')}</tr>`).join('')}
      <tr><td>People with this role</td>${v.roles.map((r) => `<td>${v.people.filter((p) => p.role === r.id).length}</td>`).join('')}</tr></table></div>`;
  },
  groups() {
    const all = may('groups'), can = canChange('groups');
    if (!v.groups.some((g) => g.id === sel)) sel = v.groups[0]?.id || '';
    const g = v.groups.find((x) => x.id === sel);
    const top = head(all ? 'Enterprise Groups' : 'Your groups', 'Put people in the groups they work in. Each group will get its own shared brain.',
      `<button class="pri" data-a="newgroup" ${dis(can)}>New group</button>`);
    if (!g) return top + `<div class="card">${all ? 'No groups yet.' : 'You aren\'t assigned to a group yet.'}</div>`;
    const others = v.people.filter((p) => !g.members.some((m) => m.email === p.email));
    return top + `<div class="split"><div class="side">${v.groups.map((x) => `<button class="${x.id === g.id ? 'on' : ''} ${x.archived ? 'old' : ''}" data-a="pick" data-id="${x.id}"><b>${dot(x.color)}${esc(x.name)}</b><small>${count(x.members.length, 'person', 'people')}${x.archived ? ' · Archived' : ''}</small></button>`).join('')}</div>
    <div><div class="card"><div class="row"><div><b style="font-size:17px">${esc(g.name)}</b><br><small>${esc(g.about)}</small></div><span class="sp"></span>
      ${can ? `<button data-a="editgroup">Edit</button><button data-a="archive">${g.archived ? 'Bring back' : 'Archive'}</button><button class="link bad" data-a="delgroup">Delete</button>` : ''}</div></div>
    <div class="card scroll"><h3>People</h3><table>${g.members.map((m) => {
      const lock = !can || (m.level === 'editor' && !may('brains'));
      return `<tr><td>${who(person(m.email))}</td><td><select data-c="level" data-id="${esc(m.email)}" ${dis(!lock && may('brains'))}><option value="member" ${m.level === 'member' ? 'selected' : ''}>Member of this group</option><option value="editor" ${m.level === 'editor' ? 'selected' : ''}>Editor of this group</option></select></td><td><button class="link bad" data-a="unassign" data-id="${esc(m.email)}" ${dis(!lock)}>Take out</button></td></tr>`;
    }).join('') || '<tr><td>Nobody yet.</td></tr>'}</table>
    ${can && others.length ? `<div class="row" style="margin-top:10px"><select id="addp" aria-label="Person to add">${others.map((p) => `<option value="${esc(p.email)}">${esc(p.name || p.email)}</option>`).join('')}</select><button data-a="addto">Add to group</button></div>` : ''}</div></div></div>`;
  },
  history() {
    return head('History', 'The last 50 changes: who made them and when.')
      + `<div class="card scroll"><table><tr><th>When</th><th>Who</th><th>What changed</th></tr>${v.log.map((l) => `<tr><td>${esc(new Date(l.at).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }))}</td><td>${esc(l.by || 'AI Project Hub')}</td><td>${esc(l.what)}</td></tr>`).join('') || '<tr><td>Nothing yet.</td></tr>'}</table></div>`;
  },
};

function draw() {
  const mine = role(v.me.role);
  $('#org').hidden = false;
  $('#org').innerHTML = (orgs.length > 1
    ? `<select id="orgpick" aria-label="Company">${orgs.map((o) => `<option value="${o.id}" ${o.id === orgId ? 'selected' : ''}>${esc(o.name)}</option>`).join('')}</select>`
    : `<b>${esc(v.org.name)}</b>`) + ' <small>Enterprise</small>';
  $('#me').textContent = `${v.me.email} · ${mine.name}`;
  const tabs = [['people', 'People', v.people.length], ['roles', 'Roles', v.roles.length], ['groups', 'Groups', v.groups.length]];
  if (may('people') || may('roles')) tabs.push(['history', 'History', '']);
  if (!tabs.some((t) => t[0] === tab)) tab = 'people';
  $('#nav').hidden = false;
  $('#nav').innerHTML = tabs.map(([k, l, n]) => `<button class="${tab === k ? 'on' : ''}" data-a="tab" data-id="${k}">${l}<i>${n}</i></button>`).join('');
  $('#main').innerHTML = (v.org.active ? '' : '<div class="note">Your company\'s Enterprise plan has ended. You can look, but nothing can be changed.</div>') + views[tab]();
}

/** a small dialog; done(fields) runs when its main button is used */
function ask(title, body, ok, done) {
  const d = $('#dlg');
  d.innerHTML = `<form method="dialog"><h2>${title}</h2>${body}<div class="row"><button value="no" formnovalidate>Cancel</button><button class="pri" value="yes">${ok}</button></div></form>`;
  d.returnValue = '';
  d.onclose = () => { if (d.returnValue === 'yes') done(new FormData(d.querySelector('form'))); };
  d.showModal();
}

const roleSave = (id, name, perms) => change('enterprise_role_save', { p_role: id, p_name: name, p_perms: perms });
const groupSave = (g, set) => change('enterprise_group_save', { p_group: g?.id ?? null, p_name: g?.name ?? '', p_about: g?.about ?? '', p_color: g?.color ?? COLORS[0], p_archived: !!g?.archived, ...set });
const setMember = (group, email, level) => change('enterprise_group_member', { p_group: group, p_email: email, p_level: level });
const groupFields = (g) => `<label>Name<input name="name" required maxlength="60" value="${esc(g?.name)}"></label>
  <label>What it covers<input name="about" maxlength="200" value="${esc(g?.about)}"></label>
  <div class="colors" role="radiogroup" aria-label="Color">${COLORS.map((c) => `<input type="radio" name="color" value="${c}" aria-label="Color ${c}" style="background:${c};border-color:${c}" ${c === (g?.color || COLORS[0]) ? 'checked' : ''}>`).join('')}</div>`;
const fromGroup = (f) => ({ p_name: f.get('name'), p_about: f.get('about'), p_color: f.get('color') });
const picked = () => v.groups.find((g) => g.id === sel);

const acts = {
  tab: (id) => { tab = id; history.replaceState(null, '', '#' + id); draw(); },
  pick: (id) => { sel = id; draw(); },
  invite: () => ask('Add people', `<label>Work email<input name="email" type="email" required maxlength="200" placeholder="name@company.com"></label>
    <label>Role<select name="role">${v.roles.filter(within).reverse().map((r) => `<option value="${r.id}" ${r.key === 'member' ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select></label>
    <small>We email them an invite. It takes a seat now and works once they sign in with this email and accept.</small>`, 'Send invite',
  (f) => change('enterprise_person_add', { p_email: f.get('email'), p_role: f.get('role') })),
  send: (email) => change('enterprise_person_invite', { p_email: email }),
  remove: (email) => ask(`Remove ${esc(person(email).name || email)}?`, `<p>Their seat is freed and they leave every group.${email === v.me.email ? ' <b>This is your own seat: you will lose access to this page.</b>' : ''}</p>`, 'Remove',
    () => change('enterprise_person_remove', { p_email: email })),
  assign: (email) => ask(`Groups for ${esc(person(email).name || email)}`, v.groups.map((g) => {
    const level = g.members.find((m) => m.email === email)?.level || '';
    const lock = level === 'editor' && !may('brains');
    return `<label>${esc(g.name)}<select name="${g.id}" ${dis(!lock)}><option value="">Not in this group</option><option value="member" ${level === 'member' ? 'selected' : ''}>Member</option>${may('brains') || lock ? `<option value="editor" ${level === 'editor' ? 'selected' : ''}>Editor</option>` : ''}</select></label>`;
  }).join(''), 'Save', async (f) => {
    // one change per group that differs; stops at the first refusal
    for (const g of [...v.groups]) {
      if (!f.has(g.id)) continue;
      const was = g.members.find((m) => m.email === email)?.level || '';
      if (f.get(g.id) !== was && !(await setMember(g.id, email, f.get(g.id)))) break;
    }
  }),
  newrole: () => ask('New role', `<label>Name<input name="name" required maxlength="40" placeholder="Project lead"></label><label>Start from<select name="from">${v.roles.filter(within).map((r) => `<option value="${r.id}" ${r.key === 'member' ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select></label>`, 'Create',
    (f) => roleSave(null, f.get('name'), role(f.get('from')).perms)),
  renamerole: (id) => ask('Rename role', `<label>Name<input name="name" required maxlength="40" value="${esc(role(id).name)}"></label>`, 'Save',
    (f) => roleSave(id, f.get('name'), role(id).perms)),
  delrole: (id) => ask(`Delete the role ${esc(role(id).name)}?`, '<p>This can\'t be undone.</p>', 'Delete', () => change('enterprise_role_delete', { p_role: id })),
  newgroup: () => ask('New Enterprise Group', groupFields(), 'Create', async (f) => {
    const name = String(f.get('name')).trim().toLowerCase();
    if (await groupSave(null, fromGroup(f))) { sel = v.groups.find((g) => g.name.toLowerCase() === name)?.id || sel; draw(); }
  }),
  editgroup: () => { const g = picked(); ask('Edit group', groupFields(g), 'Save', (f) => groupSave(g, fromGroup(f))); },
  archive: () => { const g = picked(); groupSave(g, { p_archived: !g.archived }); },
  delgroup: () => { const g = picked(); ask(`Delete ${esc(g.name)}?`, '<p>The group and who is in it are deleted. This can\'t be undone. Archive keeps it instead.</p>', 'Delete', () => change('enterprise_group_delete', { p_group: g.id })); },
  accept: (id) => answer('enterprise_accept', id),
  decline: (id) => ask('Decline this invite?', '<p>The seat is given back. You would need a new invite to join.</p>', 'Decline', () => answer('enterprise_decline', id)),
  signout: async () => { await supabase.auth.signOut(); location.href = LOGIN; },
  addto: () => setMember(sel, $('#addp').value, 'member'),
  unassign: (email) => setMember(sel, email, ''),
};

document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-a]'); if (!b || working) return;
  acts[b.dataset.a](b.dataset.id);
});
document.addEventListener('change', (e) => {
  const t = e.target;
  if (t.id === 'orgpick') { orgId = t.value; sel = ''; load(true); return; }
  const { c, id, k } = t.dataset;
  if (c === 'role') change('enterprise_person_role', { p_email: id, p_role: t.value });
  else if (c === 'level') setMember(sel, id, t.value);
  else if (c === 'perm') { const r = role(id); roleSave(id, r.name, t.checked ? [...r.perms, k] : r.perms.filter((x) => x !== k)); }
});

/** invites waiting for this email, with Accept and Decline; shown before the company page */
function invitePage(list) {
  say(`<h2>${list.length === 1 ? 'You have an invite' : 'You have invites'}</h2><p>Signed in as <b>${esc(signedIn)}</b></p>
    ${list.map((i) => `<div class="card invite"><div><b>${esc(i.name)}</b><small>${i.by ? `${esc(i.by)} invited you` : 'You were invited'} as ${esc(i.role)}</small></div><span class="sp"></span>
      <button data-a="decline" data-id="${i.id}">Decline</button><button class="pri" data-a="accept" data-id="${i.id}">Accept</button></div>`).join('')}
    <p><a href="/account/">${orgs.length ? 'Back to My account' : 'Decide later'}</a></p>`);
}

async function answer(fn, id) {
  if (working) return;
  working = true; document.body.classList.add('busy');
  const { error } = await supabase.rpc(fn, { p_org: id });
  working = false; document.body.classList.remove('busy');
  if (error) toast(error.message || 'That didn\'t work. Try again.');
  await open(fn === 'enterprise_accept' && !error ? id : '');
}

async function open(want) {
  const [mine, waiting] = [await supabase.rpc('enterprise_mine'), await supabase.rpc('enterprise_invites')];
  const bad = mine.error || waiting.error;
  if (bad) { say(`<h2>Can't open Enterprise</h2><p>${esc(bad.message)}</p><p><a href="/account/">Back to My account</a></p>`); return; }
  orgs = mine.data || [];
  $('#org').hidden = true; $('#me').textContent = '';
  if (waiting.data?.length) { invitePage(waiting.data); return; }
  if (!orgs.length) {
    say(`<h2>No company seat</h2><p>You are signed in as <b>${esc(signedIn)}</b>, which doesn't have a seat or an invite. If your invite went to another email, sign in with that one.</p>
      <p><button data-a="signout">Sign in with another email</button></p><p><a href="/pricing/">About Enterprise</a> · <a href="/account/">Back to My account</a></p>`);
    return;
  }
  orgId = orgs.some((o) => o.id === want) ? want : orgs[0].id;
  await load();
}

async function init() {
  const { data } = await supabase.auth.getSession();
  if (!data.session) { location.href = LOGIN; return; }
  signedIn = data.session.user.email;
  await open('');
}
init();
