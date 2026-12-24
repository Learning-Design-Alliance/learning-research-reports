/* The theme button in the header shared by the Learning Design Alliance's public sites; see lda_bar.py. The same file in
   learning-research-reports, LearnerSim and learning-wiki. One button steps through system, light and dark, and its icon is
   the setting in use. A page follows the reader's system until they choose; the choice is kept in this browser, per site.
   Load it in <head> so that a stored choice applies before the page is drawn. On the wiki the script tag carries
   data-palette, the way to the site's root: its pages use Material for MkDocs's palette in place of data-theme. */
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
