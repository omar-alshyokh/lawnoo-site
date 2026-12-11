// Sends the Delete account and Support forms to lawnoo-api (POST /v1/requests).
// On any failure the form shows a mailto link instead, so nobody gets stuck.
(function () {
  var host = location.hostname;
  var API = host === 'lawnoo.com' || host === 'www.lawnoo.com'
    ? 'https://api.lawnoo.com'
    : 'https://dev-api.lawnoo.com';

  function show(box, kind, text) {
    box.className = 'form-msg ' + kind;
    box.innerHTML = text; // Texts come from the page's own data attributes, never from the server.
  }

  document.querySelectorAll('form[data-kind]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = form.dataset;
      var box = form.querySelector('.form-msg');
      var button = form.querySelector('button[type=submit]');
      var email = form.email.value.trim();
      var message = form.message.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { show(box, 'err', d.badEmail); form.email.focus(); return; }
      if (d.kind === 'contact' && !message) { show(box, 'err', d.noMsg); form.message.focus(); return; }

      var body = { kind: d.kind, email: email, language: d.lang, website: form.website.value };
      if (message) body.message = message;
      button.disabled = true;
      fetch(API + '/v1/requests', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      }).then(function (res) {
        if (res.ok) {
          show(box, 'ok', d.ok);
          form.reset();
        } else if (res.status === 429) {
          show(box, 'err', d.busy);
        } else if (res.status === 400) {
          return res.json().then(function (p) {
            show(box, 'err', /email/.test(p.detail || '') ? d.badEmail : d.err);
          }, function () { show(box, 'err', d.err); });
        } else {
          show(box, 'err', d.err);
        }
      }).catch(function () {
        show(box, 'err', d.err);
      }).then(function () {
        button.disabled = false;
      });
    });
  });
})();
