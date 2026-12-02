// getaiprojecthub.com/admin: website analytics for the admins listed in the server's bm_admins table (supabase/admin.sql
// in the app repo). The page only draws what the Edge Function `admin-analytics` answers; it refuses anyone else.
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const cfg = window.BM_SUPABASE;
const supabase = createClient(cfg.url, cfg.key, { auth: { persistSession: true, autoRefreshToken: true } });
const FN = cfg.url + '/functions/v1/admin-analytics';
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmt = (n) => Number(n || 0).toLocaleString('en-US');
const RANGES = [['hour', 'Last hour'], ['today', 'Today'], ['24h', 'Last 24 hours'], ['week', 'Last 7 days'], ['30d', 'Last 30 days'], ['90d', 'Last 90 days']];

let token = '', range = 'today', live = false, timer = null, seq = 0;

async function ask(action, extra = {}) {
  try {
    const r = await fetch(FN, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', apikey: cfg.key, Authorization: 'Bearer ' + token },
      body: JSON.stringify({ action, ...extra }),
    });
    return await r.json();
  } catch { return { ok: false, error: 'network' }; }
}
const say = (html) => { $('#msg').hidden = false; $('#msg').innerHTML = html; $('#app').hidden = true; };

async function init() {
  const { data } = await supabase.auth.getSession();
  if (!data.session) { location.href = '/account/login/?next=/admin/'; return; }
  token = data.session.access_token;
  const c = await ask('check');
  if (!c.ok) {
    say(c.error === 'forbidden'
      ? `<h2>Access denied</h2><p>This area is for AI Project Hub administrators only.</p><p>You are signed in as <b>${esc(data.session.user.email || 'unknown')}</b>. <a href="#" id="sw">Sign out and use another account</a></p><p><a href="/">Back to the site</a></p>`
      : `<h2>Can't open admin</h2><p class="err">${esc(c.error || 'error')}</p>`);
    const sw = document.getElementById('sw');
    if (sw) sw.onclick = async (e) => { e.preventDefault(); await supabase.auth.signOut(); location.href = '/account/login/?next=/admin/'; };
    return;
  }
  try { localStorage.setItem('bm_internal', '1'); } catch { /* ignore */ }  // our own visits stay out of the numbers
  $('#who').textContent = c.email;
  $('#out').hidden = false;
  $('#out').onclick = async () => { await supabase.auth.signOut(); location.href = '/account/login/'; };
  $('#msg').hidden = true; $('#app').hidden = false;
  drawRanges();
  await load();
  timer = setInterval(() => { if (document.visibilityState === 'visible') load(true); }, 60000);
}

function drawRanges() {
  $('#ranges').innerHTML = RANGES.map(([k, l]) => `<button data-r="${k}" class="${!live && k === range ? 'on' : ''}">${l}</button>`).join('')
    + `<span class="sp"></span><button data-live="1" class="${live ? 'on' : ''}">${live ? 'Live: on' : 'Go live'}</button>`;
  $('#ranges').querySelectorAll('[data-r]').forEach((b) => { b.onclick = () => { range = b.dataset.r; live = false; drawRanges(); load(); }; });
  $('#ranges').querySelector('[data-live]').onclick = () => { live = !live; drawRanges(); load(); if (live) liveLoop(); };
}
function liveLoop() { setTimeout(() => { if (live) { load(true); liveLoop(); } }, 5000); }

async function load(silent) {
  const mine = ++seq;
  if (!silent) $('#body').innerHTML = '<p class="msg">Loading…</p>';
  const d = await ask(live ? 'live' : 'overview', { range });
  if (mine !== seq) return;
  if (!d.ok) {
    $('#body').innerHTML = `<div class="card msg"><h2>Not available</h2><p class="err">${
      d.error === 'posthog_not_configured'
        ? 'PostHog is not connected yet. Set POSTHOG_PROJECT_ID and POSTHOG_PERSONAL_API_KEY as secrets on the admin-analytics function.'
        : 'The analytics query failed (' + esc(d.error || 'error') + ').'}</p></div>`;
    return;
  }
  $('#body').innerHTML = live ? liveHtml(d.events || []) : overviewHtml(d);
  $('#foot').textContent = `Live from PostHog, refreshed ${new Date().toLocaleTimeString('en-US', { timeZone: 'America/Chicago' })} CT. People only: our own visits and bots are left out.`;
}

const secs = (s) => (s < 60 ? s + 's' : Math.floor(s / 60) + 'm ' + String(s % 60).padStart(2, '0') + 's');
const stat = (label, value) => `<div class="card"><h3>${label}</h3><div class="big">${value}</div></div>`;

function table(title, list, d, key = 'key') {
  const total = d.totals.visitors || list.reduce((n, r) => n + Number(r.visitors || r.visits || 0), 0);
  const failed = d.errors && d.errors[title.toLowerCase()];
  const body = (list || []).map((r) => {
    const v = Number(r.visitors ?? r.visits ?? 0), pct = total ? Math.min(100, Math.round((100 * v) / total)) : 0;
    return `<tr><td>${esc(r[key])}<span class="b" style="width:${pct}%"></span></td><td class="n">${fmt(v)}</td>${r.pageviews != null ? `<td class="n">${fmt(r.pageviews)}</td>` : ''}</tr>`;
  }).join('');
  const hasPv = (list || []).some((r) => r.pageviews != null);
  return `<div class="card"><h3>${title}</h3><table><thead><tr><th></th><th class="n">${hasPv || !list.length ? 'Visitors' : 'Visits'}</th>${hasPv ? '<th class="n">Views</th>' : ''}</tr></thead><tbody>${
    body || `<tr><td colspan="3">${failed ? '<span class="err">Query failed.</span>' : 'No data yet.'}</td></tr>`}</tbody></table></div>`;
}

function chart(trend, bucket) {
  if (!trend.length) return '<p class="msg">No visits in this period yet.</p>';
  const W = 1100, H = 190, L = 34, B = 22, max = Math.max(1, ...trend.map((t) => Number(t.pageviews)));
  const bw = (W - L) / trend.length;
  const label = (b) => (bucket === 'hour' ? new Date(b).toLocaleTimeString('en-US', { hour: 'numeric' }) : new Date(b).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
  const every = Math.ceil(trend.length / 12);
  const bars = trend.map((t, i) => {
    const h = ((H - B - 6) * Number(t.pageviews)) / max, x = L + i * bw;
    return `<rect x="${x + 1}" y="${H - B - h}" width="${Math.max(1, bw - 2)}" height="${h}" rx="2" fill="#1e3a8a" opacity=".8"><title>${label(t.bucket)}: ${fmt(t.pageviews)} views, ${fmt(t.visitors)} visitors</title></rect>`
      + (i % every === 0 ? `<text x="${x}" y="${H - 6}">${label(t.bucket)}</text>` : '');
  }).join('');
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Page views over time"><text x="0" y="12">${fmt(max)}</text><line x1="${L}" x2="${W}" y1="${H - B}" y2="${H - B}" stroke="#e2e8f0"/>${bars}</svg>`;
}

const NAMES = { oauth_started: 'Started Google/GitHub sign-up', signup_submitted: 'Submitted the sign-up form', login_completed: 'Logged in', checkout_started: 'Opened Stripe checkout',
  promo_applied: 'Used a promo code', checkout_completed: 'Finished checkout', download_click: 'Clicked a download', contact_sent: 'Sent the contact form', pricing_view: 'Viewed pricing' };

function funnelHtml(f) {
  const steps = [['Visited', f.visited], ['Viewed pricing', f.pricing], ['Clicked a sign-up button', f.clicked_signup], ['Signed up', f.signed_up], ['Opened checkout', f.checkout], ['Paid or used a promo', f.paid]];
  const top = Math.max(1, Number(steps[0][1] || 0));
  return `<div class="card"><h3>Funnel (people)</h3><table><tbody>${steps.map(([l, v]) => `<tr><td>${l}<span class="b" style="width:${Math.min(100, Math.round(100 * Number(v || 0) / top))}%"></span></td><td class="n">${fmt(v)}</td><td class="n">${Math.round(100 * Number(v || 0) / top)}%</td></tr>`).join('')}</tbody></table></div>`;
}
function simple(title, rows, cols) {
  return `<div class="card"><h3>${title}</h3><table><thead><tr>${cols.map((c) => `<th class="${c[2] ? 'n' : ''}">${c[0]}</th>`).join('')}</tr></thead><tbody>${
    (rows || []).map((r) => `<tr>${cols.map((c) => `<td class="${c[2] ? 'n' : ''}">${c[2] ? fmt(r[c[1]]) : esc(c[3] ? c[3](r) : r[c[1]])}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${cols.length}">Nothing yet.</td></tr>`}</tbody></table></div>`;
}

function cardsHtml(c) {
  if (!c) return '';
  const one = (label, x, sub) => `<div class="card"><h3>${label}</h3><div class="big">${fmt(x.range)}</div><div class="msg" style="margin-top:4px">${fmt(x.total)} all time${sub ? ' · ' + sub : ''}</div></div>`;
  return `<div class="grid" style="margin-bottom:14px">${one('Downloads', c.downloads)}${one('Installs', c.installs)}${one('Accounts', c.accounts)}${one('Subscriptions', c.subscriptions, c.subscriptions.promo ? fmt(c.subscriptions.promo) + ' on a promo' : '')}</div>`;
}

function overviewHtml(d) {
  const t = d.totals;
  return cardsHtml(d.cards) + `<div class="grid">${stat('Visitors', fmt(t.visitors))}${stat('Page views', fmt(t.pageviews))}${stat('Visits', fmt(t.sessions))}${stat('Typical visit', t.typical_n ? secs(t.typical_secs) : '–')}</div>
  <div class="card wide" style="margin-bottom:14px"><h3>Page views over time (Central time)</h3>${chart(d.trend, d.bucket)}</div>
  ${simple('Longest visits (the middle visit lasts ' + (t.typical_n ? secs(t.typical_secs) : '–') + '; one-click visits left out)', d.longest, [['Time', 'secs', 0, (r) => secs(Number(r.secs))], ['Location', 'place'], ['Source', 'source'], ['Result', 'result']])}
  <div class="cols" style="margin:14px 0">
    ${funnelHtml(d.funnel || {})}
    ${simple('Actions', d.conversions, [['Action', 'key', 0, (r) => NAMES[r.key] || r.key], ['People', 'visitors', 1], ['Times', 'count', 1]])}
    ${simple('Campaigns: source / medium / campaign', d.sources, [['', 'key'], ['Visitors', 'visitors', 1], ['Views', 'pageviews', 1], ['Sign-ups', 'signups', 1], ['Paid', 'paid', 1]])}
    ${simple('Button and link clicks', d.clicks, [['Button [kind]', 'key'], ['Clicks', 'clicks', 1], ['People', 'visitors', 1]])}
  </div>
  <div class="cols">
    ${table('Pages', d.pages, d)}${table('Entry pages', d.entries, d)}${table('Referrers', d.referrers, d)}${table('First touch (where they first came from)', d.first_touch, d)}${table('Campaigns', d.campaigns, d)}
    ${table('Countries', d.countries, d)}${table('Cities', d.cities, d)}${table('Devices', d.devices, d)}${table('Browsers', d.browsers, d)}${table('Systems', d.systems, d)}
  </div>`;
}

function liveHtml(ev) {
  const rel = (ts) => { const s = Math.max(0, Math.round((Date.now() - Date.parse(ts.replace(' ', 'T') + (/Z|\+/.test(ts) ? '' : 'Z'))) / 1000)); return s < 60 ? s + 's ago' : Math.floor(s / 60) + 'm ago'; };
  return `<div class="card"><h3>The last 30 minutes (refreshes every 5 seconds)</h3><table><thead><tr><th>When</th><th>Event</th><th>Page</th><th>From</th><th>Where</th><th>Device</th></tr></thead><tbody>${
    ev.map((e) => `<tr><td>${esc(rel(e.ts))}</td><td>${esc(e.event)}</td><td>${esc(e.path || '')}</td><td>${esc(e.referrer || '')}</td><td>${esc([e.city, e.country].filter(Boolean).join(', '))}</td><td>${esc([e.device, e.browser].filter(Boolean).join(' · '))}</td></tr>`).join('')
    || '<tr><td colspan="6">Nothing in the last 30 minutes.</td></tr>'}</tbody></table></div>`;
}

init();
