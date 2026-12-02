// Website traffic for getaiprojecthub.com, counted by PostHog (project "AI Project Hub"). The key below is PostHog's
// public, write-only project key, safe in a public repo. Nothing is sent from /admin pages, from a browser marked
// internal (?bm_internal=1 marks it, ?bm_internal=0 clears it; a browser signed in to one of our own accounts is marked
// automatically), or when the
// browser says Do Not Track or Global Privacy Control.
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
  try {
    for (var i = 0; i < localStorage.length; i++) {
      var k = localStorage.key(i);
      if (/^sb-.*-auth-token$/.test(k)) {
        var u = JSON.parse(localStorage.getItem(k) || '{}');
        var em = (u.user && u.user.email) || '';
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
    autocapture: false,            // page views only: no clicks, no typing
    disable_session_recording: true,
  });
  posthog.register({ platform: 'website', surface: 'getaiprojecthub_web' });
})();
