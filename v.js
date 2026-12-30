// Visit beacon: one anonymous POST to /hit per browser session.
// Open the site once with ?notrack=1 to stop counting this browser, ?notrack=0 to undo.
(function () {
  try {
    var q = new URLSearchParams(location.search).get('notrack');
    if (q === '1') localStorage.setItem('rls_notrack', '1');
    if (q === '0') localStorage.removeItem('rls_notrack');
    if (localStorage.getItem('rls_notrack') === '1' || navigator.webdriver) return;
    if (sessionStorage.getItem('rls_visit')) return;
    sessionStorage.setItem('rls_visit', '1');
    var tz = '';
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
    var body = JSON.stringify({
      path: location.pathname.slice(0, 120),
      referrer: document.referrer.slice(0, 300),
      language: (navigator.language || '').slice(0, 24),
      timezone: tz.slice(0, 48)
    });
    fetch('/hit', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: body, credentials: 'omit', keepalive: true }).catch(function () {});
  } catch (e) {}
})();
