// bm-auth.js: AI Project Hub website accounts, modeled on WhereTo's wt-auth.js. A browser module that talks to the
// AI Project Hub server (Supabase) with the public key; the server's locked tables and row rules protect the data.
// Pages opt in with data-bm-page="signup|login|reset|account". Every page also gets the header account button.
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const cfg = window.BM_SUPABASE || {};
export const supabase = createClient(cfg.url, cfg.key, {
  auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: 'pkce' },
});
const SITE = window.location.origin;

// ---------- downloads ----------
// The installers live on the public GitHub repo vinnyfratto/ai-project-hub-downloads (Releases; Vinny, Nov 29), put
// there by the app's `npm run publish-downloads`, with the version in each name (AI-Project-Hub-Setup-1.0.2.exe,
// AI-Project-Hub-1.0.2.dmg). The buttons start on the newest release's page and point at its files once GitHub answers.
const DL_REPO = 'vinnyfratto/ai-project-hub-downloads';
const DL = {
  win: { name: 'Windows', match: /^AI-Project-Hub-Setup(-[\d.]+)?\.exe$/, note: '<b>First time?</b> Windows may say it protected your PC (the installer isn\'t signed yet): click <b>More info</b>, then <b>Run anyway</b>. It installs for you only and opens by itself.' },
  mac: { name: 'Mac', match: /^AI-Project-Hub(-[\d.]+)?\.dmg$/, note: '<b>First time?</b> Open the download, drag AI Project Hub to Applications, and open it. It\'s signed and checked by Apple, so it opens with no warning. One app for Apple silicon and Intel Macs.' },
};
const DL_PAGE = `https://github.com/${DL_REPO}/releases/latest`;
/** this computer: 'mac', 'win', or '' (a phone, a tablet, Linux) */
function thisOs() {
  const p = ((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '') + ' ' + navigator.userAgent;
  if (/iPhone|iPad|iPod|Android/i.test(p)) return '';
  if (/Mac/i.test(p)) return 'mac';
  if (/Win/i.test(p)) return 'win';
  return '';
}
function drawDownload() {
  const win = document.getElementById('dl-win'), mac = document.getElementById('dl-mac'); if (!win || !mac) return;
  win.href = DL_PAGE; mac.href = DL_PAGE;
  const os = thisOs(), first = os || 'win';
  // both buttons look the same (Vinny, Nov 29: both dark); this computer's comes first
  if (first === 'mac') document.getElementById('dl-buttons').prepend(mac);
  document.getElementById('dl-note').innerHTML = os
    ? DL[first].note + ' Then sign in with this account.'
    : `${DL.win.note}<br />${DL.mac.note}<br />Then sign in with this account.`;
  // the newest files, with the version and size, when GitHub says (until then, and if it doesn't, the release page)
  fetch(`https://api.github.com/repos/${DL_REPO}/releases/latest`).then((r) => (r.ok ? r.json() : null)).then((rel) => {
    if (!rel) return;
    const file = (k) => (rel.assets || []).find((x) => DL[k].match.test(x.name));
    for (const [k, el] of [['win', win], ['mac', mac]]) { const f = file(k); if (f) el.href = f.browser_download_url; }
    const a = file(first);
    const v = String(rel.tag_name || '').replace(/^v/, '');
    setText('dl-meta', [v && `Version ${v}`, a && `${DL[first].name} ${Math.round(a.size / 1e6)} MB`, rel.published_at && `released ${fmtDate(rel.published_at)}`].filter(Boolean).join(' · '));
  }).catch(() => {});
}

// ---------- helpers ----------
function show(el, type, msg) { if (!el) return; el.className = 'alert show alert-' + type; el.textContent = msg; }
function hide(el) { if (el) el.className = 'alert'; }
function busy(btn, on, label) {
  if (!btn) return;
  btn.disabled = on;
  if (on) { btn.dataset.label = btn.textContent; btn.textContent = label || 'Working...'; }
  else if (btn.dataset.label) btn.textContent = btn.dataset.label;
}
function friendly(error) {
  const m = (error && error.message) || 'Something went wrong. Please try again.';
  if (/already registered/i.test(m)) return 'An account with this email already exists. Try logging in.';
  if (/invalid login/i.test(m)) return 'Email or password is incorrect.';
  if (/email not confirmed/i.test(m)) return 'Please confirm your email first. Check your inbox.';
  if (/rate limit/i.test(m)) return 'Too many tries for now. Wait a few minutes, then try again.';
  return m;
}
// Device Qty: how many devices in all, never under the 2 Pro includes; each one past that is the add-on.
// A picked count is carried to checkout as ?devices=3.
const INCLUDED = 2, MAX_QTY = INCLUDED + 20, DEVICE_YEAR = 5;
const qtyIn = (q) => { const n = Number(q.get('devices')); return Number.isInteger(n) && n >= INCLUDED && n <= MAX_QTY ? n : 0; };
const qtyNote = (n) => (n > INCLUDED ? `${INCLUDED} included + ${n - INCLUDED} extra: +$${(n - INCLUDED) * DEVICE_YEAR} a year` : 'Included');
/** runs one Device Qty control: - and +, typing, and the arrow keys; onChange hears every new count */
function qtyBox(id, onChange) {
  const el = document.getElementById(id); if (!el) return null;
  const input = el.querySelector('input'), note = el.querySelector('.qty-note');
  const less = el.querySelector('[data-step="-1"]'), more = el.querySelector('[data-step="1"]');
  let value = INCLUDED, off = false;
  const draw = () => { note.textContent = qtyNote(value); less.disabled = off || value <= INCLUDED; more.disabled = off || value >= MAX_QTY; input.disabled = off; };
  const set = (n, tell) => {
    const next = Math.min(MAX_QTY, Math.max(INCLUDED, Math.round(Number(n)) || INCLUDED)), changed = next !== value;
    value = next; input.value = String(value); draw();
    if (tell && changed && onChange) onChange(value);
  };
  less.addEventListener('click', () => set(value - 1, true));
  more.addEventListener('click', () => set(value + 1, true));
  input.addEventListener('input', () => { input.value = input.value.replace(/\D/g, ''); });
  input.addEventListener('change', () => set(input.value, true));
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); set(value + (e.key === 'ArrowUp' ? 1 : -1), true); }
    else if (e.key === 'Enter') { e.preventDefault(); set(input.value, true); }
  });
  draw();
  return { get: () => value, set: (n) => set(n, false), disable: (on) => { off = on; draw(); } };
}
/** sign up and log in on the way to Pro: the count goes into the address, so it follows every way of signing in */
function initBuyQty() {
  if (!buying()) return;
  const keep = (n) => {
    const q = new URLSearchParams(location.search);
    q.set('devices', String(n));
    history.replaceState(null, '', location.pathname + '?' + q.toString() + location.hash);
    keepQuery();
  };
  const box = qtyBox('buy-qty', keep); if (!box) return;
  const first = qtyIn(new URLSearchParams(location.search)) || INCLUDED;
  box.set(first); keep(first);
  document.getElementById('buy-qty').hidden = false;
}
// a same-site place to go after signing in (?next=/path), never another site
function nextTarget(fallback) {
  try {
    const q = new URLSearchParams(location.search), n = q.get('next');
    if (n && n[0] === '/' && n[1] !== '/') return n;
    if (q.get('plan') === 'pro') return '/account/?buy=pro' + (qtyIn(q) ? '&devices=' + qtyIn(q) : '');
  } catch (_e) { /* ignore */ }
  return fallback;
}
/** came here to buy Pro (from a Get Pro button, or sent on to log in or sign up on the way) */
const buying = () => /buy=pro/.test(nextTarget('')) || new URLSearchParams(location.search).get('buy') === 'pro';
/** 1 Account, 2 Payment, 3 Download; `at` is the current step (4 = all done) */
function drawSteps(at) {
  const el = document.getElementById('bm-steps'); if (!el) return;
  const names = ['Account', 'Payment', 'Download'];
  el.innerHTML = names.map((n, i) => `<li class="${i + 1 < at ? 'done' : i + 1 === at ? 'on' : ''}"><b>${i + 1 < at ? '&#10003;' : i + 1}</b>${n}</li>`).join('');
  el.hidden = false;
}
/** links marked data-keep-query carry this page's ?plan / ?next on, so switching between log in and sign up keeps the purchase */
function keepQuery() {
  if (!location.search) return;
  document.querySelectorAll('a[data-keep-query]').forEach((a) => { a.href = a.getAttribute('href').split('?')[0] + location.search; });
}
const EYE = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1.5 12S5 5 12 5s10.5 7 10.5 7-3.5 7-10.5 7S1.5 12 1.5 12z"/><circle cx="12" cy="12" r="3.2"/></svg>';
const EYE_OFF = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3l18 18"/><path d="M10.6 5.2A10.9 10.9 0 0 1 12 5c7 0 10.5 7 10.5 7a13.2 13.2 0 0 1-3.1 3.9M6.6 6.6C3.7 8.4 1.5 12 1.5 12s3.5 7 10.5 7a10.4 10.4 0 0 0 4.2-.9"/><path d="M9.5 9.9a3.2 3.2 0 0 0 4.6 4.5"/></svg>';
function initPasswordToggles() {
  document.querySelectorAll('.pw-toggle').forEach((btn) => {
    const input = btn.closest('.pw-field')?.querySelector('input'); if (!input) return;
    btn.innerHTML = EYE;
    btn.addEventListener('click', () => {
      const showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      btn.innerHTML = showing ? EYE : EYE_OFF;
      btn.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');
    });
  });
}

// ---------- Google and GitHub ----------
function initProviders() {
  const alertEl = document.getElementById('bm-alert');
  document.querySelectorAll('[data-provider]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      hide(alertEl);
      const terms = document.querySelector('input[name="terms"]');
      if (terms && !terms.checked) { show(alertEl, 'error', 'Please accept the Terms to continue.'); return; }
      busy(btn, true, 'Opening ' + (btn.dataset.provider === 'github' ? 'GitHub' : 'Google') + '...');
      window.bmTrack?.('oauth_started', { provider: btn.dataset.provider });
      const { error } = await supabase.auth.signInWithOAuth({
        provider: btn.dataset.provider,
        options: { redirectTo: SITE + nextTarget('/account/') },
      });
      if (error) { busy(btn, false); show(alertEl, 'error', friendly(error)); }
    });
  });
}

// ---------- sign up ----------
function initSignup() {
  const form = document.getElementById('bm-signup-form'); if (!form) return;
  const alertEl = document.getElementById('bm-alert');
  const btn = form.querySelector('button[type="submit"]');
  // someone already signed in picks the count on the step before payment, so it isn't filled in for them
  const asCame = nextTarget('/account/');
  supabase.auth.getSession().then(({ data }) => { if (data.session) location.href = asCame; });
  initBuyQty();
  if (buying()) {
    drawSteps(1);
    setText('su-kicker', 'Get Pro');
    setText('su-sub', 'Create your account, then pay securely with Stripe. One account works in the app and on this website.');
  }
  const start = document.getElementById('su-start'), inbox = document.getElementById('su-inbox'), login = document.getElementById('su-login');
  let sentTo = '';
  const showInbox = (email) => {
    sentTo = email;
    setText('su-inbox-email', email);
    document.getElementById('su-inbox-next').hidden = !buying();
    start.hidden = true; login.hidden = true; inbox.hidden = false; hide(alertEl);
    setText('su-title', 'Almost there');
  };
  form.addEventListener('submit', async (e) => {
    e.preventDefault(); hide(alertEl);
    const fd = new FormData(form);
    const name = String(fd.get('name') || '').trim();
    const email = String(fd.get('email') || '').trim(), password = String(fd.get('password') || '');
    if (!name) { show(alertEl, 'error', 'Please enter your name.'); return; }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { show(alertEl, 'error', 'Please enter a valid email address.'); return; }
    if (password.length < 8) { show(alertEl, 'error', 'Password must be at least 8 characters.'); return; }
    const [first, ...rest] = name.split(/\s+/);
    busy(btn, true, 'Creating your account...');
    const next = nextTarget('/account/');
    const { data, error } = await supabase.auth.signUp({
      email, password,
      options: {
        emailRedirectTo: SITE + next,
        data: { first_name: first, last_name: rest.join(' '), full_name: name, signup_source: 'web', marketing_opt_in: fd.get('marketing_opt_in') === 'on', terms_accepted: true },
      },
    });
    busy(btn, false);
    if (error) { show(alertEl, 'error', friendly(error)); return; }
    window.bmTrack?.('signup_submitted', { method: 'email', buying: buying() });
    if (data.session) { location.href = next; return; }
    showInbox(email);
  });
  document.getElementById('su-resend')?.addEventListener('click', async (ev) => {
    const b = ev.currentTarget; busy(b, true, 'Sending...');
    const { error } = await supabase.auth.resend({ type: 'signup', email: sentTo, options: { emailRedirectTo: SITE + nextTarget('/account/') } });
    busy(b, false);
    show(alertEl, error ? 'error' : 'success', error ? friendly(error) : `Sent again to ${sentTo}.`);
  });
  document.getElementById('su-restart')?.addEventListener('click', (ev) => {
    ev.preventDefault(); inbox.hidden = true; start.hidden = false; login.hidden = false; hide(alertEl);
    setText('su-title', 'Create your account'); document.getElementById('su-email')?.focus();
  });
}

// ---------- log in ----------
function initLogin() {
  const form = document.getElementById('bm-login-form'); if (!form) return;
  const alertEl = document.getElementById('bm-alert');
  const btn = form.querySelector('button[type="submit"]');
  const asCame = nextTarget('/account/');
  supabase.auth.getSession().then(({ data }) => { if (data.session) location.href = asCame; });
  initBuyQty();
  if (buying()) {
    drawSteps(1);
    setText('li-kicker', 'Get Pro');
    setText('li-sub', 'Log in, then pay securely with Stripe.');
  }
  form.addEventListener('submit', async (e) => {
    e.preventDefault(); hide(alertEl);
    const fd = new FormData(form);
    busy(btn, true, 'Signing in...');
    const { error } = await supabase.auth.signInWithPassword({ email: String(fd.get('email') || '').trim(), password: String(fd.get('password') || '') });
    busy(btn, false);
    if (error) { show(alertEl, 'error', friendly(error)); return; }
    window.bmTrack?.('login_completed', { method: 'email' });
    location.href = nextTarget('/account/');
  });
}

// ---------- password reset (ask for a link, then set a new password from it) ----------
function initReset() {
  const reqForm = document.getElementById('bm-reset-request-form');
  const setForm = document.getElementById('bm-reset-set-form');
  const alertEl = document.getElementById('bm-alert');
  supabase.auth.onAuthStateChange((event) => {
    if (event === 'PASSWORD_RECOVERY') {
      if (reqForm) reqForm.style.display = 'none';
      if (setForm) setForm.style.display = 'block';
      show(alertEl, 'info', 'Enter a new password for your account.');
    }
  });
  if (reqForm) {
    const btn = reqForm.querySelector('button[type="submit"]');
    reqForm.addEventListener('submit', async (e) => {
      e.preventDefault(); hide(alertEl);
      const email = String(new FormData(reqForm).get('email') || '').trim();
      busy(btn, true, 'Sending...');
      await supabase.auth.resetPasswordForEmail(email, { redirectTo: SITE + '/account/reset/' });
      busy(btn, false);
      // the same answer either way, so nobody can tell which emails have accounts
      show(alertEl, 'success', 'If an account exists for that email, a password-reset link is on its way.');
      reqForm.reset();
    });
  }
  if (setForm) {
    const btn = setForm.querySelector('button[type="submit"]');
    setForm.addEventListener('submit', async (e) => {
      e.preventDefault(); hide(alertEl);
      const pw = String(new FormData(setForm).get('password') || '');
      if (pw.length < 8) { show(alertEl, 'error', 'Password must be at least 8 characters.'); return; }
      busy(btn, true, 'Updating...');
      const { error } = await supabase.auth.updateUser({ password: pw });
      busy(btn, false);
      if (error) { show(alertEl, 'error', friendly(error)); return; }
      show(alertEl, 'success', 'Password updated. Taking you to your account...');
      setTimeout(() => { location.href = '/account/'; }, 1200);
    });
  }
}

// ---------- my account ----------
// The plan comes from the server's entitlement (supabase/plans.sql): the plan in effect (a paid plan, an
// Enterprise seat, or Free), its end date, the 30 days to cancel for a refund (from when the account was made;
// there is no trial), and the PCs in use, which can be taken off here.
const STATUS = { active: 'Active', trialing: 'Trial', past_due: 'Payment due', canceled: 'Canceled', expired: 'Expired', paused: 'Paused' };
const fmtDate = (iso) => (iso ? new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '');
function setText(id, v) { const el = document.getElementById(id); if (el) el.textContent = v; }
function showRow(id, on) { [id + '-row', id].forEach((x) => { const el = document.getElementById(x); if (el) el.style.display = on ? '' : 'none'; }); }
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function planLine(e) {
  if (e.plan === 'enterprise' && e.source === 'seat') return `Enterprise${e.org && e.org.name ? ', through ' + e.org.name : ''}`;
  return e.name || 'Free';
}
function drawDevices(e) {
  const d = e.devices || { used: 0, max: 1, list: [] };
  setText('acct-devices', d.max >= 999 ? `${d.used} in use (unlimited)` : `${d.used} of ${d.max} in use`);
  const box = document.getElementById('acct-pcs'); if (!box) return;
  box.innerHTML = (d.list || []).map((x) => `<li><span><b>${esc(x.name || 'A device')}</b><small>${esc([x.version && 'AI Project Hub ' + x.version, x.last && 'last seen ' + fmtDate(x.last)].filter(Boolean).join(', '))}</small></span><button type="button" class="btn btn-ghost btn-small" data-pc="${esc(x.id)}">Remove</button></li>`).join('')
    || '<li class="none">No devices yet. Sign in to the AI Project Hub app and it appears here.</li>';
}
// ---------- billing (Stripe, through the server's billing-checkout and billing-portal functions) ----------
// Prices: the site's _build.py and supabase/functions/_shared/billing.ts in the app repo say the same.
const HOLIDAY_ENDS = Date.parse('2027-02-01T06:00:00Z'); // the end of January 31 in Texas
async function callBilling(name, body = {}) {
  const { data, error } = await supabase.functions.invoke(name, { body });
  if (!error && data && (data.url || data.ok)) return data.url ? { url: data.url } : { data };
  let msg = (data && data.error) || '';
  if (!msg && error && error.context && typeof error.context.json === 'function') {
    try { msg = (await error.context.json()).error || ''; } catch (_e) { /* not JSON */ }
  }
  return { error: msg || "Couldn't reach billing. Try again in a minute." };
}
function drawBilling(ent, acct) {
  const box = document.getElementById('acct-billing'); if (!box) return;
  const buy = document.getElementById('bm-buy'); const manage = document.getElementById('bm-manage');
  const free = !ent || ent.plan === 'free';
  const stripe = acct && acct.payment_provider === 'stripe' && ent && ent.plan === 'pro';
  const holiday = Date.now() < HOLIDAY_ENDS;
  if (free) {
    setText('acct-bill-text', holiday
      ? "You're on Free. Get Pro to save and run bots, add more groups, use Teams, and use up to two devices: $29 for your first year (holiday price through January 31), then $39 a year."
      : "You're on Free. Get Pro to save and run bots, add more groups, use Teams, and use up to two devices: $39 a year.");
  } else if (stripe) {
    setText('acct-bill-text', 'Cancel, change your card, or get receipts.');
  } else {
    setText('acct-bill-text', '');
  }
  buy.style.display = free ? '' : 'none';
  const pick = document.getElementById('acct-buy-addon'); if (pick) pick.style.display = free ? '' : 'none';
  manage.style.display = stripe ? '' : 'none';
  box.style.display = free || stripe ? '' : 'none';
}
async function goBilling(name, btn, label, body) {
  const alertEl = document.getElementById('bm-bill-alert');
  hide(alertEl); busy(btn, true, label);
  const r = await callBilling(name, body);
  if (r.url) { location.href = r.url; return; }
  busy(btn, false); show(alertEl, 'error', r.error);
}

async function initAccount() {
  const root = document.getElementById('bm-account'); if (!root) return;
  const { data: sess } = await supabase.auth.getSession();
  const q0 = new URLSearchParams(location.search);
  if (!sess.session) {
    location.href = q0.get('buy') === 'pro' ? '/account/signup/?plan=pro' : '/account/login/?next=' + encodeURIComponent('/account/' + location.search);
    return;
  }
  const user = sess.session.user;
  const prov = user.app_metadata?.provider || 'email';
  const m = user.user_metadata || {};
  const readAcct = async () => (await supabase.from('accounts')
    .select('full_name, plan_status, created_at, payment_provider, marketing_opt_in').eq('id', user.id).maybeSingle()).data;
  const acct = await readAcct();
  const { data: ent, error } = await supabase.rpc('entitlement', { p_device: '' });
  drawName((acct && acct.full_name) || m.full_name || m.name || m.user_name || '', user.email);
  setText('acct-email', user.email || '');
  setText('acct-provider', prov === 'github' ? 'GitHub' : prov === 'google' ? 'Google' : 'Email and password');
  setText('acct-since', fmtDate((acct && acct.created_at) || user.created_at));
  drawPlan(ent, acct, error);
  drawDownload();
  const q = new URLSearchParams(location.search);
  const buyBtn = document.getElementById('bm-buy');
  const picked = qtyIn(q);
  const buyQty = qtyBox('buy-more'); if (picked) buyQty?.set(picked);
  // Get Pro goes to the Payment step, where the count can still change and a promo code goes in
  buyBtn?.addEventListener('click', () => { location.href = '/account/?buy=pro&devices=' + (buyQty?.get() || INCLUDED); });
  const entitlement = async () => (await supabase.rpc('entitlement', { p_device: '' })).data;
  initAddon(ent, async () => { const again = await entitlement(); if (again) drawDevices(again); return again; });
  const manageBtn = document.getElementById('bm-manage');
  manageBtn?.addEventListener('click', () => goBilling('billing-portal', manageBtn, 'Opening billing...'));
  if (q.get('buy') === 'pro') {
    history.replaceState(null, '', '/account/');
    if (ent && ent.plan === 'free') { chooseDevices(root, picked); return; }
    if (ent && ent.plan !== 'free') show(document.getElementById('bm-bill-alert'), 'info', `You already have ${planLine(ent)}. Nothing more to pay.`);
  }
  document.getElementById('acct-pcs')?.addEventListener('click', async (ev) => {
    const b = ev.target.closest('[data-pc]'); if (!b) return;
    busy(b, true, 'Removing...');
    const { error: e2 } = await supabase.rpc('device_remove', { p_id: b.dataset.pc });
    if (e2) { busy(b, false); return; }
    const { data: again } = await supabase.rpc('entitlement', { p_device: '' });
    if (again) drawDevices(again);
  });
  document.getElementById('bm-signout')?.addEventListener('click', async () => { await supabase.auth.signOut(); location.href = '/'; });
  initProfile(user, acct);
  root.style.display = '';
  document.getElementById('bm-gate')?.remove();
  if (q.get('checkout') === 'done') {
    window.bmTrack?.('checkout_completed', { via: q.get('via') === 'promo' ? 'promo' : 'stripe' });
    history.replaceState(null, '', '/account/');
    if (ent && ent.plan !== 'free') { showPaid(); return; }
    confirmPaid(readAcct);
  }
}

// ---------- the add-on on a Pro account: extra devices (the server's billing-devices function) ----------
// Changing the count asks what it costs; nothing is charged until the button that says the amount is clicked.
const dollars = (cents) => '$' + (cents / 100).toFixed(cents % 100 ? 2 : 0);
const many = (n) => `${n} extra device${n === 1 ? '' : 's'}`;
function initAddon(ent, refresh) {
  const box = document.getElementById('acct-addon'); if (!box) return;
  const d = (ent && ent.devices) || {};
  box.style.display = d.can_add ? '' : 'none';
  if (!d.can_add) return;
  const text = document.getElementById('bm-extra-text'), btn = document.getElementById('bm-extra-apply'), alertEl = document.getElementById('bm-extra-alert');
  const resting = (now) => { text.textContent = now.extra > now.extra_renews ? `${many(now.extra)} work${now.extra === 1 ? 's' : ''} now; your renewal includes ${now.extra_renews}.` : now.extra ? `You have ${many(now.extra)}.` : 'Change the number to see the price.'; };
  resting(d);
  let quote = null, asked = 0, wait = 0, qty = null;
  // a few quick clicks ask for one price; the old pay button goes at once
  const changed = () => { quote = null; asked++; btn.style.display = 'none'; hide(alertEl); text.textContent = 'Working out the price...'; clearTimeout(wait); wait = setTimeout(ask, 450); };
  qty = qtyBox('acct-qty', changed);
  qty.set(INCLUDED + (d.extra_renews || 0));
  const ask = async () => {
    const mine = ++asked; quote = null; btn.style.display = 'none'; hide(alertEl);
    text.textContent = 'Working out the price...';
    const r = await callBilling('billing-devices', { action: 'quote', extra: qty.get() - INCLUDED });
    if (mine !== asked) return;
    if (r.error) { text.textContent = ''; show(alertEl, 'error', r.error); return; }
    const q = r.data; quote = q;
    const renewal = q.canceling ? `Your Pro is set to end on ${fmtDate(q.renews)}, so extra devices end then too.` : `From ${fmtDate(q.renews)}, each renewal adds ${dollars(q.yearly_cents)} a year for ${many(q.target)}.`;
    if (q.charge > 0) {
      text.textContent = `Charged to your card today: ${dollars(q.cents)}, for ${many(q.charge)} over the ${q.months} month${q.months === 1 ? '' : 's'} left in your year. ${renewal}`;
      btn.textContent = `Pay ${dollars(q.cents)} and add`;
    } else if (q.target > q.current) {
      text.textContent = `No charge today: this year already paid for ${q.target === 1 ? 'it' : 'them'}. ${renewal}`;
      btn.textContent = 'Keep on the renewal';
    } else if (q.target < q.current) {
      text.textContent = `No charge and no refund. What you paid for works until ${fmtDate(q.renews)}. After that your account works on ${2 + q.target} devices, and the ones added last wait for room.`;
      btn.textContent = 'Change the renewal';
    } else { text.textContent = 'Nothing to change.'; return; }
    btn.style.display = '';
  };
  btn.onclick = async () => {
    const q = quote; if (!q) return;
    hide(alertEl); busy(btn, true, q.charge > 0 ? 'Paying...' : 'Saving...'); qty.disable(true);
    const r = await callBilling('billing-devices', { action: 'set', extra: q.target, from: q.current, cents: q.cents });
    busy(btn, false); qty.disable(false);
    if (r.error) {
      if (/changed since you looked/i.test(r.error)) await ask();
      show(alertEl, 'error', r.error); return;
    }
    btn.style.display = 'none';
    const now = await refresh();
    if (now && now.devices) resting(now.devices);
    show(alertEl, 'success', q.charge > 0 ? `Added. You paid ${dollars(q.cents)}.` : 'Saved. Your renewal is updated.');
  };
}

// ---------- My account: what a person can change about themselves ----------
// The name and the news setting go through the server's account_update (supabase/profile.sql); the name is also
// kept in the sign-in's own details. A new email or password goes through Supabase's sign-in, which emails a link
// to confirm a new address. Google and GitHub accounts take their email from there, so they have no password here.
function initials(name, email) {
  const w = String(name || '').trim().split(/\s+/).filter(Boolean);
  const s = w.length > 1 ? w[0][0] + w[w.length - 1][0] : (w[0] || email || '?').slice(0, 2);
  return s.toUpperCase();
}
function drawName(name, email) {
  setText('acct-name', name || email);
  setText('pf-name', name || 'Not set');
  setText('acct-avatar', initials(name, email));
}
function toggleForm(form, open) {
  form.hidden = !open;
  if (open) form.querySelector('input')?.focus();
}
function wireForm(btnId, formId) {
  const btn = document.getElementById(btnId), form = document.getElementById(formId);
  if (!btn || !form) return null;
  btn.addEventListener('click', () => toggleForm(form, form.hidden));
  form.querySelector('[data-cancel]')?.addEventListener('click', () => { form.reset(); toggleForm(form, false); });
  return form;
}
async function saveProfile(name, news) {
  const { data, error } = await supabase.rpc('account_update', { p_full_name: name, p_marketing: news });
  if (error) return { error: /account_update|schema cache|not find the function/i.test(error.message) ? "Saving isn't switched on yet. Try again soon." : friendly(error) };
  return { data };
}
function initProfile(user, acct) {
  const prov = user.app_metadata?.provider || 'email';
  const viaEmail = prov === 'email';
  const alertEl = document.getElementById('acct-alert');
  const where = prov === 'github' ? 'GitHub' : 'Google';
  setText('pf-email', user.email || '');
  // the Admin tab shows only for the accounts in the server's admins list (the page itself checks again)
  supabase.rpc('is_admin').then(({ data }) => { if (data === true) document.getElementById('nav-admin')?.removeAttribute('hidden'); });
  // the Enterprise tab shows only for an account with a seat in a company
  supabase.rpc('enterprise_mine').then(({ data }) => { if (data?.length) document.getElementById('nav-enterprise')?.removeAttribute('hidden'); });
  // a company invite waiting for this email
  supabase.rpc('enterprise_invites').then(({ data }) => {
    const box = document.getElementById('acct-invite');
    if (!box || !data?.length) return;
    box.querySelector('span').textContent = data.length === 1 ? `You're invited to ${data[0].name}.` : `You have ${data.length} company invites.`;
    box.hidden = false;
    document.getElementById('nav-enterprise')?.removeAttribute('hidden');
  });
  if (user.new_email) setText('pf-email-hint', `Waiting for you to confirm ${user.new_email}: open the link we sent there.`);

  // name
  const nameForm = wireForm('pf-name-edit', 'pf-name-form');
  document.getElementById('pf-name-edit')?.addEventListener('click', () => { document.getElementById('pf-name-in').value = document.getElementById('pf-name').textContent === 'Not set' ? '' : document.getElementById('pf-name').textContent; });
  nameForm?.addEventListener('submit', async (ev) => {
    ev.preventDefault(); hide(alertEl);
    const name = document.getElementById('pf-name-in').value.trim();
    if (!name) { show(alertEl, 'error', 'Type your name.'); return; }
    const btn = nameForm.querySelector('[type=submit]'); busy(btn, true, 'Saving...');
    const r = await saveProfile(name, null);
    await supabase.auth.updateUser({ data: { full_name: name } });
    busy(btn, false);
    if (r.error) { show(alertEl, 'error', r.error); return; }
    drawName(name, user.email); toggleForm(nameForm, false); show(alertEl, 'success', 'Your name is saved.');
  });

  // email: only for email and password accounts
  const emailBtn = document.getElementById('pf-email-edit');
  if (!viaEmail) { emailBtn?.remove(); setText('pf-email-hint', `Your email comes from your ${where} account.`); }
  const emailForm = viaEmail ? wireForm('pf-email-edit', 'pf-email-form') : null;
  emailForm?.addEventListener('submit', async (ev) => {
    ev.preventDefault(); hide(alertEl);
    const email = document.getElementById('pf-email-in').value.trim();
    if (!/^\S+@\S+\.\S+$/.test(email)) { show(alertEl, 'error', 'Type a full email address.'); return; }
    if (email.toLowerCase() === String(user.email).toLowerCase()) { show(alertEl, 'error', "That's the email you already use."); return; }
    const btn = emailForm.querySelector('[type=submit]'); busy(btn, true, 'Sending...');
    const { error } = await supabase.auth.updateUser({ email }, { emailRedirectTo: `${SITE}/account/?email=changed` });
    busy(btn, false);
    if (error) { show(alertEl, 'error', friendly(error)); return; }
    toggleForm(emailForm, false); emailForm.reset();
    setText('pf-email-hint', `Waiting for you to confirm ${email}: open the link we sent there.`);
    show(alertEl, 'info', `We sent a link to ${email}. Your email changes once you open it. If a message also comes to ${user.email}, confirm it there too.`);
  });
  if (new URLSearchParams(location.search).get('email') === 'changed') {
    history.replaceState(null, '', '/account/');
    show(alertEl, 'success', `Your email is now ${user.email}.`);
  }

  // password
  const pwBtn = document.getElementById('pw-edit');
  if (!viaEmail) { pwBtn?.remove(); setText('pw-val', `None needed: you sign in with ${where}`); }
  else setText('pw-val', 'Set');
  const pwForm = viaEmail ? wireForm('pw-edit', 'pw-form') : null;
  pwForm?.addEventListener('submit', async (ev) => {
    ev.preventDefault(); hide(alertEl);
    const a = document.getElementById('pw-new').value, b = document.getElementById('pw-again').value;
    if (a.length < 8) { show(alertEl, 'error', 'Use at least 8 characters.'); return; }
    if (a !== b) { show(alertEl, 'error', "The two passwords don't match."); return; }
    const btn = pwForm.querySelector('[type=submit]'); busy(btn, true, 'Saving...');
    const { error } = await supabase.auth.updateUser({ password: a });
    busy(btn, false);
    if (error) { show(alertEl, 'error', /reauth|recent/i.test(error.message) ? 'For your safety, log out and back in, then change your password.' : friendly(error)); return; }
    pwForm.reset(); toggleForm(pwForm, false); show(alertEl, 'success', 'Your password is changed. We emailed you to say so.');
  });

  // sign out everywhere
  document.getElementById('bm-signout-all')?.addEventListener('click', async (ev) => {
    busy(ev.currentTarget, true, 'Signing out...');
    await supabase.auth.signOut({ scope: 'global' }); location.href = '/';
  });

  // product news
  const news = document.getElementById('pf-news');
  if (news) {
    news.checked = !!(acct && acct.marketing_opt_in);
    news.addEventListener('change', async () => {
      setText('pf-news-state', 'Saving...');
      const r = await saveProfile(null, news.checked);
      if (r.error) { news.checked = !news.checked; setText('pf-news-state', ''); show(alertEl, 'error', r.error); return; }
      setText('pf-news-state', 'Saved.');
      setTimeout(() => setText('pf-news-state', ''), 2500);
    });
  }

  // deleting: a request to support from our server (request_deletion, the app repo's supabase/notices.sql); the
  // email link stays as the fallback when the server can't be reached
  const del = document.getElementById('pf-delete'), delBox = document.getElementById('pf-del-box'), delAlert = document.getElementById('pf-del-alert');
  if (del) {
    del.href = 'mailto:privacy@vcinnovationsgroup.com?subject=' + encodeURIComponent('Delete my AI Project Hub account') + '&body=' + encodeURIComponent(`Please delete my AI Project Hub account (${user.email}) and everything you keep about me.`);
    del.addEventListener('click', (ev) => { ev.preventDefault(); del.hidden = true; delBox.hidden = false; hide(delAlert); });
    document.getElementById('pf-del-cancel')?.addEventListener('click', () => { delBox.hidden = true; del.hidden = false; });
    document.getElementById('pf-del-send')?.addEventListener('click', async (ev) => {
      const btn = ev.currentTarget;
      busy(btn, true, 'Sending...');
      const { error } = await supabase.rpc('request_deletion', { p_note: document.getElementById('pf-del-note')?.value || '' });
      busy(btn, false);
      if (error) { show(delAlert, 'error', "We couldn't send that just now. Email privacy@vcinnovationsgroup.com and we'll take care of it."); delBox.hidden = true; del.hidden = false; return; }
      supabase.functions.invoke('send-notices', { body: {} }).catch(() => {});
      delBox.hidden = true;
      show(delAlert, 'success', `Request sent. We'll email ${user.email} to confirm, then delete your account within 30 days.`);
    });
  }
}

// ---------- Contact us and the Enterprise form: sent by our server (Edge Function site-contact) to support@ ----------
export async function sendContact(payload) {
  try {
    const { data, error } = await supabase.functions.invoke('site-contact', { body: payload });
    if (!error && data && data.ok) { window.bmTrack?.('contact_sent', { kind: payload && payload.kind }); return { ok: true }; }
    let msg = (data && data.error) || '';
    if (!msg && error && error.context && typeof error.context.json === 'function') {
      try { msg = (await error.context.json()).error || ''; } catch (_e) { /* not JSON */ }
    }
    return { error: msg || "We couldn't send that just now. Please try again, or email support@vcinnovationsgroup.com." };
  } catch (_e) {
    return { error: "We couldn't send that just now. Please try again, or email support@vcinnovationsgroup.com." };
  }
}
window.bmContact = sendContact; // for the Enterprise form (_ent.html), a plain script
const pageOpened = Date.now();
window.bmOpenedAt = pageOpened;

async function initContact() {
  const form = document.getElementById('bm-contact-form'), alertEl = document.getElementById('bm-alert');
  if (!form) return;
  const val = (id) => (document.getElementById(id)?.value || '').trim();
  const topic = new URLSearchParams(location.search).get('topic');
  if (topic === 'billing') document.getElementById('ct-topic').value = 'Billing or my plan';
  if (topic === 'problem') document.getElementById('ct-topic').value = 'A problem with the app';
  const { data } = await supabase.auth.getSession();
  const u = data?.session?.user;
  if (u) {
    if (!val('ct-email')) document.getElementById('ct-email').value = u.email || '';
    if (!val('ct-name')) document.getElementById('ct-name').value = u.user_metadata?.full_name || u.user_metadata?.name || '';
  }
  let from = '';
  try { const r = new URL(document.referrer); if (r.origin === location.origin) from = r.pathname; } catch (_e) { /* none */ }
  form.addEventListener('submit', async (ev) => {
    ev.preventDefault(); hide(alertEl);
    const name = val('ct-name'), email = val('ct-email'), message = val('ct-message');
    if (!name) return show(alertEl, 'error', 'Type your name.');
    if (!/^\S+@\S+\.\S+$/.test(email)) return show(alertEl, 'error', 'Type an email address we can reply to.');
    if (message.length < 2) return show(alertEl, 'error', 'Type your message.');
    const btn = form.querySelector('button[type=submit]');
    busy(btn, true, 'Sending...');
    const r = await sendContact({ kind: 'contact', name, email, topic: val('ct-topic'), message, page: from, website: val('ct-website'), ms: Date.now() - pageOpened });
    busy(btn, false);
    if (r.error) return show(alertEl, 'error', r.error);
    setText('ct-sent-to', email);
    form.hidden = true; document.getElementById('bm-contact-done').hidden = false;
  });
}

// Promo codes are checked and used by the server (supabase/promos.sql, use_promo). Every code there makes Pro free,
// so a used one never goes to Stripe and asks for no card.
const deviceWords = (n) => (n >= 999 ? 'unlimited devices' : `${n} device${n === 1 ? '' : 's'}`);
const lastsWords = (m) => (m ? `for ${m} month${m === 1 ? '' : 's'}` : 'with no end date');
async function callPromo(code, redeem) {
  const { data, error } = await supabase.rpc('use_promo', { p_code: code, p_redeem: redeem });
  if (error || !data) return { error: "We couldn't check that code just now. Try again in a minute." };
  return data.ok ? data : { error: data.error || "That promo code isn't valid." };
}

// The Payment step: how many devices, a promo code if they have one, then checkout (or Pro at once, with a free code).
function chooseDevices(root, count = 0) {
  root.style.display = 'none'; document.getElementById('bm-gate')?.remove();
  const card = document.getElementById('bm-handoff'), choose = document.getElementById('ho-choose');
  drawSteps(2); card.hidden = false; card.classList.add('choosing'); choose.hidden = false;
  setText('ho-title', 'Get Pro');
  setText('ho-text', 'How many devices will you use? Pro includes 2. You can add more any time.');
  const box = qtyBox('ho-qty'); if (count) box.set(count);
  const go = document.getElementById('ho-continue'), input = document.getElementById('ho-code'), apply = document.getElementById('ho-apply');
  const msg = document.getElementById('ho-code-msg'), qtyRow = document.getElementById('ho-qty');
  let applied = null, checking = false;
  const say = (text, kind) => { msg.textContent = text; msg.className = 'code-msg' + (kind ? ' ' + kind : ''); };
  const draw = () => {
    go.textContent = applied ? 'Get Pro for $0' : 'Continue to payment';
    apply.textContent = applied ? 'Remove' : 'Apply';
    input.readOnly = !!applied; qtyRow.hidden = !!applied;
  };
  /** true once the typed code is good */
  const check = async () => {
    const code = input.value.trim();
    if (!code) { say('Type your promo code.', 'bad'); return false; }
    checking = true; apply.disabled = go.disabled = true; say('Checking...');
    const r = await callPromo(code, false);
    checking = false; apply.disabled = go.disabled = false;
    if (r.error) { say(r.error, 'bad'); return false; }
    applied = r; input.value = r.code;
    say(`Applied: Pro for $0 ${lastsWords(r.free_months)}, with ${deviceWords(r.devices)}. No card needed.`, 'good');
    draw(); return true;
  };
  apply.onclick = () => { if (applied) { applied = null; input.value = ''; say(''); draw(); input.focus(); } else if (!checking) check(); };
  input.oninput = () => { if (!applied) say(''); };
  input.onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); if (!applied && !checking) check(); } };
  draw();
  go.onclick = async () => {
    if (checking) return;
    // a code typed but not applied is checked first, so nobody pays by accident while holding a free one
    if (!applied && input.value.trim()) { await check(); return; }
    if (applied) {
      busy(go, true, 'Setting up Pro...');
      const r = await callPromo(applied.code, true);
      if (r.error) { busy(go, false); applied = null; draw(); say(r.error, 'bad'); return; }
      window.bmTrack?.('promo_applied', { code: applied.code });
      location.href = '/account/?checkout=done&via=promo';
      return;
    }
    choose.hidden = true; card.classList.remove('choosing');
    setText('ho-title', 'Taking you to secure checkout');
    setText('ho-text', "Stripe handles your card; we never see it. You come right back here when you're done.");
    handoff(root, box.get() - INCLUDED);
  };
}

// Buying: a card says where they're going (step 2) while checkout opens, instead of the account page flashing by.
async function handoff(root, extra = 0) {
  root.style.display = 'none'; document.getElementById('bm-gate')?.remove();
  const card = document.getElementById('bm-handoff'), alertEl = document.getElementById('ho-alert'), actions = document.getElementById('ho-actions');
  drawSteps(2); card.hidden = false; card.classList.remove('failed'); actions.hidden = true; hide(alertEl);
  window.bmTrack?.('checkout_started', { extra_devices: extra });
  const r = await callBilling('billing-checkout', { extra_devices: extra });
  if (r.url) { location.href = r.url; return; }
  card.classList.add('failed'); setText('ho-title', "Checkout didn't open");
  setText('ho-text', 'Nothing was charged.'); show(alertEl, 'error', r.error); actions.hidden = false;
  document.getElementById('ho-retry').onclick = () => { setText('ho-title', 'Taking you to secure checkout'); setText('ho-text', "Stripe handles your card; we never see it. You come right back here when you're done."); handoff(root, extra); };
}
function canceledNote() {
  if (new URLSearchParams(location.search).get('checkout') !== 'canceled') return;
  history.replaceState(null, '', location.pathname + location.hash);
  const n = document.createElement('div');
  n.className = 'alert show alert-info site-note';
  n.textContent = 'Checkout canceled. Nothing was charged. Get Pro whenever you are ready.';
  (document.querySelector('main') || document.body).prepend(n);
}

// Back from Stripe: the page shows at once, and the plan arrives when Stripe tells the server (usually a few
// seconds). A spinner says so while it looks again, every 2 seconds for up to a minute.
function showPaid() {
  drawSteps(3);
  show(document.getElementById('bm-bill-alert'), 'success', "Thanks! You're on Pro. Download AI Project Hub, open it, and sign in with this account.");
  document.getElementById('acct-billing').style.display = '';
  // the download goes to the top: it's the next thing to do
  const sec = document.getElementById('sec-dl'), top = document.getElementById('acct-top'), dl = document.getElementById('acct-dl');
  if (sec && top) { top.after(sec); dl?.classList.add('just-paid'); }
}
async function confirmPaid(readAcct) {
  const box = document.getElementById('acct-billing');
  const wait = document.createElement('div');
  wait.className = 'confirming';
  wait.innerHTML = '<span class="spin" aria-hidden="true"></span><span><b>Confirming your subscription...</b><small>Your payment went through. Stripe is telling our server; this usually takes a few seconds.</small></span>';
  box.prepend(wait);
  box.style.display = '';
  ['bm-buy', 'bm-manage'].forEach((id) => { const b = document.getElementById(id); if (b) b.style.display = 'none'; });
  setText('acct-bill-text', '');
  for (let i = 0; i < 30; i++) {
    await new Promise((r) => setTimeout(r, 2000));
    const { data: e2 } = await supabase.rpc('entitlement', { p_device: '' });
    if (e2 && e2.plan !== 'free') { wait.remove(); drawPlan(e2, await readAcct()); showPaid(); return; }
  }
  wait.remove();
  show(document.getElementById('bm-bill-alert'), 'info', "Your payment went through, but your plan hasn't shown up yet. Refresh this page in a minute. If it still says Free, email us and we'll sort it out.");
}

function drawPlan(ent, acct, error) {
  if (error || !ent) {
    setText('acct-plan', 'Free'); setText('acct-status', "Couldn't load your plan. Refresh to try again.");
    showRow('acct-renew', false); showRow('acct-refund', false); setText('acct-devices', '');
  } else {
    setText('acct-plan', planLine(ent));
    setText('acct-status', ent.source === 'seat' ? 'Seat from your company' : ent.plan === 'free' ? 'Active' : (acct && STATUS[acct.plan_status]) || 'Active');
    const when = ent.canceling ? ['Ends', ent.ends] : ent.renews ? ['Renews', ent.renews] : ['', ''];
    setText('acct-renew-row', when[0]); setText('acct-renew', fmtDate(when[1])); showRow('acct-renew', !!when[1]);
    const left = ent.refund_until ? Math.max(0, Math.ceil((Date.parse(ent.refund_until) - Date.now()) / 864e5)) : 0;
    setText('acct-refund', left ? `If you cancel by ${fmtDate(ent.refund_until)} (${left} day${left === 1 ? '' : 's'} left)` : `Ended ${fmtDate(ent.refund_until)}`);
    showRow('acct-refund', !!ent.refund_until && !(acct && acct.payment_provider === 'promo'));
    drawDevices(ent);
  }
  drawBilling(error ? null : ent, acct);
}

// ---------- the header's account button, on every page ----------
async function initHeader() {
  const { data } = await supabase.auth.getSession();
  document.querySelectorAll('[data-bm-account]').forEach((a) => {
    if (data.session) { a.textContent = 'My account'; a.setAttribute('href', '/account/'); }
  });
  document.querySelectorAll('[data-bm-signup]').forEach((a) => { if (data.session) a.style.display = 'none'; });
}

function boot() {
  initPasswordToggles();
  initHeader();
  initProviders();
  keepQuery();
  canceledNote();
  const page = document.querySelector('[data-bm-page]')?.getAttribute('data-bm-page');
  if (page === 'signup') initSignup();
  else if (page === 'login') initLogin();
  else if (page === 'reset') initReset();
  else if (page === 'account') initAccount();
  else if (page === 'contact') initContact();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
