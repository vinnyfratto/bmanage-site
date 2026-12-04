/* Download free (Vinny, Dec 3: "make sure it just downloads the install file").
 * Every <a data-dl> on the site downloads the newest installer for this computer straight from the public
 * GitHub release (vinnyfratto/ai-project-hub-downloads, put there by the app's `npm run publish-downloads`).
 * GitHub's asset links answer with "attachment", so the browser saves the file and stays on the page.
 * A phone or Linux can't run it: those buttons go to sign-up instead, and the account page offers the download later.
 * <span data-dl-label> inside a button gets "Download free for Windows" / "for Mac" (just "Download free" with data-dl-short, the header's).
 * bm-track.js sees data-dl and data-dl-os, so each click counts as a download (PostHog, ads, site-download). */
(function () {
  var REPO = 'vinnyfratto/ai-project-hub-downloads';
  var PAGE = 'https://github.com/' + REPO + '/releases/latest';
  var MATCH = { win: /^AI-Project-Hub-Setup(-[\d.]+)?\.exe$/, mac: /^AI-Project-Hub(-[\d.]+)?\.dmg$/ };
  var NAME = { win: 'Windows', mac: 'Mac' };
  var NOTE = {
    win: '<b>Downloading AI Project Hub.</b> Open the file when it finishes. If Windows says it protected your PC, click <b>More info</b>, then <b>Run anyway</b>. Then sign in or make your free account in the app.',
    mac: '<b>Downloading AI Project Hub.</b> Open the file, drag AI Project Hub to Applications, and open it. Then sign in or make your free account in the app.',
  };

  function thisOs() {
    var p = ((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '') + ' ' + navigator.userAgent;
    if (/iPhone|iPad|iPod|Android/i.test(p)) return '';
    if (/Mac/i.test(p) && !(navigator.maxTouchPoints > 1)) return 'mac'; // an iPad asking for the desktop site says Mac
    if (/Win/i.test(p)) return 'win';
    return '';
  }
  var os = thisOs();
  var file = null, asked = null;

  function latest() {
    if (!asked) asked = fetch('https://api.github.com/repos/' + REPO + '/releases/latest')
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (rel) {
        var a = rel && (rel.assets || []).filter(function (x) { return MATCH[os].test(x.name); })[0];
        file = a ? a.browser_download_url : null;
        return file;
      })
      .catch(function () { return null; });
    return asked;
  }

  function toast(html) {
    var t = document.getElementById('dl-toast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'dl-toast';
      t.setAttribute('role', 'status');
      t.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:300;max-width:min(560px,calc(100% - 32px));'
        + 'background:#0C1930;color:#fff;border-radius:8px;padding:16px 44px 16px 18px;font-size:15px;line-height:1.5;box-shadow:0 12px 34px rgba(2,11,26,.4)';
      document.body.appendChild(t);
    }
    t.innerHTML = html + '<button type="button" aria-label="Close" style="position:absolute;right:10px;top:8px;background:none;border:0;color:#fff;font-size:22px;cursor:pointer;line-height:1">&times;</button>';
    t.querySelector('button').onclick = function () { t.remove(); };
  }

  function wire() {
    var links = document.querySelectorAll('a[data-dl]');
    if (!links.length) return;
    links.forEach(function (a) {
      var label = a.querySelector('[data-dl-label]');
      if (!os) { // a phone, a tablet, Linux: make the free account now, download on the computer later
        a.href = '/account/signup/';
        a.removeAttribute('data-dl');
        if (label) label.textContent = 'Get it free';
        return;
      }
      a.href = PAGE;
      a.setAttribute('data-dl-os', os === 'mac' ? 'mac' : 'windows');
      if (label) label.textContent = a.hasAttribute('data-dl-short') ? 'Download free' : 'Download free for ' + NAME[os]; // the header keeps it short
      a.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        toast(NOTE[os]);
        latest().then(function (url) { window.location.href = url || PAGE; });
      });
    });
    latest().then(function (url) { if (url) links.forEach(function (a) { if (a.hasAttribute('data-dl')) a.href = url; }); });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire); else wire();
})();
