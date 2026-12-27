"""Build the GitHub Pages site: an index of the published releases, over the release folders as they are.

    python3 scripts/build_site.py [--out _site]

The site is <out>/index.html, the brand assets in site/ (served as assets/), the study-card folders at the root
(check_releases.CARD_FOLDERS, when present; their HTML pages get the LDA brand in the served copy
only, from site/cards/), plus a copy of every <release>/<version>/ folder, unchanged, so each
release's HTML report is served at <release>/<version>/report/index.html, with a breadcrumb bar back to
the index, the current review form (site/review/) and the LDA brand (site/report/) in the
served copy only (the repository's file, which LIFT.json hashes, is unchanged). Every page carries the header and
footer shared with the simulator and wiki sites (scripts/lda_bar.py, site/lda-bar.css, site/lda-bar.js). Nothing here is committed:
the workflow in .github/workflows/pages.yml builds it from main on every push, after
check_releases.py has passed, so the site never shows a file the repository's checks have not.

For each version the index shows the title, authors, lift date and question from the release file,
links to the report, the article (rendered on GitHub), the release file, the code and the folder,
and the DOI once DOIS.json marks it published. A reserved DOI is not shown: it does not resolve.

A daily version is shown once its DOI is published. Until then it is still being put together: it is in no list, the daily version before
it stays the newest, none of its files is served, and its address holds one sentence that says so. Numbered releases are not
affected.

Where a version has a brief (briefs/<release>/<version>/, its plain-language summary, exported with
its own LIFT.json by board/export_release.py --brief), the brief's page, standalone HTML in the reports'
brand, is served at <release>/<version>/brief/index.html with the same breadcrumb bar, and the index
entry and the report's bar link to it.

Where a version has errata (errata/<release>/<version>.json: wording corrected without a new version,
checked by check_releases.py), the site serves <release>/<version>/errata.html, and the report's bar and the
index entry link to it. The version folder itself is not changed.

Reads the release files with PyYAML; otherwise standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/Learning-Design-Alliance/learning-research-reports"

sys.path.insert(0, str(Path(__file__).parent))
import check_releases  # noqa: E402
import lda_bar  # noqa: E402


def vkey(v: str) -> tuple:
    return tuple(int(x) for x in v.split("."))


def errata_for(release: str, version: str) -> list[dict]:
    """The version's errata (errata/<release>/<version>.json), which check_releases.py has verified."""
    f = ROOT / "errata" / release / f"{version}.json"
    return (json.loads(f.read_text(encoding="utf-8")).get("errata") or []) if f.is_file() else []


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Baskervville:ital@0;1&family=DM+Mono'
         '&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600&display=swap" rel="stylesheet">')


def site_head(root: str) -> str:
    """The icons, fonts and bar stylesheet of every page that is not a report. root is the path to the site's root."""
    return (f'<link rel="icon" type="image/png" sizes="32x32" href="{root}assets/lda-favicon.png">'
            f'<link rel="icon" type="image/svg+xml" href="{root}assets/lda-favicon-reports.svg">'
            f'{FONTS}{bar_assets(root)}')


def asset(root: str, name: str) -> str:
    """The address of a script or stylesheet in site/, with ?v=<hash of the file>. Browsers keep those files for four
    hours, so without it a returning reader gets a new page with the old script."""
    return f'{root}assets/{name}?v={hashlib.sha256((ROOT / "site" / name).read_bytes()).hexdigest()[:8]}'


def bar_assets(root: str) -> str:
    """The style and theme script of the header and footer every page carries (scripts/lda_bar.py)."""
    return f'<link rel="stylesheet" href="{asset(root, "lda-bar.css")}"><script src="{asset(root, "lda-bar.js")}"></script>'


def site_bar(home: str) -> str:
    return lda_bar.header("reports", home)


def lda_footer(home: str) -> str:
    return lda_bar.footer("reports", home, '<a href="https://lazuli.design">Lazuli</a>')


ERRATA_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Errata · {title} v{version}</title>
{head}
<style>
:root{{--bg:#fffbf5;--fg:#0e1240;--accent:#122fb2;--rule:rgba(18,47,178,.25);--code:#f3efe6}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0b0e33;--fg:#ece9ff;--accent:#c9c2ff;--rule:rgba(201,194,255,.3);--code:#161a4a}}}}
:root[data-theme="dark"]{{--bg:#0b0e33;--fg:#ece9ff;--accent:#c9c2ff;--rule:rgba(201,194,255,.3);--code:#161a4a}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 "DM Sans",system-ui,sans-serif}}
main{{max-width:860px;margin:0 auto;padding:32px max(16px,env(safe-area-inset-left,0px))}}
h1{{font:400 28px/1.2 Baskervville,Georgia,serif;color:var(--accent)}} h2{{font-size:18px;margin-top:32px}}
a{{color:var(--accent)}} .label{{font:12.5px "DM Mono",ui-monospace,monospace;letter-spacing:.06em;text-transform:uppercase;opacity:.8}}
.loc{{border-top:1px solid var(--rule);padding:12px 0}} pre{{background:var(--code);padding:8px 10px;white-space:pre-wrap;overflow-wrap:anywhere;margin:4px 0}}
</style></head><body>{bar}<main>
<p class="label"><a href="report/index.html">{title} · v{version}</a></p>
<h1>Errata</h1>
<p>An erratum corrects wording in a published version without changing any finding, number, verdict, data or
code. The files in this version, and the copy deposited under its DOI, stay exactly as published; read each
location below as corrected. A correction that changes a finding is published as a new version.</p>
{items}
</main>{footer}</body></html>
"""


def errata_page(e: dict) -> str:
    esc = html.escape
    items = []
    for x in e["errata"]:
        locs = "".join(
            f'<div class="loc"><p class="label">{esc(l["path"])}, line {int(l["line"])}</p>'
            f'<p>Published:</p><pre>{esc(l["published"])}</pre>'
            + (f'<p>Reads:</p><pre>{esc(l["reads"])}</pre>' if l["reads"] else "<p>Reads: removed.</p>")
            + "</div>" for l in x["locations"])
        items.append(f'<h2>{int(x["id"])}. {esc(x["summary"])}</h2><p class="label">{esc(str(x["date"]))} · '
                     f'{esc(x["kind"])} · approved by {esc(str(x["approved_by"]).removeprefix("human:"))}</p>'
                     f'<p>{esc(x["note"])}</p>{locs}')
    return ERRATA_PAGE.format(title=esc(e["title"]), version=esc(e["version"]), items="".join(items),
                              head=site_head("../../"), bar=site_bar("../../index.html"), footer=lda_footer("../../index.html"))


def daily_record(vdir: Path) -> dict:
    """The front page's fields for a daily version: it has RELEASE.json and its own index.html, not a release file and
    a report."""
    d = json.loads((vdir / "RELEASE.json").read_text(encoding="utf-8"))
    count = lambda k, one: f"{len(d[k])} {one}{'' if len(d[k]) == 1 else 's'}"
    ls = d.get("learnersim")
    day = dt.date.fromisoformat(d["date"])
    # RELEASE.json names authors as Zenodo does, "Family, Given"
    plain = lambda n: " ".join(x.strip() for x in reversed(n.split(",", 1)))
    return {"release": {"title": "Open learning model, daily versions",
                        "question": f"What passed its checks by {day.day} {day:%B %Y}: {count('cards_released', 'study card')} and "
                                    f"{count('claims_released', 'claim')} new or revised"
                                    + (f", and LearnerSim {ls['tag']}" if ls else "") + ". A new version comes out on days "
                                    "when something changed, between the larger releases that carry the paper."},
            "provenance": {"authors": [{"name": plain(n)} for n in d.get("authors") or []]}}


WAITING_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Being published · {title}</title>
{head}
<style>
body{{margin:0;background:#fffbf5;color:#0e1240;font:16px/1.55 "DM Sans",system-ui,sans-serif}}
main{{max-width:860px;margin:0 auto;padding:32px 16px}} a{{color:#122fb2}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) body{{background:#0b0e33;color:#ece9ff}}:root:not([data-theme="light"]) a{{color:#c9c2ff}}}}
:root[data-theme="dark"] body{{background:#0b0e33;color:#ece9ff}} :root[data-theme="dark"] a{{color:#c9c2ff}}
</style></head><body>{bar}<main>
<p>Version {version} is being published. Until that is done, see <a href="../../index.html">all published reports</a>.</p>
</main>{footer}</body></html>
"""


def waiting_page(e: dict) -> str:
    """The only page of a daily version whose DOI is not published yet."""
    return WAITING_PAGE.format(title=html.escape(e["title"]), version=html.escape(e["version"]), head=site_head("../../"),
                               bar=site_bar("../../index.html"), footer=lda_footer("../../index.html"))


def releases() -> list[dict]:
    import yaml
    dois = json.loads((ROOT / "DOIS.json").read_text(encoding="utf-8")) if (ROOT / "DOIS.json").is_file() else {}
    out = []
    for rdir in sorted(d for d in ROOT.iterdir() if d.is_dir() and d.name not in check_releases.NOT_RELEASES):
        versions = sorted((v for v in rdir.iterdir() if v.is_dir() and check_releases.SEMVER.match(v.name)),
                          key=lambda v: vkey(v.name), reverse=True)
        entries = []
        for vdir in versions:
            daily = not (vdir / f"{vdir.name}.yaml").is_file() and (vdir / "RELEASE.json").is_file()
            rec = daily_record(vdir) if daily else yaml.safe_load((vdir / f"{vdir.name}.yaml").read_text(encoding="utf-8")) or {}
            lift = json.loads((vdir / "LIFT.json").read_text(encoding="utf-8"))
            r = rec.get("release") or {}
            prov = rec.get("provenance") or {}
            articles = sorted((vdir / "article").glob("*.md")) if (vdir / "article").is_dir() else []
            doi = dois.get(f"{rdir.name}/{vdir.name}") or {}
            entries.append({
                "release": rdir.name, "version": vdir.name, "daily": daily,
                "title": " ".join(str(r.get("title") or rdir.name).split()),
                "question": " ".join(str(r.get("question") or "").split()),
                "authors": [a["name"] for a in prov.get("authors") or [] if isinstance(a, dict) and a.get("name")],
                "lifted_at": str(lift.get("lifted_at") or "")[:10],
                "doi": doi.get("doi") if doi.get("state") == "published" else None,
                "has_report": (vdir / "report" / "index.html").is_file(),
                "article": articles[0].relative_to(ROOT).as_posix() if articles else None,
                "has_code": (vdir / "code").is_dir(),
                "has_brief": (ROOT / "briefs" / rdir.name / vdir.name / "brief.html").is_file(),
                "errata": errata_for(rdir.name, vdir.name),
            })
        waiting = [e for e in entries if e["daily"] and not e["doi"]]
        if entries:
            out.append({"release": rdir.name, "versions": [e for e in entries if e not in waiting], "waiting": waiting})
    return out


def shown(rels: list[dict]) -> list[dict]:
    """The releases with a version to show, newest first."""
    out = [r for r in rels if r["versions"]]
    out.sort(key=lambda x: x["versions"][0]["lifted_at"], reverse=True)
    return out


def card(rel: dict) -> str:
    e = rel["versions"][0]
    esc = html.escape
    base = f"{e['release']}/{e['version']}"
    front = f"{base}/index.html" if e["daily"] else f"{base}/report/index.html"
    links = []
    if e["daily"]:
        links.append(f'<a class="pill primary" href="{front}">What changed</a>')
        links.append(f'<a class="pill" href="{base}/cards/index.html">Study cards</a>')
    if e["has_report"]:
        links.append(f'<a class="pill primary" href="{base}/report/index.html">Read the report</a>')
    if e["has_brief"]:
        links.append(f'<a class="pill" href="{base}/brief/index.html">Read the brief</a>')
    if e["article"]:
        links.append(f'<a class="pill" href="{REPO_URL}/blob/main/{e["article"]}">Article <span aria-hidden="true">↗</span></a>')
    if not e["daily"]:
        links.append(f'<a class="pill" href="{REPO_URL}/blob/main/{base}/{e["version"]}.yaml">Release file <span aria-hidden="true">↗</span></a>')
    if e["has_code"]:
        links.append(f'<a class="pill" href="{REPO_URL}/tree/main/{base}/code">Code <span aria-hidden="true">↗</span></a>')
    links.append(f'<a class="pill" href="{REPO_URL}/tree/main/{base}">All files <span aria-hidden="true">↗</span></a>')
    doi = (f'<a href="https://doi.org/{esc(e["doi"])}">doi:{esc(e["doi"])}</a>' if e["doi"]
           else '<span>DOI pending</span>')
    errata = (f' · <a href="{base}/errata.html">errata ({len(e["errata"])})</a>' if e["errata"] else "")
    q = e["question"]
    if len(q) > 420:
        q = q[:420].rsplit(" ", 1)[0] + "…"
    older = ""
    if len(rel["versions"]) > 1:
        older = ('<p class="label older">Earlier versions: ' + ", ".join(
            f'<a href="{v["release"]}/{v["version"]}/report/index.html">{esc(v["version"])}</a>'
            if v["has_report"] else f'<a href="{REPO_URL}/tree/main/{v["release"]}/{v["version"]}">{esc(v["version"])}</a>'
            for v in rel["versions"][1:11])
                 + (f', and <a href="{REPO_URL}/tree/main/{e["release"]}">{len(rel["versions"]) - 11} more</a>'
                    if len(rel["versions"]) > 11 else "") + "</p>")
    return f"""
  <article class="release">
    <p class="label">{esc(e['release'])} · v{esc(e['version'])} · published {esc(e['lifted_at'])} · {doi}{errata}</p>
    <h2><a href="{front}">{esc(e['title'])}</a></h2>
    <p class="byline">{esc(', '.join(e['authors']))}</p>
    <p class="question">{esc(q)}</p>
    <p class="links">{' '.join(links)}</p>{older}
  </article>"""


# The bar the site adds above each report it serves. Only the served copy carries it: the repository's
# file, which LIFT.json hashes and the DOI deposit holds, is not changed.
NAV = """<div class="lda-crumbs" role="navigation" aria-label="Breadcrumb"><style>
.lda-crumbs{{background:#fffbf5;color:#122fb2;border-bottom:1px solid rgba(18,47,178,.3);font:400 12.5px/1.4 "DM Mono",ui-monospace,Menlo,monospace;letter-spacing:.07em;text-transform:uppercase}}
.lda-crumbs .in{{display:flex;align-items:center;gap:12px;padding:10px 24px;min-width:0}}
.lda-crumbs a{{color:#122fb2;text-decoration:none;flex:none}}
.lda-crumbs a:hover{{text-decoration:underline;text-underline-offset:3px}}
.lda-crumbs .home{{white-space:nowrap;flex:none}}
.lda-crumbs .sep{{opacity:.5;flex:none}}
.lda-crumbs .here{{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:1;opacity:.8}}
.lda-crumbs .doi,.lda-crumbs .more{{flex:none;white-space:nowrap}}
@media (max-width:560px){{.lda-crumbs .doi{{display:none}}}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) .lda-crumbs{{background:#0b0e33;color:#c9c2ff;border-bottom-color:rgba(201,194,255,.3)}}
  :root:not([data-theme="light"]) .lda-crumbs a{{color:#c9c2ff}}}}
:root[data-theme="dark"] .lda-crumbs{{background:#0b0e33;color:#c9c2ff;border-bottom-color:rgba(201,194,255,.3)}}
:root[data-theme="dark"] .lda-crumbs a{{color:#c9c2ff}}
@media print{{.lda-crumbs{{display:none}}}}
/* The reports site's glow is pink, as on its front page. */
body::before{{background:radial-gradient(55vw 45vh at 100% 0%,var(--lda-pink),transparent 70%),radial-gradient(50vw 50vh at 0% 100%,var(--lda-pink),transparent 70%),var(--bg)}}
/* Published reports carry the stylesheet they were rendered with. This keeps their Review button reachable:
   a paragraph's hover area runs down its right margin, so a diagonal move to the button stays on it. */
p.para::before{{content:"";position:absolute;top:0;bottom:0;left:100%;width:74px}}
/* Below 1160px the margin is too narrow for the button, which overflowed the page by up to 39px: put it inline. */
@media (max-width:1160px){{p.para::before,.rv-btn::before{{display:none}}.rv-btn{{position:static;opacity:1;margin-left:6px;padding:0 6px}}}}
</style><div class="in"><a class="home" href="../../../index.html">All reports</a><span class="sep" aria-hidden="true">/</span><span class="here" aria-current="page">{here}{title} · v{version}</span>{more}{doi}</div></div>"""


REVIEW_DIALOG = re.compile(r'<dialog id="review-dialog".*?</dialog>', re.S)
REVIEW_JS = re.compile(r'// Review drafting: a "Review" action on every paragraph.*?p\.appendChild\(b\);\}\);', re.S)


def update_review_form(report: Path) -> None:
    """Swap the report's review form for the current one in site/review/, in the served copy only.

    Reports published before 2026-10-19 carry a form whose Close button could not close an empty form
    and whose labels were the review schema's own terms. The new form builds the same record."""
    s = report.read_text(encoding="utf-8")
    dialog = (ROOT / "site" / "review" / "dialog.html").read_text(encoding="utf-8").strip()
    js = (ROOT / "site" / "review" / "review.js").read_text(encoding="utf-8").strip()
    s, n1 = REVIEW_DIALOG.subn(lambda m: dialog, s, count=1)
    s, n2 = REVIEW_JS.subn(lambda m: js, s, count=1)
    if (n1, n2) != (1, 1):
        sys.exit(f"{report}: review form not found (dialog {n1}, script {n2}); update REVIEW_DIALOG/REVIEW_JS")
    report.write_text(s, encoding="utf-8")


REPORT_HOME = "../../../index.html"   # the front page, from a report or a brief
LDA_FOOT = re.compile(r'<footer class="lda-foot">.*?</footer>', re.S)
SKIP_LINK = re.compile(r'\s*<a class="skip"[^>]*>.*?</a>', re.S)


def brand_card_page(page: Path, out: Path) -> None:
    """Give a served study-card page the LDA brand: site/cards/cards.css after its own stylesheet, the site bar
    (after the skip link, which stays first in the tab order) and the footer. The lifted file is unchanged."""
    s = page.read_text(encoding="utf-8")
    body = re.search(r"<body[^>]*>", s)
    if not body or s.count("</head>") != 1 or s.count("</body>") != 1:
        sys.exit(f"{page}: expected one </head>, <body> and </body> to put the LDA brand around")
    root = "../" * (len(page.relative_to(out).parts) - 1)
    skip = SKIP_LINK.match(s, body.end())
    at = skip.end() if skip else body.end()
    s = s[:at] + site_bar(root + "index.html") + s[at:]
    s = s.replace("</head>", f'{site_head(root)}<link rel="stylesheet" href="{asset(root, "cards/cards.css")}"></head>', 1)
    page.write_text(s.replace("</body>", lda_footer(root + "index.html") + "</body>", 1), encoding="utf-8")


def add_brand(report: Path) -> None:
    """Give a served report the LDA brand: the stylesheet, favicon and fonts in site/report/ (kept in step
    with the report renderer's board/report/), and the LDA footer. Reports rendered before 2026-10-19
    have none of these; one that already has them keeps its own stylesheet, and its footer is replaced with the
    current one, so every page of the site links the same places in the same order."""
    s = report.read_text(encoding="utf-8")
    if 'class="lda-foot"' in s:
        s, n = LDA_FOOT.subn(lambda m: lda_footer(REPORT_HOME), s)
        if n != 1:
            sys.exit(f"{report}: {n} LDA footers found, expected one; update LDA_FOOT")
        report.write_text(s, encoding="utf-8")
        return
    d = ROOT / "site" / "report"
    head = (d / "head.html").read_text(encoding="utf-8") + "<style>" + (d / "brand.css").read_text(encoding="utf-8") + "</style>"
    if s.count("</head>") < 1 or s.count("</article></main>") != 1:
        sys.exit(f"{report}: no </head> or </article></main> to put the LDA brand around")
    s = s.replace("</head>", head + "</head>", 1)
    s = s.replace("</article></main>", "</article>" + lda_footer(REPORT_HOME) + "</main>", 1)
    report.write_text(s, encoding="utf-8")


def add_nav(report: Path, e: dict, brief: bool = False) -> None:
    """Insert NAV right after <body> in the served copy of a report, or of a brief (brief=True). Each links
    to the other where the version has both."""
    s = report.read_text(encoding="utf-8")
    doi = (f'<a class="doi" href="https://doi.org/{html.escape(e["doi"])}">doi:{html.escape(e["doi"])}</a>'
           if e["doi"] else "")
    more = ('<a class="more" href="../report/index.html">Full report</a>' if brief and e["has_report"] else
            '<a class="more" href="../brief/index.html">Brief</a>' if not brief and e["has_brief"] else "")
    if e["errata"]:
        more += '<a class="more" href="../errata.html">Errata</a>'
    nav = NAV.format(title=html.escape(e["title"]), version=html.escape(e["version"]), doi=doi, more=more,
                     here="Brief · " if brief else "")
    m = re.search(r"<body[^>]*>", s)
    if not m:
        sys.exit(f"{report}: no <body> tag to put the navigation after")
    s = s[:m.end()] + site_bar(REPORT_HOME) + nav + s[m.end():]
    report.write_text(s.replace("</head>", bar_assets("../../../") + "</head>", 1), encoding="utf-8")


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Research Reports · Learning Design Alliance</title>
<meta name="description" content="Published research releases of the Learning Design Alliance's learning-engineering programme.">
{head}
<style>
/* After learningdesignalliance.org and the LDA templates' palette: cream ground, lapis type, Baskervville display, DM Mono labels,
   DM Sans text, pill buttons, hairline lapis rules, a lavender-to-peach glow. */
:root {{ --cream:#fffbf5; --lapis:#122fb2; --ink:#0e1240; --lavender:#e1dbff; --pink:#f7cbcb; --orange:#f37434; --butter:#fffad9;
         --bg:var(--cream); --fg:var(--lapis); --text:var(--ink); --rule:rgba(18,47,178,.85); --faint:rgba(18,47,178,.12); }}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{ --bg:#0b0e33; --fg:#c9c2ff; --text:#ece9ff; --rule:rgba(201,194,255,.6);
         --faint:rgba(201,194,255,.10); --butter:#2a2f6b; --lavender:#2b2470; --pink:#4a2340; --orange:#5a2a1c; }}
}}
:root[data-theme="dark"] {{ --bg:#0b0e33; --fg:#c9c2ff; --text:#ece9ff; --rule:rgba(201,194,255,.6);
         --faint:rgba(201,194,255,.10); --butter:#2a2f6b; --lavender:#2b2470; --pink:#4a2340; --orange:#5a2a1c; }}
* {{ box-sizing:border-box; }}
html {{ background:var(--bg); }}
body {{ margin:0; min-height:100vh; color:var(--text); font:16px/1.6 "DM Sans",system-ui,-apple-system,"Segoe UI",sans-serif; position:relative; }}
body::before {{ content:""; position:fixed; inset:0; z-index:-1; pointer-events:none;
  background:
    radial-gradient(60vw 50vh at 100% 0%, var(--pink), transparent 70%),
    radial-gradient(55vw 55vh at 0% 100%, var(--pink), transparent 70%),
    radial-gradient(30vw 30vh at 0% 100%, color-mix(in srgb, var(--orange) 35%, transparent), transparent 70%),
    var(--bg); }}
a {{ color:var(--fg); text-underline-offset:3px; }}
.label {{ font:400 12.5px/1.5 "DM Mono",ui-monospace,Menlo,monospace; letter-spacing:.07em; text-transform:uppercase; color:var(--fg); }}
main {{ max-width:920px; margin:0 auto; padding:0 20px 72px; }}
.hero {{ padding:72px 0 40px; }}
h1 {{ font:400 clamp(3rem,9vw,5.6rem)/1 "Baskervville",Georgia,serif; letter-spacing:-.02em; color:var(--fg); margin:14px 0 26px; }}
h1 em {{ font-style:italic; }}
.hero p {{ max-width:60ch; margin:0 0 10px; color:var(--fg); text-wrap:pretty; }}
.release {{ border-top:1px solid var(--rule); padding:30px 0 34px; }}
.release h2 {{ font:400 clamp(1.7rem,4vw,2.3rem)/1.15 "Baskervville",Georgia,serif; letter-spacing:-.01em; margin:10px 0 6px; text-wrap:balance; }}
.release h2 a {{ color:var(--fg); text-decoration:none; }}
.release h2 a:hover {{ text-decoration:underline; text-decoration-thickness:1px; }}
.byline {{ font-family:"Baskervville",Georgia,serif; font-style:italic; font-size:1.05rem; color:var(--fg); margin:0 0 14px; }}
.question {{ margin:0 0 20px; max-width:70ch; text-wrap:pretty; }}
.links {{ display:flex; flex-wrap:wrap; gap:10px; margin:0; }}
.pill {{ display:inline-flex; align-items:center; gap:8px; padding:9px 18px; border:1px solid var(--rule); border-radius:999px;
  font:400 12.5px/1 "DM Mono",ui-monospace,Menlo,monospace; letter-spacing:.07em; text-transform:uppercase; text-decoration:none; color:var(--fg); }}
.pill:hover {{ background:var(--faint); }}
.pill.primary {{ background:var(--butter); }}
.pill.primary:hover {{ filter:brightness(.97); }}
.older {{ margin-top:14px; }}
footer {{ border-top:1px solid var(--rule); padding-top:18px; margin-top:8px; color:var(--fg); }}
footer p {{ margin:0 0 8px; max-width:80ch; }}
@media (max-width:640px) {{ .hero {{ padding-top:44px; }} }}
</style>
</head>
<body>
{bar}
<main>
<section class="hero">
  <p class="label">Learning Design Alliance · published research</p>
  <h1>research, <em>in the open</em></h1>
  <p>Research releases from the Learning Design Alliance's learning-engineering programme. Each release is an article with
  everything needed to check it: the release file, the code, per-case outputs, re-run notebooks, and an HTML report in which
  every number links to the output it was computed from.</p>
  <p>The findings are also summarised as claim pages in <a href="https://wiki.learningdesignalliance.org">learning-wiki</a>.</p>
</section>
{cards}
<footer class="label">
  <p>{n} published release(s) · every file is listed with its SHA-256 in each version's LIFT.json, and a published version is never changed</p>
  <p>Code MIT · text, figures, reports and data outputs CC BY 4.0 · source <a href="{repo}">{repo_short}</a></p>
</footer>
</main>
{lda_footer}
</body>
</html>
"""


SITE_URL = "https://reports.learningdesignalliance.org"
SHARE_CARD = SITE_URL + "/assets/share-card.png"


def add_social(out: Path) -> None:
    """Give every served page the Open Graph and Twitter tags that link previews (Slack, LinkedIn,
    email clients) read: its own title, description and URL, and the site's share card as the image."""
    for page in out.rglob("index.html"):   # the pages the site serves; other HTML in a release is left as lifted
        s = page.read_text(encoding="utf-8")
        if 'property="og:image"' in s or s.count("</head>") < 1:
            continue
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        title = html.unescape(t.group(1).strip()) if t else "Learning Design Alliance research reports"
        desc = html.unescape(d.group(1)) if d else "A research release of the Learning Design Alliance."
        rel = page.relative_to(out).as_posix()
        url = SITE_URL + "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
        tags = "".join(f'<meta property="{k}" content="{html.escape(v, quote=True)}">' for k, v in (
            ("og:type", "website"), ("og:site_name", "Learning Design Alliance research reports"),
            ("og:title", title), ("og:description", desc), ("og:url", url), ("og:image", SHARE_CARD),
            ("og:image:width", "1200"), ("og:image:height", "630"),
            ("og:image:alt", "Learning Design Alliance research reports")))
        tags += "".join(f'<meta name="{k}" content="{html.escape(v, quote=True)}">' for k, v in (
            ("twitter:card", "summary_large_image"), ("twitter:title", title),
            ("twitter:description", desc), ("twitter:image", SHARE_CARD)))
        page.write_text(s.replace("</head>", tags + "</head>", 1), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "_site")
    a = ap.parse_args()
    out = a.out.resolve()
    if out == ROOT or out in ROOT.parents or (out.parent == ROOT and out.name != "_site"):
        sys.exit("--out must be _site at the repository root, or a folder outside the repository")
    every = releases()
    rels = shown(every)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for rel in rels:
        for v in rel["versions"]:
            if v["daily"] and v is not rel["versions"][0]:
                continue                                  # the site serves the newest daily version; the rest are on GitHub
            shutil.copytree(ROOT / v["release"] / v["version"], out / v["release"] / v["version"])
            if v["has_report"]:
                update_review_form(out / v["release"] / v["version"] / "report" / "index.html")
                add_brand(out / v["release"] / v["version"] / "report" / "index.html")
                add_nav(out / v["release"] / v["version"] / "report" / "index.html", v)
            if v["daily"]:
                vout = out / v["release"] / v["version"]
                for page in [vout / "index.html", *(vout / "cards").rglob("*.html")]:
                    brand_card_page(page, out)
            if v["errata"]:
                (out / v["release"] / v["version"] / "errata.html").write_text(errata_page(v), encoding="utf-8")
            if v["has_brief"]:
                page = out / v["release"] / v["version"] / "brief" / "index.html"
                page.parent.mkdir(parents=True)
                shutil.copyfile(ROOT / "briefs" / v["release"] / v["version"] / "brief.html", page)
                add_brand(page)
                add_nav(page, v, brief=True)
    for v in (v for rel in every for v in rel["waiting"]):
        page = out / v["release"] / v["version"] / "index.html"
        page.parent.mkdir(parents=True)
        page.write_text(waiting_page(v), encoding="utf-8")
    for d in check_releases.CARD_FOLDERS:
        if (ROOT / d).is_dir():
            shutil.copytree(ROOT / d, out / d)
            for page in (out / d).rglob("*.html"):
                brand_card_page(page, out)
    (out / "index.html").write_text(PAGE.format(cards="".join(card(r) for r in rels), n=len(rels), repo=REPO_URL,
                                                repo_short=REPO_URL.removeprefix("https://github.com/"),
                                                head=site_head(""), bar=site_bar("./"), lda_footer=lda_footer("./")),
                                    encoding="utf-8")
    shutil.copytree(ROOT / "site", out / "assets", ignore=shutil.ignore_patterns("review", "report"))   # logos, stylesheets
    shutil.copyfile(ROOT / "site" / "lda-favicon.png", out / "favicon.ico")   # browsers that ask for /favicon.ico take a PNG
    add_social(out)
    (out / ".nojekyll").write_text("", encoding="utf-8")   # serve folders as they are, underscores included
    print(f"built {out}: {len(rels)} release(s), "
          + ", ".join(f"{r['release']} {r['versions'][0]['version']}" for r in rels))
    return 0


if __name__ == "__main__":
    sys.exit(main())
