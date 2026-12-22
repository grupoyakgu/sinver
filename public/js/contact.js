(function () {
  var form = document.getElementById("contact-form");
  if (!form) return;
  var t = JSON.parse(form.getAttribute("data-i18n"));
  var err = form.querySelector(".form-error"), btn = form.querySelector("button[type=submit]");
  var CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.500 4.500L19 7.500"/></svg>';
  var CROSS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 6l12 12M18 6L6 18"/></svg>';

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function result(ok) {
    var wrap = document.getElementById("form-wrap");
    wrap.innerHTML = '<div class="form-result ' + (ok ? "is-ok" : "is-error") + '" role="status"><div class="mark">' + (ok ? CHECK : CROSS) + "</div><h2>" +
      esc(ok ? t.ok_title : t.err_title) + "</h2><p>" + esc(ok ? t.ok_text : t.err_text) + '</p><button type="button" class="btn btn-orange" id="again">' +
      esc(ok ? t.ok_again : t.send) + "</button></div>";
    wrap.querySelector("#again").addEventListener("click", function () { location.reload(); });
    wrap.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    err.hidden = true;
    if (!form.checkValidity()) { err.textContent = t.required; err.hidden = false; form.reportValidity && form.reportValidity(); return; }
    btn.disabled = true; var label = btn.textContent; btn.textContent = t.sending;
    var data = {};
    new FormData(form).forEach(function (v, k) { data[k] = v; });
    fetch(form.action, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.ok; }); })
      .then(function (ok) { result(!!ok); })
      .catch(function () { result(false); })
      .finally(function () { btn.disabled = false; btn.textContent = label; });
  });
})();
