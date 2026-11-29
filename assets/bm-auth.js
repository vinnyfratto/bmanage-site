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
// there by the app's `npm run publish-downloads`. These "latest" links always point at the newest release.
const DL_REPO = 'vinnyfratto/ai-project-hub-downloads';
const DL = {
  win: { name: 'Windows', file: 'AI-Project-Hub-Setup.exe', note: '<b>First time?</b> Windows may say it protected your PC (the installer isn\'t signed yet): click <b>More info</b>, then <b>Run anyway</b>. It installs for you only and opens by itself.' },
  mac: { name: 'Mac', file: 'AI-Project-Hub.dmg', note: '<b>First time?</b> Open the download, drag AI Project Hub to Applications, and open it. If macOS says it can\'t check the app, go to System Settings, Privacy &amp; Security, and click <b>Open Anyway</b>. One app for Apple silicon and Intel Macs.' },
};
const dlUrl = (k) => `https://github.com/${DL_REPO}/releases/latest/download/${DL[k].file}`;
/** this computer: 'mac', 'win', or '' (a phone, a tablet, Linux) */
function thisOs() {
  const p = ((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '') + ' ' + navigator.userAgent;
  if (/iPhone|iPad|iPod|Android/i.test(p)) return '';
  if (/Mac/i.test(p)) return 'mac';
  if (/Win/i.test(p)) return 'win';
  return '';
}
function drawDownload() {
  const main = document.getElementById('dl-main'); if (!main) return;
  const os = thisOs(), first = os || 'win', other = first === 'win' ? 'mac' : 'win';
  main.href = dlUrl(first);
  main.textContent = `Download for ${DL[first].name}`;
  document.getElementById('dl-other').innerHTML = os
    ? `On a ${DL[other].name === 'Mac' ? 'Mac' : 'Windows PC'}? <a href="${dlUrl(other)}">Download for ${DL[other].name}</a>`
    : `AI Project Hub runs on Windows and Mac computers. <a href="${dlUrl('mac')}">Download for Mac</a>`;
  document.getElementById('dl-note').innerHTML = DL[first].note + ' Then sign in with this account.';
  // the version and size, when GitHub says (a link works without it)
  fetch(`https://api.github.com/repos/${DL_REPO}/releases/latest`).then((r) => (r.ok ? r.json() : null)).then((rel) => {
    if (!rel) return;
    const a = (rel.assets || []).find((x) => x.name === DL[first].file);
    const v = String(rel.tag_name || '').replace(/^v/, '');
    setText('dl-meta', [v && `Version ${v}`, a && `${Math.round(a.size / 1e6)} MB`, rel.published_at && `released ${fmtDate(rel.published_at)}`].filter(Boolean).join(' · '));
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
// a same-site place to go after signing in (?next=/path), never another site
function nextTarget(fallback) {
  try {
    const q = new URLSearchParams(location.search), n = q.get('next');
    if (n && n[0] === '/' && n[1] !== '/') return n;
    if (q.get('plan') === 'pro') return '/account/?buy=pro';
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
  const next = nextTarget('/account/');
  supabase.auth.getSession().then(({ data }) => { if (data.session) location.href = next; });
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
    const { data, error } = await supabase.auth.signUp({
      email, password,
      options: {
        emailRedirectTo: SITE + next,
        data: { first_name: first, last_name: rest.join(' '), full_name: name, signup_source: 'web', marketing_opt_in: fd.get('marketing_opt_in') === 'on', terms_accepted: true },
      },
    });
    busy(btn, false);
    if (error) { show(alertEl, 'error', friendly(error)); return; }
    if (data.session) { location.href = next; return; }
    showInbox(email);
  });
  document.getElementById('su-resend')?.addEventListener('click', async (ev) => {
    const b = ev.currentTarget; busy(b, true, 'Sending...');
    const { error } = await supabase.auth.resend({ type: 'signup', email: sentTo, options: { emailRedirectTo: SITE + next } });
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
  supabase.auth.getSession().then(({ data }) => { if (data.session) location.href = nextTarget('/account/'); });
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
// The plan comes from the server's bm_entitlement (supabase/plans.sql): the plan in effect (a paid plan, an
// Enterprise seat, or Free), its end date, the 30 days to cancel for a full refund (from when the account was made;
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
  setText('acct-devices', `${d.used} of ${d.max} in use`);
  const box = document.getElementById('acct-pcs'); if (!box) return;
  box.innerHTML = (d.list || []).map((x) => `<li><span><b>${esc(x.name || 'A PC')}</b><small>${esc([x.version && 'AI Project Hub ' + x.version, x.last && 'last seen ' + fmtDate(x.last)].filter(Boolean).join(', '))}</small></span><button type="button" class="btn btn-ghost btn-small" data-pc="${esc(x.id)}">Remove</button></li>`).join('')
    || '<li class="none">No PCs yet. Sign in to the AI Project Hub app and it appears here.</li>';
}
// ---------- billing (Stripe, through the server's billing-checkout and billing-portal functions) ----------
// Prices: the site's _build.py and supabase/functions/_shared/billing.ts in the app repo say the same.
const HOLIDAY_ENDS = Date.parse('2027-02-01T06:00:00Z'); // the end of January 31 in Texas
async function callBilling(name) {
  const { data, error } = await supabase.functions.invoke(name, { body: {} });
  if (!error && data && data.url) return { url: data.url };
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
      ? 'Get Pro for $29 for your first year (holiday price through January 31), then $39 a year. Every tool, on your main PC and a remote one.'
      : 'Get Pro for $39 a year. Every tool, on your main PC and a remote one.');
  } else if (stripe) {
    setText('acct-bill-text', 'Cancel, change your card, or get receipts.');
  } else {
    setText('acct-bill-text', '');
  }
  buy.style.display = free ? '' : 'none';
  manage.style.display = stripe ? '' : 'none';
  box.style.display = free || stripe ? '' : 'none';
}
async function goBilling(name, btn, label) {
  const alertEl = document.getElementById('bm-bill-alert');
  hide(alertEl); busy(btn, true, label);
  const r = await callBilling(name);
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
  const readAcct = async () => (await supabase.from('bm_users')
    .select('full_name, plan_status, created_at, payment_provider').eq('id', user.id).maybeSingle()).data;
  const acct = await readAcct();
  const { data: ent, error } = await supabase.rpc('bm_entitlement', { p_device: '' });
  setText('acct-name', (acct && acct.full_name) || m.full_name || m.name || m.user_name || user.email);
  setText('acct-email', user.email || '');
  setText('acct-provider', prov === 'github' ? 'GitHub' : prov === 'google' ? 'Google' : 'Email and password');
  setText('acct-since', fmtDate((acct && acct.created_at) || user.created_at));
  drawPlan(ent, acct, error);
  drawDownload();
  const q = new URLSearchParams(location.search);
  const buyBtn = document.getElementById('bm-buy');
  buyBtn?.addEventListener('click', () => goBilling('billing-checkout', buyBtn, 'Opening checkout...'));
  const manageBtn = document.getElementById('bm-manage');
  manageBtn?.addEventListener('click', () => goBilling('billing-portal', manageBtn, 'Opening billing...'));
  if (q.get('buy') === 'pro') {
    history.replaceState(null, '', '/account/');
    if (ent && ent.plan === 'free') { handoff(root); return; }
    if (ent && ent.plan !== 'free') show(document.getElementById('bm-bill-alert'), 'info', `You already have ${planLine(ent)}. Nothing more to pay.`);
  }
  document.getElementById('acct-pcs')?.addEventListener('click', async (ev) => {
    const b = ev.target.closest('[data-pc]'); if (!b) return;
    busy(b, true, 'Removing...');
    const { error: e2 } = await supabase.rpc('bm_device_remove', { p_id: b.dataset.pc });
    if (e2) { busy(b, false); return; }
    const { data: again } = await supabase.rpc('bm_entitlement', { p_device: '' });
    if (again) drawDevices(again);
  });
  document.getElementById('bm-signout')?.addEventListener('click', async () => { await supabase.auth.signOut(); location.href = '/'; });
  root.style.display = '';
  document.getElementById('bm-gate')?.remove();
  if (q.get('checkout') === 'done') {
    history.replaceState(null, '', '/account/');
    if (ent && ent.plan !== 'free') { showPaid(); return; }
    confirmPaid(readAcct);
  }
}

// Buying: a card says where they're going (step 2) while checkout opens, instead of the account page flashing by.
async function handoff(root) {
  root.style.display = 'none'; document.getElementById('bm-gate')?.remove();
  const card = document.getElementById('bm-handoff'), alertEl = document.getElementById('ho-alert'), actions = document.getElementById('ho-actions');
  drawSteps(2); card.hidden = false; card.classList.remove('failed'); actions.hidden = true; hide(alertEl);
  const r = await callBilling('billing-checkout');
  if (r.url) { location.href = r.url; return; }
  card.classList.add('failed'); setText('ho-title', "Checkout didn't open");
  setText('ho-text', 'Nothing was charged.'); show(alertEl, 'error', r.error); actions.hidden = false;
  document.getElementById('ho-retry').onclick = () => { setText('ho-title', 'Taking you to secure checkout'); setText('ho-text', "Stripe handles your card; we never see it. You come right back here when you're done."); handoff(root); };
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
  const dl = document.getElementById('acct-dl'), head = document.getElementById('dl'), email = document.getElementById('acct-email');
  if (dl && head && email) { email.after(head, dl); head.classList.add('paid-head'); dl.classList.add('just-paid'); }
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
    const { data: e2 } = await supabase.rpc('bm_entitlement', { p_device: '' });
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
    showRow('acct-refund', !!ent.refund_until);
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
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
