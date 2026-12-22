(function () {
  var d = document, root = d.documentElement;
  root.classList.add("js");
  try { var q = new URLSearchParams(location.search).get("v"); if (q) sessionStorage.setItem("sv-v", q); var v = sessionStorage.getItem("sv-v"); if (v === "b") root.setAttribute("data-v", "b"); } catch (e) {}

  // sticky header
  var header = d.querySelector(".site-header");
  function onScroll() { header && header.classList.toggle("is-stuck", window.scrollY > 40); }
  onScroll(); window.addEventListener("scroll", onScroll, { passive: true });

  // mobile menu
  var burger = d.querySelector(".burger"), nav = d.getElementById("main-nav");
  function setMenu(open) {
    if (!burger || !nav) return;
    nav.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open ? "true" : "false");
    d.body.style.overflow = open ? "hidden" : "";
  }
  if (burger) burger.addEventListener("click", function () { setMenu(!nav.classList.contains("open")); });
  d.addEventListener("keydown", function (e) { if (e.key === "Escape") { setMenu(false); closeSub(); } });
  nav && nav.addEventListener("click", function (e) { if (e.target.closest("a") && !e.target.closest(".sub-toggle")) setMenu(false); });

  // services submenu
  var sub = d.querySelector(".has-sub"), toggle = d.querySelector(".sub-toggle");
  function closeSub() { if (sub) { sub.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); } }
  if (toggle) toggle.addEventListener("click", function (e) {
    e.stopPropagation();
    var open = !sub.classList.contains("open");
    sub.classList.toggle("open", open); toggle.setAttribute("aria-expanded", open ? "true" : "false");
  });
  d.addEventListener("click", function (e) { if (sub && !sub.contains(e.target)) closeSub(); });

  // cookie notice
  var cookie = d.getElementById("cookie"), ok = d.getElementById("cookie-ok");
  try { if (cookie && !localStorage.getItem("sinver-cookies")) cookie.hidden = false; } catch (e) { if (cookie) cookie.hidden = false; }
  if (ok) ok.addEventListener("click", function () { try { localStorage.setItem("sinver-cookies", "1"); } catch (e) {} cookie.hidden = true; });

  // reveal on scroll
  var items = d.querySelectorAll(".card, .post-card, .row, .steps li, .features li, .intro-l, .intro-r, .contact-card, .form-wrap");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { el.classList.add("reveal"); io.observe(el); });
  }
})();
