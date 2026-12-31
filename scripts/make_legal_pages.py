"""Builds the legal pages (privacy, terms, community guidelines, data requests,
volunteer agreement) from the reviewed texts in the app repo
(C:/Dev/ShiftNG/documents/legal-drafts/pack_texts.py), and dates the results page.

The app links to these pages and records their versions: TERMS_VERSION and
PRIVACY_VERSION in lib/privacy-rules.ts must match. Publish these pages before,
or together with, the app update that links to them.
Run:  python -X utf8 scripts/make_legal_pages.py "31 December 2026"
"""
import html
import io
import re
import sys

sys.path.insert(0, 'C:/Dev/ShiftNG/documents/legal-drafts')
import pack_texts  # noqa: E402

SITE = 'C:/Dev/shiftng-website/'
DATE = sys.argv[1]
RULES = io.open('C:/Dev/ShiftNG/lib/privacy-rules.ts', encoding='utf-8').read()
TERMS = re.search(r"TERMS_VERSION = '([\d.]+)'", RULES).group(1)
PRIVACY = re.search(r"PRIVACY_VERSION = '([\d.]+)'", RULES).group(1)

PAGES = {
    'privacy.html': ('Privacy and Cookie Policy', 1, 'How ShiftNG handles your information in the app and on this website.', PRIVACY),
    'terms.html': ('Terms of Use', 2, 'The terms for using the ShiftNG app and website.', TERMS),
    'community-guidelines.html': ('Community Guidelines', 3, 'The rules for everything people post on ShiftNG.', '1.0'),
    'data-requests.html': ('Government and Legal Data Requests Policy', 4, 'How ShiftNG answers when an authority asks for information about its users.', '1.0'),
    'volunteer-agreement.html': ('Volunteer Agreement and Privacy Notice', 5, 'What ShiftNG election volunteers agree to, and how their data is handled.', '1.0'),
}
LINKS = [
    ('Government and Legal Data Requests Policy', 'data-requests.html'),
    ('Privacy and Cookie Policy', 'privacy.html'),
    ('Community Guidelines', 'community-guidelines.html'),
    ('Volunteer Privacy Notice', 'volunteer-agreement.html'),
    ('Volunteer Agreement', 'volunteer-agreement.html'),
    ('Terms of Use', 'terms.html'),
    ('How ShiftNG handles election results', 'how-results-work.html'),
]

template = io.open(SITE + 'contact.html', encoding='utf-8').read()
foot = template[template.index('</main>'):]
nav_head = template[:template.index('<main')].replace(' aria-current="page"', '')

for page, (title, number, description, version) in PAGES.items():
    body = next(d[3] for d in pack_texts.DOCS if d[0].startswith('%d-' % number)).strip()
    body = body.replace('<span class="fill">[date]</span>', DATE)
    assert 'class="fill"' not in body, (page, re.findall(r'class="fill">[^<]*', body))
    assert 'Version %s,' % version in body, (page, version)
    body = body.replace('<h1>ShiftNG ', '<h1>', 1).replace('class="small"', 'class="muted"')
    body = re.sub(r'<table>', '<div class="table-scroll"><table class="legal">', body).replace('</table>', '</table></div>')
    # Name the other documents as links, the first time each appears in running text.
    for name, target in LINKS:
        if target == page:
            continue
        for m in re.finditer(re.escape(name), body):
            before = body[:m.start()]
            if before.rfind('<h') > before.rfind('</h') or before.rfind('<a ') > before.rfind('</a>'):
                continue
            body = body[:m.start()] + '<a href="%s">%s</a>' % (target, name) + body[m.end():]
            break
    body = re.sub(r'(?<![\w:">])((?:privacy|support|contact)@shiftng\.org)', r'<a href="mailto:\1">\1</a>', body)
    head = re.sub(r'<title>.*?</title>', '<title>%s: ShiftNG</title>' % title, nav_head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title + ': ShiftNG', head)
    for tag in ('name="description"', 'property="og:description"'):
        head = re.sub(r'(<meta %s content=")[^"]*' % tag, lambda m: m.group(1) + html.escape(description), head)
    out = head + '<main class="page">\n  <div class="wrap prose">\n' + body + '\n  </div>\n' + foot
    io.open(SITE + page, 'w', encoding='utf-8', newline='\n').write(out)
    print('written', page, version, len(out))
