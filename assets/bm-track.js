// Website tracking for getaiprojecthub.com: PostHog (project "AI Project Hub") for our own numbers, and optional ad
// pixels for retargeting (Meta, Reddit, Google Ads, LinkedIn) that load ONLY when their id is set in
// bm-config.js (window.BM_ADS). The PostHog key is public and write-only, safe in a public repo.
//
// Nothing is sent from /admin pages, from a browser marked internal (?bm_internal=1 marks it, ?bm_internal=0 clears
// it; a browser signed in to one of our own accounts is marked automatically), or when the browser says Do Not Track
// or Global Privacy Control, or the visitor chose "Do not share" (localStorage bm_ad_optout = 1: stops the ad pixels).
//
// What is recorded (no typing, no form contents, no emails):
//   $pageview (with utm_* and click ids: gclid, fbclid, rdt_cid, msclkid, li_fat_id, which PostHog adds itself),
//   cta_click (every button or link: its words, where it goes, the section it is in, its kind), scroll_depth
//   (25/50/75/100 percent once per page), and named events other scripts send with window.bmTrack(name, props):
//   oauth_started, signup_submitted, login_completed, checkout_started, promo_applied, checkout_completed,
//   download_click, contact_sent. First-touch source (first_*) is kept on the visitor, and a visitor who signs up is
//   linked to the account's id (never the email), so a purchase can be traced back to its first source.
window.bmTrack = function () {};   // replaced below when tracking is on
(function () {
  var internal = false;
  try {
    var f = new URLSearchParams(location.search).get('bm_internal');
    if (f === '1') localStorage.setItem('bm_internal', '1');
    if (f === '0') localStorage.removeItem('bm_internal');
    internal = localStorage.getItem('bm_internal') === '1';
  } catch (e) { /* storage blocked: count the visit */ }
  // A browser signed in to one of our own accounts is marked internal for good (also vinnyfratto+anything and cctx01+anything).
  var OURS = /^(vinnyfratto(\+[^@]*)?|cctx01(\+[^@]*)?|vinny\.upsidedownshirts|vinny\.geekhousecoffee)@gmail\.com$/i;
  var userId = '';
  try {
    for (var i = 0; i < localStorage.length; i++) {
      var k = localStorage.key(i);
      if (/^sb-.*-auth-token$/.test(k)) {
        var u = JSON.parse(localStorage.getItem(k) || '{}');
        var em = (u.user && u.user.email) || '';
        userId = (u.user && u.user.id) || userId;
        if (OURS.test(em)) { localStorage.setItem('bm_internal', '1'); internal = true; }
      }
    }
  } catch (e) { /* unreadable: count the visit */ }
  if (/^\/admin/.test(location.pathname) || internal) return;
  if (navigator.doNotTrack === '1' || navigator.globalPrivacyControl === true) return;
  !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="init capture register register_once register_for_session unregister unregister_for_session getFeatureFlag getFeatureFlagPayload isFeatureEnabled reloadFeatureFlags updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures on onFeatureFlags onSessionId getSurveys getActiveMatchingSurveys renderSurvey canRenderSurvey identify setPersonProperties group resetGroups setPersonPropertiesForFlags resetPersonPropertiesForFlags setGroupPropertiesForFlags resetGroupPropertiesForFlags reset get_distinct_id getGroups get_session_id get_session_replay_url alias set_config startSessionRecording stopSessionRecording sessionRecordingStarted captureException loadToolbar get_property getSessionProperty createPersonProfile opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing clear_opt_in_out_capturing debug".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
  posthog.init('phc_sgC6Jn7aHcVY9VLprHh3tnaypV7TXrEpEZRK44MVGBKr', {
    api_host: 'https://us.i.posthog.com',
    person_profiles: 'identified_only',
    autocapture: false,            // our own cta_click below says more than raw autocapture, and captures no typing
    capture_pageleave: true,
    disable_session_recording: true,
  });
  posthog.register({ platform: 'website', surface: 'getaiprojecthub_web' });

  // ---- where this visitor first came from (kept on the visitor; PostHog also puts utm_* on each page view) ----
  var q = new URLSearchParams(location.search), first = {};
  ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid', 'rdt_cid', 'msclkid', 'li_fat_id'].forEach(function (n) {
    if (q.get(n)) first['first_' + n] = q.get(n);
  });
  first.first_referrer = document.referrer ? new URL(document.referrer).hostname : '(direct)';
  first.first_landing = location.pathname;
  posthog.register_once(first);
  // a visitor who already has an account is linked to it by id (never email)
  if (userId) posthog.identify(userId);

  // ---- ad pixels (retargeting): each loads only if its id is set in bm-config.js and the visitor hasn't opted out ----
  var ADS = window.BM_ADS || {}, adsOff = false;
  try { adsOff = localStorage.getItem('bm_ad_optout') === '1'; } catch (e) { /* ignore */ }
  var pix = { meta: false, reddit: false, google: false, linkedin: false };
  if (!adsOff) {
    if (ADS.meta) {
      !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
      fbq('init', ADS.meta); fbq('track', 'PageView'); pix.meta = true;
    }
    if (ADS.reddit) {
      !function(w,d){if(!w.rdt){var p=w.rdt=function(){p.sendEvent?p.sendEvent.apply(p,arguments):p.callQueue.push(arguments)};p.callQueue=[];var t=d.createElement('script');t.src='https://www.redditstatic.com/ads/pixel.js';t.async=!0;var s=d.getElementsByTagName('script')[0];s.parentNode.insertBefore(t,s)}}(window,document);
      rdt('init', ADS.reddit); rdt('track', 'PageVisit'); pix.reddit = true;
    }
    if (ADS.google) {
      var g = document.createElement('script'); g.async = true; g.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ADS.google);
      document.head.appendChild(g);
      window.dataLayer = window.dataLayer || []; window.gtag = function () { dataLayer.push(arguments); };
      gtag('js', new Date()); gtag('config', ADS.google); pix.google = true;
    }
    if (ADS.linkedin) {
      window._linkedin_data_partner_ids = (window._linkedin_data_partner_ids || []).concat([ADS.linkedin]);
      var l = document.createElement('script'); l.async = true; l.src = 'https://snap.licdn.com/li.lms-analytics/insight.min.js';
      document.head.appendChild(l); pix.linkedin = true;
    }
  }
  // our event names -> each ad network's standard names
  function toAds(name, props) {
    try {
      if (pix.meta) {
        var m = { signup_submitted: 'CompleteRegistration', checkout_started: 'InitiateCheckout', download_click: 'Lead', pricing_view: 'ViewContent' }[name];
        if (m) fbq('track', m);
        if (name === 'checkout_completed') fbq('track', 'Purchase', { value: props.via === 'promo' ? 0 : 39, currency: 'USD' });
      }
      if (pix.reddit) {
        var r = { signup_submitted: 'SignUp', checkout_started: 'AddToCart', download_click: 'Lead', pricing_view: 'ViewContent' }[name];
        if (r) rdt('track', r);
        if (name === 'checkout_completed') rdt('track', 'Purchase', { value: props.via === 'promo' ? 0 : 39, currency: 'USD', itemCount: 1 });
      }
      if (pix.google) {
        var gg = { signup_submitted: 'sign_up', checkout_started: 'begin_checkout', download_click: 'generate_lead', pricing_view: 'view_item' }[name];
        if (gg) gtag('event', gg);
        var L = ADS.googleLabels || {}, base = ADS.google + '/';
        if (name === 'signup_submitted' && L.signup) gtag('event', 'conversion', { send_to: base + L.signup });
        if ((name === 'download_click' || name === 'contact_sent') && L.lead) gtag('event', 'conversion', { send_to: base + L.lead });
        if (name === 'checkout_completed') {
          gtag('event', 'purchase', { value: props.via === 'promo' ? 0 : 39, currency: 'USD' });
          if (L.purchase && props.via !== 'promo') gtag('event', 'conversion', { send_to: base + L.purchase, value: 39, currency: 'USD' });
        }
      }
    } catch (e) { /* an ad pixel never breaks the site */ }
  }

  // ---- the one call other scripts use ----
  window.bmTrack = function (name, props) {
    props = props || {};
    try { posthog.capture(name, props); } catch (e) { /* ignore */ }
    toAds(name, props);
  };
  if (location.pathname.indexOf('/pricing') === 0) window.bmTrack('pricing_view', {});

  // ---- every button and link click ----
  function words(el) { return (el.getAttribute('data-track') || el.getAttribute('aria-label') || el.textContent || el.value || '').replace(/\s+/g, ' ').trim().slice(0, 80); }
  function kindOf(href, el) {
    if (/\/account\/signup/.test(href)) return 'signup';
    if (/\/account\/login/.test(href)) return 'login';
    if (/\/account\/?(\?|$)/.test(href)) return 'account';
    if (/\/pricing/.test(href)) return 'pricing';
    if (/\/contact/.test(href)) return 'contact';
    if (/mailto:/.test(href)) return 'email';
    if (/github\.com\/.*releases|\.exe|\.dmg|ai-project-hub-downloads/i.test(href) || /^dl-/.test(el.id || '') || el.hasAttribute('data-dl-os')) return 'download';
    if (/^https?:/.test(href) && href.indexOf(location.host) < 0) return 'outbound';
    return 'other';
  }
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('a, button, [role="button"], summary');
    if (!el) return;
    var href = el.getAttribute('href') || '';
    var sec = el.closest('section, header, footer, nav, [id]');
    var heading = sec && sec.querySelector && sec.querySelector('h1, h2, h3');
    var props = {
      label: words(el), kind: kindOf(href, el), href: href.slice(0, 200), element_id: el.id || '',
      section: (sec && (sec.id || sec.tagName.toLowerCase())) || '', section_title: heading ? heading.textContent.replace(/\s+/g, ' ').trim().slice(0, 60) : '',
      plan: (href.match(/[?&]plan=([a-z]+)/) || [])[1] || '',
    };
    if (!props.label && !props.href) return;
    posthog.capture('cta_click', props);
    if (props.kind === 'download') {
      toAds('download_click', props);
      // tell the server (it emails the owner): a count of one click, no personal details
      try {
        var os = el.getAttribute('data-dl-os') || (/\.dmg|dl-mac/i.test(href + ' ' + (el.id || '')) ? 'mac' : /\.exe|dl-win/i.test(href + ' ' + (el.id || '')) ? 'windows' : '');
        if (os && window.BM_SUPABASE) fetch(window.BM_SUPABASE.url + '/functions/v1/site-download', { method: 'POST', keepalive: true,
          headers: { 'Content-Type': 'application/json', apikey: window.BM_SUPABASE.key }, body: JSON.stringify({ os: os, page: location.pathname }) }).catch(function () {});
      } catch (e) { /* never block a download */ }
    }
  }, true);

  // ---- how far down a page they read ----
  var depth = {};
  addEventListener('scroll', function () {
    var h = document.documentElement, total = h.scrollHeight - innerHeight;
    if (total <= 0) return;
    var pct = Math.round((100 * (scrollY || h.scrollTop)) / total);
    [25, 50, 75, 100].forEach(function (m) {
      if (pct >= m && !depth[m]) { depth[m] = 1; posthog.capture('scroll_depth', { percent: m }); }
    });
  }, { passive: true });
})();
