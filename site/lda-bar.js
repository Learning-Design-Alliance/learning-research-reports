/* The theme button in the header shared by the Learning Design Alliance's public sites; see lda_bar.py. The same file in
   learning-research-reports, LearnerSim and learning-wiki. One button steps through system, light and dark, and its icon is
   the setting in use. A page follows the reader's system until they choose; the choice is kept in this browser, per site.
   Load it in <head> so that a stored choice applies before the page is drawn. On the wiki the script tag carries
   data-palette, the way to the site's root: its pages use Material for MkDocs's palette in place of data-theme.
   The second half shows where the reader is on a long page, and its contents. */
(function () {
  var root = document.documentElement, KEY = "lda-theme", MODES = ["system", "light", "dark"];
  var at = document.currentScript && document.currentScript.getAttribute("data-palette"), wiki = at !== null && at !== undefined;
  var system = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : { matches: false };
  if (wiki) KEY = new URL(at || ".", location).pathname + ".__palette";
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* storage blocked: the choice lasts this page only */ } }
  function stored() {
    if (!wiki) return get(KEY) || get("learnersim-theme");
    var c = null;
    try { c = JSON.parse(get(KEY)).color; } catch (e) { /* nothing stored */ }
    if (!c) return "system";
    // Material stored light for every reader before the wiki had a system setting, so only its dark was a choice.
    return (/dark|light/.exec(c.media) || [c.scheme === "slate" ? "dark" : "system"])[0];
  }
  var mode = stored();
  if (MODES.indexOf(mode) < 0) mode = "system";
  function scheme() { return mode === "dark" || (mode === "system" && system.matches) ? "slate" : "default"; }
  function keep() {
    if (wiki) {
      set(KEY, JSON.stringify({ index: MODES.indexOf(mode), color: { media: "(prefers-color-scheme" + (mode === "system" ? "" : ": " + mode) + ")",
        scheme: scheme(), primary: "custom", accent: "custom" } }));
    } else { set(KEY, mode === "system" ? null : mode); set("learnersim-theme", null); }
  }
  function apply() {
    if (!wiki) { if (mode === "system") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", mode); return; }
    var input = document.getElementById("__palette_" + MODES.indexOf(mode));
    if (input) input.click();                                // a page Material's own script runs on
    else if (document.body) document.body.setAttribute("data-md-color-scheme", scheme());
  }
  if (wiki) keep(); else apply();                            // Material reads what is stored when it starts
  function start() {
    var b = document.querySelector(".lda-bar .lda-theme");
    if (!b || b.ready) return;
    b.ready = true;
    function next() { return MODES[(MODES.indexOf(mode) + 1) % 3]; }
    function show() {
      var text = "Theme: " + mode + ". Switch to " + next();
      b.setAttribute("data-mode", mode); b.setAttribute("aria-label", text); b.title = text;
    }
    b.hidden = false; show();
    b.addEventListener("click", function () { mode = next(); apply(); keep(); show(); });
    if (wiki && system.addEventListener) system.addEventListener("change", function () { if (mode === "system") document.body.setAttribute("data-md-color-scheme", scheme()); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();

/* Where you are on a long page. Once the title has scrolled away, a slim bar under the header names the page and the section
   being read ("Worked Examples > Compared with > Fading the steps"); selecting it opens the page's contents. It is built from the
   page's own headings, so a page needs nothing added, and a page with fewer than three sections gets no bar. */
(function () {
  function start() {
    var head = document.querySelector("header.lda-bar"), area = document.querySelector("main") || document.querySelector("article");
    if (!head || !area || document.querySelector(".lda-here")) return;
    var site = (/is-\w+/.exec(head.className) || [""])[0], stale = true, title = null, list = [], now = -1, asked = false, chosen = null;
    var bar = document.createElement("nav");
    bar.className = "lda-here " + site; bar.hidden = true; bar.setAttribute("aria-label", "On this page");
    bar.innerHTML = '<button type="button" aria-expanded="false" aria-controls="lda-contents"><span class="page"></span><span class="part"></span>' +
      '<span class="sub"></span><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 9l6 6 6-6"/></svg></button>' +
      '<div id="lda-contents" hidden><ul></ul></div>';
    document.body.appendChild(bar);
    var button = bar.firstChild, panel = bar.lastChild, items = panel.firstChild, spans = button.querySelectorAll("span");
    function words(h) {                                      // a heading's text without the permalink a site hangs on it
      var c = h.cloneNode(true);
      c.querySelectorAll(".headerlink,.anchor,[aria-hidden=true],button,style,script").forEach(function (x) { x.remove(); });
      return c.textContent.replace(/\s+/g, " ").replace(/^ ?[\u00b6#] | ?[\u00b6#] ?$/g, "").trim();
    }
    function read() {
      stale = false; now = -1;
      title = area.querySelector("h1") || document.querySelector("h1");
      list = [].filter.call(area.querySelectorAll("h2,h3"), function (h) {
        return h.getClientRects().length && !h.closest("nav,aside,footer,dialog,[role=dialog]") && words(h);
      });
      items.textContent = "";
      [title].concat(list).forEach(function (h, i) {
        if (!h) return;
        var li = document.createElement("li"), a = document.createElement("a");
        if (i && !h.id) {
          var base = words(h).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "section", id = base, n = 2;
          while (document.getElementById(id)) id = base + "-" + n++;
          h.id = id;
        }
        a.href = i ? "#" + encodeURIComponent(h.id) : "#"; a.textContent = i ? words(h) : "Top of the page";
        li.className = i ? h.localName : "top"; li.appendChild(a); items.appendChild(li);
        a.addEventListener("click", function (e) {
          if (e.metaKey || e.ctrlKey || e.shiftKey) return;
          e.preventDefault(); shut(); go(i ? h : null);
        });
      });
    }
    function edge() { return Math.max(0, head.getBoundingClientRect().bottom); }
    function go(h) {
      function jump() { window.scrollTo(0, h ? h.getBoundingClientRect().top + window.pageYOffset - edge() - 52 : 0); }
      // At once, not smoothly: on a page fifty screens long the scroll is the wait. Again a moment later, because a long
      // page lays out what it skipped only when it gets there, and the section moves.
      history.pushState(null, "", h ? "#" + encodeURIComponent(h.id) : location.pathname + location.search);
      jump(); setTimeout(function () { jump(); chosen = h; ask(); }, 120);
      if (h) { if (!h.hasAttribute("tabindex")) h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    }
    function draw() {
      asked = false;
      if (stale) read();
      var top = edge(), on = list.length > 2 && (title ? title.getBoundingClientRect().bottom < top : window.pageYOffset > 200);
      bar.style.top = top + "px";
      if (bar.hidden === on) { bar.hidden = !on; if (!on) shut(); }
      if (!on) return;
      var at = -1;
      for (var i = 0; i < list.length && list[i].getBoundingClientRect().top < top + 38 + 30; i++) at = i;
      // The last sections of a page cannot reach the top. At the end of the page, name the one asked for, or the last in view.
      if (window.innerHeight + window.pageYOffset >= document.documentElement.scrollHeight - 2) {
        i = list.indexOf(chosen); at = i > at ? i : list.length - 1;
      } else if (chosen && list[at] !== chosen) chosen = null;
      if (at === now) return;
      now = at;
      var h = list[at], up = null;
      if (h && h.localName === "h3") for (i = at; i >= 0 && !up; i--) if (list[i].localName === "h2") up = list[i];
      spans[0].textContent = title ? words(title) : document.title;
      spans[1].textContent = h ? words(up || h) : ""; spans[2].textContent = up ? words(h) : "";
      items.querySelectorAll("[aria-current]").forEach(function (x) { x.removeAttribute("aria-current"); });
      var link = items.children[at + (title ? 1 : 0)];
      if (h && link) link.firstChild.setAttribute("aria-current", "true");
    }
    function ask() { if (!asked) { asked = true; requestAnimationFrame(draw); } }
    function shut(back) { if (panel.hidden) return; panel.hidden = true; button.setAttribute("aria-expanded", "false"); if (back) button.focus(); }
    button.addEventListener("click", function () {
      if (!panel.hidden) return shut();
      if (stale) { read(); draw(); }
      panel.hidden = false; button.setAttribute("aria-expanded", "true");
      var c = items.querySelector("[aria-current]");
      if (c) panel.scrollTop = c.offsetTop - panel.clientHeight / 2;
    });
    document.addEventListener("click", function (e) { if (!bar.contains(e.target)) shut(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") shut(true); });
    bar.addEventListener("focusout", function (e) { if (e.relatedTarget && !bar.contains(e.relatedTarget)) shut(); });
    window.addEventListener("scroll", ask, { passive: true }); window.addEventListener("resize", ask);
    // Some pages draw their article after loading, or swap it for another.
    if (window.MutationObserver) new MutationObserver(function () { stale = true; ask(); }).observe(area, { childList: true, subtree: true });
    ask();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
