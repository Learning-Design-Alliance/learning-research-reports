"""The header and footer shared by the Learning Design Alliance's public sites: reports, simulator and wiki.

lda_bar.py, lda-bar.css and lda-bar.js are the same three files, byte for byte, in learning-research-reports,
LearnerSim and learning-wiki. Change them in one and copy them to the other two in the same change; what only one
site needs goes in that site's own stylesheet.

lda-bar.js also builds the bar that says where a reader is on a long page and opens its contents, from the page's own
headings: nothing here writes it."""
LDA = "https://www.learningdesignalliance.org"
GITHUB = "https://github.com/Learning-Design-Alliance/"
SITES = {  # key: (label in the links, name beside the mark, address, repository)
    "reports": ("Reports", "Research reports", "https://reports.learningdesignalliance.org", "learning-research-reports"),
    "simulator": ("Simulator", "LearnerSim", "https://sim.learningdesignalliance.org", "LearnerSim"),
    "wiki": ("Wiki", "Learning Design Wiki", "https://wiki.learningdesignalliance.org", "learning-wiki"),
}
MARK = """<svg aria-hidden="true" focusable="false" width="157" height="68" viewBox="35 40 157 68" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M156.697 100C157.088 100 157.444 100.228 157.606 100.584L160.353 106.584C160.655 107.246 160.171 108 159.442 108H139.303C138.912 108 138.556 107.772 138.394 107.416L135.648 101.416C135.345 100.754 135.829 100 136.558 100H156.697ZM53.4473 40C54.4823 40.0001 54.9531 40.3765 54.9531 41.0352C54.9531 41.694 54.6705 41.9767 54.0117 42.4473L51.0938 44.6113C50.0585 45.3643 49.9648 45.6474 49.9648 47.1533V97.7881H69.0703C73.8702 97.7881 75.2818 96.9407 77.1641 93.835L79.7998 89.5996C80.1365 89.0104 80.3981 88.6483 80.9883 88.5781V47.1533C80.9883 45.6474 80.8937 45.3643 79.8584 44.6113L76.9414 42.4473C76.2826 41.9767 76 41.694 76 41.0352C76.0001 40.3764 76.4706 40 77.5059 40H103.671C122.871 40.0002 136.235 53.0826 136.235 72C136.235 90.9174 122.871 104 103.671 104H36.5059C35.4708 104 35.0002 103.623 35 102.965C35 102.306 35.2826 102.023 35.9414 101.553L38.8584 99.3877C39.8937 98.6348 39.9883 98.3526 39.9883 96.8467V47.1533C39.9883 45.6474 39.8937 45.3643 38.8584 44.6113L35.9414 42.4473C35.2826 41.9767 35 41.694 35 41.0352C35.0001 40.3764 35.4707 40 36.5059 40H53.4473ZM145.312 40C146.169 40 146.456 40.2792 146.885 41.1855L176.27 102.536C176.77 103.512 176.127 104 175.197 104H167.619C166.69 104 166.475 103.651 166.046 102.814L136.589 41.4639C136.16 40.5577 136.733 40 137.662 40H145.312ZM160.867 40C161.725 40 162.011 40.2792 162.44 41.1855L191.825 102.536C192.326 103.512 191.682 104 190.753 104H183.175C182.245 104 182.031 103.651 181.602 102.814L152.145 41.4639C151.716 40.5577 152.288 40 153.218 40H160.867ZM90.9648 97.9766H100.847C115.058 97.9766 125.694 90.0704 125.694 72C125.694 53.9295 115.058 46.0234 100.847 46.0234H90.9648V97.9766Z" fill="currentColor"/>
</svg>"""
# GitHub's mark is from Material Design Icons (Apache 2.0).
GITHUB_ICON = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><path d="M12,2A10,10 0 0,0 2,12C2,16.42 '
    '4.87,20.17 8.84,21.5C9.34,21.58 9.5,21.27 9.5,21C9.5,20.77 9.5,20.14 9.5,19.31C6.73,19.91 6.14,17.97 6.14,17.97C5.68,16.81 5.03,16.5 '
    '5.03,16.5C4.12,15.88 5.1,15.9 5.1,15.9C6.1,15.97 6.63,16.93 6.63,16.93C7.5,18.45 8.97,18 9.54,17.76C9.63,17.11 9.89,16.67 '
    '10.17,16.42C7.95,16.17 5.62,15.31 5.62,11.5C5.62,10.39 6,9.5 6.65,8.79C6.55,8.54 6.2,7.5 6.75,6.15C6.75,6.15 7.59,5.88 '
    '9.5,7.17C10.29,6.95 11.15,6.84 12,6.84C12.85,6.84 13.71,6.95 14.5,7.17C16.41,5.88 17.25,6.15 17.25,6.15C17.8,7.5 17.45,8.54 '
    '17.35,8.79C18,9.5 18.38,10.39 18.38,11.5C18.38,15.32 16.04,16.16 13.81,16.41C14.17,16.72 14.5,17.33 14.5,18.26C14.5,19.6 14.5,20.68 '
    '14.5,21C14.5,21.27 14.66,21.59 15.17,21.5C19.14,20.16 22,16.42 22,12A10,10 0 0,0 12,2Z"/></svg>')
MOON = ('<svg class="moon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linejoin="round"><path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/></svg>')
SUN = ('<svg class="sun" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
       'stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 '
       '16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg>')

SYSTEM = ('<svg class="system" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
          'stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="12" rx="1.5"/><path d="M8.5 20h7M12 16.5V20"/></svg>')


def _links(site: str, home: str, full: bool = False) -> str:
    """The three sites, in one order everywhere; the one being read is marked."""
    return "".join(f'<a href="{home if key == site else url}"' + (' aria-current="true"' if key == site else "")
                   + f'>{"Research reports" if full and key == "reports" else label}</a>'
                   for key, (label, _name, url, _repo) in SITES.items())


def header(site: str, home: str, lead: str = "", search: str = "", attrs: str = "") -> str:
    """The header. home is the link to the site's front page; lead goes before the mark (a menu button), search before
    the links. The theme button stays hidden until lda-bar.js, which works it, has run."""
    _label, name, _url, repo = SITES[site]
    return (f'<header class="lda-bar is-{site}{" has-search" if search else ""}"{attrs}>{lead}'
            f'<a class="mark" href="{LDA}" aria-label="Learning Design Alliance">{MARK}</a><a class="name" href="{home}">{name}</a>'
            f'{search}<nav class="sites" aria-label="Learning Design Alliance sites">{_links(site, home)}</nav>'
            f'<span class="tools"><a href="{GITHUB}{repo}" aria-label="{name} on GitHub" title="GitHub">{GITHUB_ICON}</a>'
            f'<button type="button" class="lda-theme" hidden>{SYSTEM}{SUN}{MOON}</button></span></header>')


def footer(site: str, home: str, more: str = "") -> str:
    """The footer bar. more is any link a site adds after the three sites."""
    return (f'<footer class="lda-foot is-{site}"><nav aria-label="Learning Design Alliance"><a class="mark" href="{LDA}" '
            f'aria-label="Learning Design Alliance">{MARK}</a><a class="lda" href="{LDA}">Learning Design Alliance</a>'
            f'{_links(site, home, full=True)}{more}</nav></footer>')
