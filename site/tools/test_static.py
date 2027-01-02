"""Contract checks on the built site. stdlib only, from the repository root:

    npm run build --prefix site && python3 -I site/tools/test_static.py

It reads site/dist, what the Worker serves. SITE_ROOT names another built tree.
"""
from functools import lru_cache
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urlsplit, unquote
import os
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[2]
DIST = Path(os.environ.get('SITE_ROOT') or ROOT / 'site/dist').resolve()
ORIGIN = 'https://cohdl.org'
POSTS = ['ai-native-programming-language-for-hardware', 'cohdl-0-5-0', 'cohdl-0-6-0',
         'cohdl-0-7-0', 'cohdl-0-7-1', 'cohdl-0-8-0', 'cohdl-0-8-1', 'cohdl-0-9-0',
         'cohdl-0-10-0', 'cohdl-0-11-0', 'cohdl-0-12-0']
# CHECKLIST W6: every page of the tree, found by walking it, not a list of some.
PAGES = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob('*.html'))
if '404.html' not in PAGES or 'index.html' not in PAGES:
    sys.exit(f'{DIST} is missing or is not a built site; run: npm run build --prefix site')
# The posts above are required by name. A post published since is found by the walk
# and held to the same rows; the counts below are the tree's own.
ALL_POSTS = sorted({p.split('/')[1] for p in PAGES if re.fullmatch(r'blog/[^/]+/index\.html', p)})
ANALYTICS=['https://www.googletagmanager.com/gtag/js?id=G-R73M37GXP7',
           '/js/analytics.js']

def product_scripts(scripts):
    if any(scripts.count(src)!=1 for src in ANALYTICS) or scripts[-2:]!=ANALYTICS:
        raise ValueError('Owner requires the original external GA pair at the end of head')
    return scripts[:-2]

def unresolved_tokens(css,tokens):
    used=set(re.findall(r'var\((--[\w-]+)',css))
    defined=set(re.findall(r'(--[\w-]+)\s*:',tokens+css))
    return used-defined

def unexpected_colors(text,rel):
    if rel.endswith('.html'):
        text=re.sub(r'<meta name="theme-color" content="#[0-9a-f]+" />','',text)
    # Remove only the approved declaration, inside its named selector and sheet.
    # The same literal in another property, selector or file remains an error.
    if rel=='css/site.css':
        selector=r'(?m)^\.cover\s*\{[^{}]*\}'
        declaration=r'background-image:\s*radial-gradient\(circle at 1px 1px, rgba\(255, 255, 255, 0\.06\) 1px, transparent 1\.2px\);'
        text=re.sub(selector,lambda m:re.sub(declaration,'',m.group(),count=1),text,count=1)
    if rel=='css/system.css':
        selector=r'(?m)^\.show-grid body\s*\{[^{}]*\}'
        declaration=(r'background-image:\s*linear-gradient\(rgba\(109, 141, 181, 0\.45\) 1px, transparent 1px\),'
                     r'\s*linear-gradient\(rgba\(109, 141, 181, 0\.14\) 1px, transparent 1px\);')
        text=re.sub(selector,lambda m:re.sub(declaration,'',m.group(),count=1),text,count=1)
    return re.findall(r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|oklch\(',text)

# CHECKLIST Y5, the owner's decision of 8 December 2026: `Ω` is drawn by the
# system face, and the subsets stay as they are. These four pages tell a reader
# `Ω` is never accepted; their words are pinned (W1), so the glyph stays.
OMEGA_PAGES={'docs/language/index.html','docs/spec/index.html',
             'docs/rfcs/rfc-001-units-as-types/index.html','docs/rfcs/rfc-011-error-registry/index.html'}

def glyphs_outside_the_subset(text,rel):
    # CHECKLIST A8: a page is read as a document. What `head` holds is not set
    # in Plex, so an arrow in a `meta` description is not a glyph on the page.
    # design/phase-four.md section 4: code is compared exactly, and an arrow in
    # a `pre` or `code` is content, not a glyph substitution to make.
    if rel.endswith('.html'):
        text=text[text.index('<body'):]
        text=re.sub(r'<(pre|code)\b.*?</\1>','',text,flags=re.S)
    banned='[→←✓◆•]' if rel in OMEGA_PAGES else '[→←✓◆•Ω]'
    return re.findall(banned,text)

def words(html):
    return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',html)).strip()

# CHECKLIST W6: the 43 pages of design/tools/phase4-pages.txt, each by its title and
# the first and last of its article's headings (the record index: its first and last
# row; the 404: its sentence). A page cut short loses its last landmark.
PHASE4_LANDMARKS={
    '404.html': ['Nothing routes here.', "That page doesn't exist. Try the docs, the blog, or the front page."],
    'docs/cli/index.html': ['CLI reference', 'One binary, focused verbs', 'Exit codes'],
    'docs/editors/index.html': ['Editor support', 'Status', 'Formatting'],
    'docs/language/index.html': ['The language', 'Units are types', 'Canonical form'],
    'docs/layout/index.html': ['Layout & fabrication', 'The boundary', 'IPC-2581'],
    'docs/packages/index.html': ['Packages & the registry', 'A package is a manifest and a source tree', 'What ships today'],
    'docs/rfcs/gc-002-amended-layout-door/index.html': ['GC-002 (amended): Admit layout constraints into the conceptual model', 'Original goal', 'Decision'],
    'docs/rfcs/index.html': ['The RFCs', 'Units-as-types', 'Admit layout constraints into the conceptual model'],
    'docs/rfcs/rfc-001-units-as-types/index.html': ['RFC-001: Units-as-types', 'Problem', 'Decision'],
    'docs/rfcs/rfc-002-pin-connection-obligation/index.html': ['RFC-002: Pin connection-obligation typing', 'Problem', 'Decision'],
    'docs/rfcs/rfc-003-trait-satisfaction/index.html': ['RFC-003: Trait-satisfaction-at-impl-time checking', 'Revision note (2026-07-13, second revision)', 'Decision'],
    'docs/rfcs/rfc-004-drc-reclassification/index.html': ['RFC-004: DRC/type-system reclassification pass', 'Problem', 'Decision'],
    'docs/rfcs/rfc-005-designator-allocation/index.html': ['RFC-005: Collision-free designator allocation', 'Problem', 'Decision'],
    'docs/rfcs/rfc-006-nested-fn-calls/index.html': ['RFC-006: Nested fn call semantics', 'Problem', 'Decision'],
    'docs/rfcs/rfc-007-generics-over-specs/index.html': ['RFC-007: Generics-over-specs and generic trait bounds', 'Problem', 'Decision'],
    'docs/rfcs/rfc-008-pattern-matching/index.html': ['RFC-008: Exhaustive pattern-matching over structural variants', 'Problem', 'Decision'],
    'docs/rfcs/rfc-009-fmt/index.html': ['RFC-009: cohdl fmt canonical form', 'Problem', 'Decision'],
    'docs/rfcs/rfc-010-check-json/index.html': ['RFC-010: cohdl check --json schema', 'Problem', 'Decision'],
    'docs/rfcs/rfc-011-error-registry/index.html': ['RFC-011: Error-code registry (formal v2 baseline)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-012-intent-annotations/index.html': ['RFC-012: #[intent(...)] annotations (pure metadata)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-013-layout-constraint/index.html': ['RFC-013: Layout-constraint concept (the door)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-014-lsp/index.html': ['RFC-014: Language Server Protocol support', 'Problem', 'Decision'],
    'docs/rfcs/rfc-015-ipc2581/index.html': ['RFC-015: IPC-2581 codegen backend (Quilter handoff)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-016-modules/index.html': ['RFC-016: Module system (package::module::submodule::name)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-017-library-registry/index.html': ['RFC-017: Library registry (cohdl source + docs + footprint symbols)', 'Status', 'Decision'],
    'docs/rfcs/rfc-018-footprint-format/index.html': ['RFC-018: Footprint format — pad/footprint, Cadence-style pad/footprint split', 'Problem', 'Decision'],
    'docs/rfcs/rfc-019-vscode-extension/index.html': ['RFC-019: VS Code extension for CoHDL', 'Problem', 'Decision'],
    'docs/rfcs/rfc-020-board-outline-dxf/index.html': ['RFC-020: Board outline (scoped DXF profile extraction) + oriented placement', 'Status', 'Decision'],
    'docs/rfcs/rfc-021-ipc7351-footprint-naming/index.html': ['RFC-021: IPC-7351 as the canonical footprint naming practice', 'Problem', 'Decision'],
    'docs/rfcs/rfc-022-mount-hole/index.html': ['RFC-022: Mechanical locating holes in footprints (mount_hole)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-023-non-circular-mount-hole/index.html': ['RFC-023: Non-circular locating holes (mount_hole shape/size)', 'Problem', 'Decision'],
    'docs/rfcs/rfc-024-instance-arrays/index.html': ['RFC-024: Array-typed instances and indexed references', 'Status', 'Decision'],
    'docs/rfcs/rfc-025-rotated-pad-placements/index.html': ['RFC-025: Rotated pad placements in footprints', 'Problem', 'Decision'],
    'docs/rfcs/rfc-026-back-side-placement/index.html': ["RFC-026: Component placement on the board's back side", 'Problem', 'Decision'],
    'docs/rfcs/rfc-027-quilter-physics-constraints/index.html': ['RFC-027: Quilter physics-constraint hints and CSV export', 'Status', 'Decision'],
    'docs/rfcs/rfc-028-phys-attrs-on-fn-pin-params/index.html': ['RFC-028: Physics-constraint attributes on fn Pin parameters', 'Problem', 'Decision'],
    'docs/rfcs/rfc-029-package-dependency-versioning/index.html': ['RFC-029: Package dependency versioning — std becomes a versioned registry library', 'Problem', 'Decision'],
    'docs/rfcs/rfc-030-registry-service/index.html': ['RFC-030: registry.cohdl.org — the package registry service', 'Problem', 'Decision'],
    'docs/rfcs/rfc-031-silkscreen-graphics/index.html': ['RFC-031: Silkscreen graphics for footprints (pin-1 markers, polarity/direction indicators)', 'Problem', 'Decision'],
    'docs/spec/index.html': ['The language specification', 'Status', 'Not yet specified'],
    'hiring.html': ['Build the future of hardware.', 'Open positions', 'Show us what you’ve made.'],
    'use-cases/index.html': ['Use cases', 'OpenMicroKbd', 'Built something?'],
    'use-cases/openmicrokbd/index.html': ['A macropad whose schematic is source code', 'Why this board', 'Honest boundaries'],
}

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags = []; self.ids = []; self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs); self.tags.append((tag, attrs))
        if 'id' in attrs: self.ids.append(attrs['id'])

@lru_cache(maxsize=None)
def parsed(path):
    """A page's tags and ids. Every link test asks for its target's, so each is read once."""
    return Page(path.read_text(encoding='utf-8'))

def route(rel):
    """The address a file is served at: docs/cli/index.html is /docs/cli/, hiring.html is /hiring."""
    return '/' + re.sub(r'(?:(?<=/)|^)index\.html$', '', rel) if rel.endswith('index.html') else '/' + rel[:-len('.html')]

def served(url_path, here=None):
    """The file the Worker serves for a path on this site, or None."""
    target = DIST/unquote(url_path).lstrip('/') if url_path else here
    if target.is_dir(): target = target/'index.html'
    if not target.exists() and target.suffix == '': target = target.with_suffix('.html')
    return target if target.is_file() else None

ATOM = '{http://www.w3.org/2005/Atom}'
SITEMAP = '{http://www.sitemaps.org/schemas/sitemap/0.9}'

class StaticSite(unittest.TestCase):
    def test_content_security(self):
        for rel in PAGES:
            s=(DIST/rel).read_text(); p=parsed(DIST/rel)
            with self.subTest(page=rel):
                self.assertNotIn('/design/prototypes/', s)
                self.assertNotRegex(s, r'<style\b|\sstyle=|\son[a-z]+=')
                self.assertTrue(all(a.get('src') for t,a in p.tags if t=='script'))
                self.assertEqual(len(p.ids),len(set(p.ids)))
    def test_semantics_and_static_completeness(self):
        for rel in PAGES:
            p=parsed(DIST/rel)
            with self.subTest(page=rel):
                self.assertEqual(sum(t=='h1' for t,a in p.tags),1)
                links=[a for t,a in p.tags if t in ('a','button','input','select','textarea')]
                self.assertEqual(links[0].get('href'),'#main')
                self.assertTrue(all('alt' in a for t,a in p.tags if t=='img'))
                self.assertTrue(all('scope' in a for t,a in p.tags if t=='th'))
                self.assertTrue(all('hidden' in a for t,a in p.tags if t=='button'))
                scripts=[a['src'] for t,a in p.tags if t=='script']
                product=product_scripts(scripts)
                self.assertEqual(product, ['/js/site.js'] if rel in ('index.html','docs/getting-started/index.html') else [])
    def test_local_links_and_assets(self):
        for rel in PAGES:
            p=parsed(DIST/rel)
            for tag,a in p.tags:
                for attr in ('href','src'):
                    if attr not in a: continue
                    url=urlsplit(a[attr]); target=None
                    if url.scheme or url.netloc: continue
                    with self.subTest(page=rel,url=a[attr]):
                        self.assertNotEqual(a[attr],'#')
                        target=served(url.path,DIST/rel)
                        self.assertIsNotNone(target,url.path)
                        if url.fragment and target.suffix=='.html':
                            self.assertIn(unquote(url.fragment),parsed(target).ids)
    def test_token_order_and_preloads(self):
        for rel in PAGES:
            p=parsed(DIST/rel)
            with self.subTest(page=rel):
                css=[a['href'] for t,a in p.tags if t=='link' and a.get('rel')=='stylesheet']
                self.assertEqual(css,['/css/tokens.css','/css/system.css','/css/site.css'])
                fonts=[a['href'] for t,a in p.tags if t=='link' and a.get('as')=='font']
                self.assertIn('/fonts/ibm-plex-sans.woff2',fonts)
                self.assertTrue(set(fonts)<={'/fonts/ibm-plex-sans.woff2','/fonts/ibm-plex-mono-400.woff2'})
    def test_design_bans(self):
        for rel in PAGES+['css/system.css','css/site.css']:
            s=(DIST/rel).read_text()
            with self.subTest(file=rel):
                self.assertNotRegex(s,r'font-weight:\s*(?:700|800|900|bold)|font-style:\s*italic|text-transform:\s*uppercase|<(?:i|em)>')
                self.assertNotRegex(s,r'eyebrow|kicker|backdrop-filter|background-clip:\s*text|conic-gradient|data-tilt|edge-hud|marquee')
                self.assertFalse(glyphs_outside_the_subset(s,rel))
                self.assertNotRegex(s,r'@keyframes|animation-name:')
                self.assertNotRegex(s,r'@font-face|font-family:\s*["\']')
    def test_tokens_resolve(self):
        tokens=(DIST/'css/tokens.css').read_text()
        for rel in ['css/system.css','css/site.css']:
            s=(DIST/rel).read_text()
            self.assertFalse(unresolved_tokens(s,tokens),rel)

    def test_token_scope_rejects_a_foreign_sheet_declaration(self):
        system='.example { color: var(--only-in-site); }'
        site=':root { --only-in-site: currentColor; }'
        self.assertEqual(unresolved_tokens(system,''),{'--only-in-site'})
        self.assertFalse(unresolved_tokens(system+site,''))

    def test_owner_requires_the_original_analytics_pair(self):
        for scripts in [[],['/js/site.js']]:
            self.assertEqual(product_scripts(scripts+ANALYTICS),scripts)
            with self.assertRaises(ValueError): product_scripts(scripts)
        for invalid in [[ANALYTICS[0]],[ANALYTICS[1]],list(reversed(ANALYTICS)),ANALYTICS+ANALYTICS]:
            with self.assertRaises(ValueError): product_scripts(invalid)
        reference=(DIST/'docs/language/index.html').read_text()
        snippet=re.search(r'    <!-- Google tag \(gtag.js\).*?    <script src="/js/analytics.js"></script>',reference,re.S).group()
        for rel in PAGES:
            head=(DIST/rel).read_text().split('</head>',1)[0]
            self.assertTrue(head.rstrip().endswith(snippet),rel)

    def test_shared_tokens_own_colors_and_fonts(self):
        for rel in PAGES+['css/system.css','css/site.css']:
            self.assertFalse(unexpected_colors((DIST/rel).read_text(),rel),rel)

    def test_color_exceptions_cannot_escape_their_declaration(self):
        literals=['rgba(255, 255, 255, 0.06)',
                  'rgba(109, 141, 181, 0.45)','rgba(109, 141, 181, 0.14)']
        for rel in ['css/system.css','css/site.css']:
            for literal in literals:
                for selector in ['.other','.cover','.show-grid body']:
                    self.assertTrue(unexpected_colors(selector+' { color: '+literal+'; }',rel))
        bench='.cover { background-image: radial-gradient(circle at 1px 1px, rgba(255, 255, 255, 0.06) 1px, transparent 1.2px); }'
        self.assertFalse(unexpected_colors(bench,'css/site.css'))
        self.assertTrue(unexpected_colors(bench,'css/system.css'))
        self.assertTrue(unexpected_colors(bench.replace('.cover','.other'),'css/site.css'))
        overlay='.show-grid body { background-image: linear-gradient(rgba(109, 141, 181, 0.45) 1px, transparent 1px), linear-gradient(rgba(109, 141, 181, 0.14) 1px, transparent 1px); }'
        self.assertFalse(unexpected_colors(overlay,'css/system.css'))
        self.assertTrue(unexpected_colors(overlay,'css/site.css'))
        self.assertTrue(unexpected_colors(overlay.replace('.show-grid body','.other'),'css/system.css'))
        self.assertTrue(unexpected_colors(overlay.replace('background-image','mask-image'),'css/system.css'))

    def test_shared_motion_encoding_is_retained(self):
        css=(DIST/'css/system.css').read_text()
        for name,delay in [('pitch','0.15s'),('rows','1s'),('len','1.5s'),('wid','1.9s')]:
            self.assertRegex(css,r'\.dim--'+name+r'\s*\{\s*--d:\s*'+re.escape(delay)+r';\s*\}')
        self.assertIn('.js .draw.is-drawn .stroke',css)
        self.assertIn('.js .mark.is-drawn .hit::before',css)
        for token in ['--dur-stroke','--ease-draw','--dur-fade']:self.assertIn('var('+token+')',css)

    def test_published_content_not_truncated(self):
        # Durable content landmarks, without requiring a historical git object
        # in a shallow checkout or prohibiting future unrelated library work.
        required={
            'docs/errors/index.html': ['Block ownership','E00x — CLI invocation',
                'E0xx — lexing and parsing','E1xx — unit system (RFC-001)',
                'E2xx — name resolution','E7xx — pin connection obligations (RFC-002)',
                'E11xx — package resolution (RFC-029)','E12xx — registry interaction (RFC-030)',
                'D00x — residual DRC (RFC-004)','Warnings and errors'],
            'docs/getting-started/index.html': ['Install the compiler','A project is a directory',
                'A first design','What the compiler refuses','Building','Keeping it canonical'],
            'blog/cohdl-0-11-0/index.html': ['A model lives on the land','What a build writes',
                'Where the bodies come from','Get the update'],
            'blog/ai-native-programming-language-for-hardware/index.html': ['Software has crossed the AI-native threshold', 'Hardware is still pointing at pixels', 'A circuit is a graph before it is a drawing', 'The toolchain is part of the language', 'The proof is OpenMicroKbd', 'Start with one command'],
            'blog/cohdl-0-5-0/index.html': ['The compiler writes the board file now', 'A live schematic explorer', 'Dependencies of dependencies', 'Signed and notarized macOS builds', 'Also in this release'],
            'blog/cohdl-0-6-0/index.html': ['A third netlist target: EasyEDA / LCEDA Pro', 'The STM32 and ESP32 catalogs', 'SiFli gets its own scope', 'Smaller things'],
            'blog/cohdl-0-7-0/index.html': ['Subdesigns: typed composition for circuits', 'A joint motor controller, built from blocks', 'Hardened by review', 'CoHDL in Zed'],
            'blog/cohdl-0-7-1/index.html': ['The helper receives one real element', 'Selectors are checked at the call site', 'Get the update'],
            'blog/cohdl-0-8-0/index.html': ['Counts and distances have distinct types', 'Repeat construction with an explicit identity', 'Reusable blocks and bounded evaluation', 'Implementation shipped; language proposal remains provisional', 'Get the update'],
            'blog/cohdl-0-8-1/index.html': ['Malformed input must finish', 'Preserve the facts in source footprints', 'The ICS-43434 opening stays open', 'Get the update'],
            'blog/cohdl-0-9-0/index.html': ['A keepout travels with the module', 'Update the compiler and the ESP32 package', 'What the footprint can guarantee', 'Checked in KiCad', 'Get the update'],
            'blog/cohdl-0-10-0/index.html': ['A binding lives on the part', 'What a build writes', 'Check bindings against the catalog', 'The first bound parts', 'Footprints that turned', 'Get the update'],
            'blog/cohdl-0-12-0/index.html': ['Is it the same circuit?', 'Reading KiCad the way KiCad does', 'The whole design as JSON', 'Two skills for agents', 'Connectors that depend on the board', 'Library parts, not yet published', 'Get the update'],
        }
        for rel,headings in required.items():
            text=(DIST/rel).read_text()
            actual=re.findall(r'<h[23][^>]*>(.*?)</h[23]>',text,re.S)
            for heading in headings: self.assertIn(heading,actual,rel)
        self.assertEqual((DIST/'blog/index.html').read_text().count('<th scope="row">'),len(ALL_POSTS))
        self.assertEqual(len(PHASE4_LANDMARKS),43)
        for rel,marks in PHASE4_LANDMARKS.items():
            page=(DIST/rel).read_text()
            title=unescape(words(re.search(r'<h1[^>]*>(.*?)</h1>',page,re.S).group(1)))
            article=re.search(r'<article[^>]*>(.*)</article>',page,re.S)
            if article:      # its headings, first and last
                found=[unescape(words(h)) for h in re.findall(r'<h2[^>]*>(.*?)</h2>',article.group(1),re.S)]
            elif '<tbody>' in page:      # the record index: its rows, first and last
                found=[unescape(words(h)) for h in re.findall(r'<th scope="row">(.*?)</th>',page,re.S)]
            else:            # the 404: its sentence
                found=[unescape(words(re.search(r'<p class="head__lede t-lead">(.*?)</p>',page,re.S).group(1)))]
            with self.subTest(page=rel):
                self.assertEqual(title,marks[0])
                self.assertEqual([found[0],found[-1]] if len(found)>1 else found,marks[1:])

    def test_glyph_ban_reads_the_body(self):
        page='<head><meta name="description" content="File → Import" /></head><body><p>%s</p></body>'
        self.assertFalse(glyphs_outside_the_subset(page%'File › Import','post.html'))
        self.assertEqual(glyphs_outside_the_subset(page%'File → Import','post.html'),['→'])
        self.assertEqual(glyphs_outside_the_subset('a::after { content: "→" }','css/site.css'),['→'])
        # Code is content; prose is not; Ω only where Y5 leaves it.
        code='<head></head><body><pre><code>a → b</code></pre><p><code>x→y</code> %s</p></body>'
        self.assertFalse(glyphs_outside_the_subset(code%'ok','docs/cli/index.html'))
        self.assertEqual(glyphs_outside_the_subset(code%'a → b','docs/cli/index.html'),['→'])
        self.assertEqual(glyphs_outside_the_subset(code%'10 Ω','docs/cli/index.html'),['Ω'])
        self.assertFalse(glyphs_outside_the_subset(code%'10 Ω','docs/spec/index.html'))
        self.assertEqual(glyphs_outside_the_subset(code%'a → Ω','docs/spec/index.html'),['→'])

    def test_a_post_has_one_name_and_one_date(self):
        # CHECKLIST A3: the h1, the index row, the feed entry and og:title are
        # one string; the title is that string and the site's name; the date in
        # `head`, in the margin and in the index row is one date.
        index=(DIST/'blog/index.html').read_text()
        feed=(DIST/'blog/feed.xml').read_text()
        rows={m.group(2):(m.group(1),words(m.group(3))) for m in re.finditer(
            r'<td class="when"><time datetime="([^"]+)">[^<]+</time></td>\s*<th scope="row"><a href="/blog/([^/"]+)/">(.*?)</a></th>',index,re.S)}
        entries={m.group(2):words(m.group(1)) for m in re.finditer(
            r'<entry>\s*<title>(.*?)</title>.*?<id>https://cohdl.org/blog/([^/<]+)/</id>',feed,re.S)}
        self.assertLessEqual(set(POSTS),set(ALL_POSTS))
        self.assertEqual(sorted(rows),ALL_POSTS)
        self.assertEqual(sorted(entries),ALL_POSTS)
        for slug in ALL_POSTS:
            text=(DIST/f'blog/{slug}/index.html').read_text()
            with self.subTest(post=slug):
                name=words(re.search(r'<h1[^>]*>(.*?)</h1>',text,re.S).group(1))
                self.assertEqual(rows[slug][1],name)
                self.assertEqual(entries[slug],name)
                self.assertEqual(re.search(r'property="og:title"\s+content="([^"]*)"',text).group(1),name)
                self.assertEqual(re.search(r'<title>(.*?)</title>',text,re.S).group(1),name+' — CoHDL')
                self.assertRegex(text,r'<link\s+rel="canonical"\s+href="https://cohdl.org/blog/%s/"\s*/>'%slug)
                stamp=re.search(r'property="article:published_time" content="(\d{4}-\d{2}-\d{2})T',text).group(1)
                fact=re.search(r'<dt>Published</dt>\s*<dd><time datetime="([^"]+)">',text).group(1)
                self.assertEqual((stamp,rows[slug][0]),(fact,fact))

    def test_the_index_counts_its_posts(self):
        # CHECKLIST A7: the number its lede writes, its rows and the feed's
        # entries are one number, and every Published cell is a time.
        index=(DIST/'blog/index.html').read_text()
        feed=(DIST/'blog/feed.xml').read_text()
        number=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve',
                'thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty']
        lede=words(re.search(r'<p class="head__lede t-lead">(.*?)</p>',index,re.S).group(1))
        written=re.search(r'(\w+) posts since',lede).group(1).lower()
        rows=index.count('<th scope="row">')
        self.assertEqual((number.index(written),feed.count('<entry>'),len(ALL_POSTS)),(rows,rows,rows))
        cells=re.findall(r'<td class="when">(.*?)</td>',index,re.S)
        self.assertEqual(len(cells),rows)
        for cell in cells:
            self.assertRegex(cell,r'^<time datetime="\d{4}-\d{2}-\d{2}">\d{1,2} [A-Z][a-z]+ \d{4}</time>$')

    def test_guide_manifest_and_line_numbers(self):
        # Its text: the build's syntax spans stand between a name and its version.
        s=re.sub(r'<span class="\w+">|</span>','',(DIST/'docs/getting-started/index.html').read_text())
        self.assertEqual(s.count('std = "0.3.0"'),1)
        for pin in ['connectors = "0.5.5"','led = "0.2.3"','passive = "1.3.4"']:
            self.assertIn(pin,s)
        self.assertIn('blinky-models.json (3 3D model files',s)
        self.assertIn('4 fetched from the registry',s)
        self.assertIn('src/main.cohdl:6:39',s)
        self.assertIn('src/main.cohdl:4:5',s)
        self.assertEqual(s.count('curl -fsSL https://raw.githubusercontent.com/conol-ai/cohdl/main/install.sh | sh'),1)
    def test_body_still_has_alpha_declared_size_and_bounded_payload(self):
        import struct
        data=(DIST/'img/footprints/SOP8P65X490X110N.webp').read_bytes()
        self.assertEqual(data[:4],b'RIFF')
        self.assertEqual(data[8:12],b'WEBP')
        chunks={}; offset=12
        while offset+8<=len(data):
            size=struct.unpack('<I',data[offset+4:offset+8])[0]
            chunks[data[offset:offset+4]]=data[offset+8:offset+8+size]
            offset+=8+size+(size & 1)
        self.assertIn(b'VP8X',set(chunks))
        self.assertIn(b'ALPH',set(chunks))
        extended=chunks[b'VP8X']
        self.assertEqual(extended[0] & 0x10,0x10,'the still must preserve alpha')
        self.assertEqual((int.from_bytes(extended[4:7],'little')+1,
                          int.from_bytes(extended[7:10],'little')+1),(1400,829))
        self.assertLessEqual(len(data),65536,'landing-page still payload budget')

    def test_land_geometry_is_generated(self):
        actual=subprocess.check_output(['node','site/tools/gen-land.mjs'],cwd=ROOT,text=True).strip()
        home=(DIST/'index.html').read_text()
        svg=re.search(r'<svg class="land".*?</svg>',home,re.S).group()
        self.assertEqual(svg,actual)

    # ---- what the build could get wrong that a hand-written page could not

    def test_the_named_pages_and_assets_are_all_built(self):
        self.assertLessEqual({f'blog/{slug}/index.html' for slug in POSTS}|set(PHASE4_LANDMARKS),set(PAGES))
        self.assertLessEqual({'index.html','docs/index.html','docs/errors/index.html','docs/getting-started/index.html',
                              'blog/index.html'},set(PAGES))
        self.assertGreaterEqual(len(PAGES),59)
        built={p.relative_to(DIST).as_posix() for p in DIST.rglob('*') if p.is_file()}
        source=ROOT/'site/public'
        assets={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file()}
        self.assertGreaterEqual(len(assets),26)
        self.assertFalse([a for a in assets if a.endswith(('.html','.xml'))],'a page is built, never copied from public/')
        self.assertEqual(built,assets|set(PAGES)|{'sitemap.xml','blog/feed.xml'})
        for rel in assets:
            self.assertEqual((DIST/rel).read_bytes(),(source/rel).read_bytes(),rel)

    def test_no_template_or_front_matter_is_left(self):
        for rel in PAGES+['sitemap.xml','blog/feed.xml']:
            s=(DIST/rel).read_text(encoding='utf-8')
            outside=re.sub(r'<(pre|code)\b.*?</\1>','',s,flags=re.S)
            with self.subTest(file=rel):
                self.assertTrue(s.startswith('<!doctype html>\n' if rel.endswith('.html') else '<?xml version="1.0"'))
                self.assertNotRegex(outside,r'\{\{|\}\}|\{%|%\}|\{#')
                self.assertNotRegex(outside,r'\[object Object\]|="undefined"|="null"|>undefined<|>null<|Invalid Date')
                self.assertNotRegex(outside,r'&amp;(?:amp|lt|gt|quot|#x27|#39);','escaped twice')
                self.assertNotRegex(s.split('</head>')[0] if rel.endswith('.html') else '',r'content=""|href=""')

    def test_theme_and_font_preloads(self):
        mono=0
        for rel in PAGES:
            p=parsed(DIST/rel)
            with self.subTest(page=rel):
                self.assertEqual([a['content'] for t,a in p.tags if t=='meta' and a.get('name')=='theme-color'],['#0e0f11'])
                self.assertEqual([a['href'] for t,a in p.tags if t=='link' and a.get('rel')=='icon'],['/favicon.svg'])
                fonts=[a for t,a in p.tags if t=='link' and a.get('rel')=='preload']
                self.assertTrue(all(a.get('as')=='font' and a.get('type')=='font/woff2' and 'crossorigin' in a for a in fonts))
                names=[a['href'] for a in fonts]
                self.assertIn(names,[['/fonts/ibm-plex-sans.woff2'],['/fonts/ibm-plex-sans.woff2','/fonts/ibm-plex-mono-400.woff2']])
                mono+=len(names)==2
                self.assertNotRegex((DIST/rel).read_text(encoding='utf-8'),r'css/(?:style|prose|home|hiring)\.css')
        # Home, getting started and every post set code above the fold.
        self.assertEqual(mono,2+len(ALL_POSTS))
        self.assertEqual(sorted(p.name for p in (DIST/'css').iterdir()),['site.css','system.css','tokens.css'])

    def test_assets_named_in_css_and_srcset(self):
        for sheet in ['tokens','system','site']:
            css=(DIST/f'css/{sheet}.css').read_text(encoding='utf-8')
            for url in re.findall(r'url\(\s*["\']?([^"\')]+)',css):
                with self.subTest(sheet=sheet,url=url):
                    if url.startswith('data:'): continue
                    self.assertTrue((DIST/url.lstrip('/') if url.startswith('/') else DIST/'css'/url).resolve().is_file())
        for rel in PAGES:
            for tag,a in parsed(DIST/rel).tags:
                for candidate in (a.get('srcset') or '').split(','):
                    if candidate.strip():
                        self.assertIsNotNone(served(candidate.split()[0]),(rel,candidate))

    def test_canonical_and_social_addresses_are_the_route(self):
        for rel in PAGES:
            p=parsed(DIST/rel); url=ORIGIN+route(rel)
            canonical=[a['href'] for t,a in p.tags if t=='link' and a.get('rel')=='canonical']
            social=[a['content'] for t,a in p.tags if t=='meta' and a.get('property')=='og:url']
            robots=[a['content'] for t,a in p.tags if t=='meta' and a.get('name')=='robots']
            with self.subTest(page=rel):
                if rel=='404.html':
                    self.assertEqual((canonical,social,robots),([],[],['noindex']))
                    # Served at any depth: nothing in it may be relative.
                    for tag,a in p.tags:
                        for attr in ('href','src'):
                            if attr in a: self.assertRegex(a[attr],r'^(?:/(?!/)|#|https://)')
                    continue
                self.assertEqual((canonical,social,robots),([url],[url],[]))
                for tag,a in p.tags:
                    if tag=='meta' and (a.get('property')=='og:image' or a.get('name')=='twitter:image'):
                        self.assertTrue(a['content'].startswith(ORIGIN+'/'))
                        self.assertIsNotNone(served(a['content'][len(ORIGIN):]),a['content'])

    def test_absolute_links_to_this_site_land(self):
        seen=0
        for rel in PAGES:
            for tag,a in parsed(DIST/rel).tags:
                url=urlsplit(a.get('href') or '')
                if url.netloc not in ('cohdl.org','www.cohdl.org'): continue
                seen+=1
                target=served(url.path or '/')
                self.assertIsNotNone(target,(rel,a['href']))
                if url.fragment: self.assertIn(unquote(url.fragment),parsed(target).ids)
        self.assertGreaterEqual(seen,58)      # the canonicals, at least

    # The Registry's plural addresses under a package answer JSON; its reader's
    # page is /package/NAME.
    def test_links_to_the_registry_open_its_pages(self):
        plural=set()
        for rel in PAGES:
            for tag,a in parsed(DIST/rel).tags:
                url=urlsplit(a.get('href') or '')
                if tag!='a' or url.netloc!='registry.cohdl.org': continue
                self.assertEqual(url.scheme,'https',(rel,a['href']))
                if url.path.startswith('/packages/'): plural.add((rel.split('/')[1],url.path[len('/packages/'):]))
                else: self.assertRegex(url.path,r'^/?$|^/(?:packages|docs|account|request)$|^/package/(?:@[\w-]+/)?[\w-]+$',(rel,a['href']))
        self.assertEqual(plural,set())

    def test_every_page_is_reached_from_home(self):
        reached,queue=set(),['index.html']
        while queue:
            rel=queue.pop()
            if rel in reached: continue
            reached.add(rel)
            for tag,a in parsed(DIST/rel).tags:
                url=urlsplit(a.get('href') or '')
                if tag=='a' and not url.netloc and not url.scheme and url.path:
                    target=served(url.path)
                    if target and target.suffix=='.html': queue.append(target.relative_to(DIST).as_posix())
        self.assertEqual(set(PAGES)-reached,{'404.html'})

    def test_a_post_starts_under_its_title_and_shows_its_scrollbar(self):
        css=(DIST/'css/site.css').read_text(encoding='utf-8')
        # One rule places a post's article. The docs pages' own is `.prose`, beside their sidebar.
        self.assertEqual(re.findall(r'\.page--post > \.prose \{([^}]*)\}',css),[' grid-column: 1 / span 9; '])
        self.assertRegex(css,r'(?m)^\.prose \{\s*grid-column: 4 / span 7;\s*max-width: var\(--measure\);\s*\}')
        # Nothing takes the post out of the rule that lets a code figure show its longest line.
        self.assertRegex(css,r'(?m)^\.page > \.prose > \.code \{\s*width: max-content;')
        self.assertRegex(css,r'\.page \.code pre::-webkit-scrollbar-thumb \{\s*background: var\(--scrollbar\);')

    def test_code_samples_are_coloured(self):
        # The build adds the spans (site/highlight.mjs). If that step is lost the pages
        # still read well and nothing else here would say so.
        css=(DIST/'css/system.css').read_text(encoding='utf-8')
        for role,colour in {'k':'cu-hi','t':'tx','u':'warn','s':'ok','c':'tx-2','e':'bad','p':'tx-3','sec':'tx-2'}.items():
            self.assertRegex(css,r'(?m)^\.%s \{\s*color: var\(--%s\);'%(role,colour))
        def samples(rel):
            return re.findall(r'<pre\b[^>]*><code>(.*?)</code></pre>',(DIST/rel).read_text(encoding='utf-8'),re.S)
        coloured={rel:[bool(re.search(r'<span class="(?:k|t|u|s|c|e|sec)">',code)) for code in samples(rel)] for rel in PAGES}
        # A post whose samples are all shell, output and JSON; then TOML, CSV, Lua, a diagnostic, a record.
        for rel,span in [('blog/cohdl-0-12-0/index.html','<span class="p">$ </span><span class="k">cohdl</span> check-schematic'),
                         ('blog/cohdl-0-12-0/index.html','"schema_version": <span class="u">1</span>'),
                         ('docs/getting-started/index.html','<span class="sec">[package]</span>\nname = <span class="s">"blinky"</span>'),
                         ('docs/getting-started/index.html','<span class="sec">Manufacturer,Comment,Designator,Footprint</span>'),
                         ('docs/editors/index.html','<span class="k">function</span>()'),
                         ('docs/errors/index.html','<span class="e">error[E110]</span>'),
                         ('docs/rfcs/rfc-013-layout-constraint/index.html','<span class="k">design</span> <span class="t">SensorNode</span>')]:
            self.assertIn(span,'\n'.join(samples(rel)),rel)
        # Every sample of these posts and of the guides has colour; nine in the records are
        # trees, diagrams, tables and pseudocode, and say `text`. A later post may hold such a one.
        for rel in PAGES:
            s=(DIST/rel).read_text(encoding='utf-8')
            self.assertEqual(len(coloured[rel]),s.count('<pre'),rel)
            self.assertNotIn('data-lang',s,rel)
            later=rel.startswith('blog/') and rel!='blog/index.html' and rel.split('/')[1] not in POSTS
            if not rel.startswith('docs/rfcs/') and not later: self.assertTrue(all(coloured[rel]),rel)
        self.assertEqual(sum(not c for rel in PAGES if rel.startswith('docs/rfcs/') for c in coloured[rel]),9)

    def test_the_footer_ends_with_the_discord_invite(self):
        invite=('<a href="https://discord.gg/cyXs4rytY9" target="_blank" rel="noopener noreferrer" '
                'aria-label="Join on Discord (opens in a new tab)">Join on Discord</a>')
        for rel in PAGES:
            s=(DIST/rel).read_text(encoding='utf-8')
            with self.subTest(page=rel):
                foot=re.findall(r'<footer class="foot">.*?</footer>',s,re.S)
                self.assertEqual(len(foot),1)
                nav=re.search(r'<nav aria-label="Footer">(.*?)</nav>',foot[0],re.S).group(1)
                self.assertTrue(nav.rstrip().endswith(invite))
                self.assertEqual(foot[0].count('discord.gg'),1)
                self.assertNotIn('discord.gg',re.search(r'<header\b[^>]*\bmast\b.*?</header>',s,re.S).group())

    def test_sidebar_and_article_agree(self):
        for rel in PAGES:
            s=(DIST/rel).read_text(encoding='utf-8')
            aside=re.search(r'<nav class="aside".*?</nav>',s,re.S)
            if not aside: continue
            listed=re.findall(r'<li><a href="#([^"]+)">',aside.group())
            article=re.search(r'<article class="prose">(.*)</article>',s,re.S).group(1)
            with self.subTest(page=rel):
                self.assertEqual(listed,re.findall(r'<h2 id="([^"]+)"',article))
                self.assertEqual(len(listed),len(re.findall(r'<h2\b',article)))
                current=re.findall(r'<a href="([^"]+)" aria-current="true">',aside.group())
                self.assertEqual(current,[route(rel)] if 'aria-label="Documentation"' in aside.group() else [])

    def test_the_feed(self):
        feed=ET.parse(DIST/'blog/feed.xml').getroot()
        self.assertEqual(feed.tag,ATOM+'feed')
        self.assertEqual(feed.findtext(ATOM+'id'),ORIGIN+'/blog/feed.xml')
        self.assertEqual({(l.get('rel'),l.get('type'),l.get('href')) for l in feed.findall(ATOM+'link')},
                         {('alternate','text/html',ORIGIN+'/blog/'),('self','application/atom+xml',ORIGIN+'/blog/feed.xml')})
        entries=feed.findall(ATOM+'entry')
        self.assertEqual(sorted(e.findtext(ATOM+'id') for e in entries),[f'{ORIGIN}/blog/{slug}/' for slug in ALL_POSTS])
        stamp=r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z'
        for e in entries:
            self.assertEqual(e.find(ATOM+'link').get('href'),e.findtext(ATOM+'id'))
            self.assertRegex(e.findtext(ATOM+'published'),f'^{stamp}$')
            self.assertGreaterEqual(e.findtext(ATOM+'updated'),e.findtext(ATOM+'published'))
            self.assertTrue(e.findtext(ATOM+'title').strip() and e.findtext(ATOM+'summary').strip())
        published=[e.findtext(ATOM+'published') for e in entries]
        self.assertEqual(published,sorted(published,reverse=True))
        self.assertEqual(feed.findtext(ATOM+'updated'),max(e.findtext(ATOM+'updated') for e in entries))
        # Four releases were published at one instant; their order is written down, not left to the sort.
        slugs=[e.findtext(ATOM+'id').split('/')[-2] for e in entries]
        tied=['cohdl-0-9-0','cohdl-0-8-1','cohdl-0-8-0','cohdl-0-7-1']
        self.assertEqual([slug for slug in slugs if slug in tied],tied)
        rows=re.findall(r'<th scope="row"><a href="/blog/([^/"]+)/">',(DIST/'blog/index.html').read_text(encoding='utf-8'))
        self.assertEqual(rows,slugs)

    def test_the_sitemap_is_the_indexable_pages(self):
        root=ET.parse(DIST/'sitemap.xml').getroot()
        self.assertEqual(root.tag,SITEMAP+'urlset')
        locs=[u.findtext(SITEMAP+'loc') for u in root]
        self.assertEqual(len(locs),len(set(locs)))
        self.assertEqual(sorted(locs),sorted(ORIGIN+route(rel) for rel in PAGES if rel!='404.html'))
        updated={e.findtext(ATOM+'id'):e.findtext(ATOM+'updated')[:10] for e in ET.parse(DIST/'blog/feed.xml').getroot().findall(ATOM+'entry')}
        updated[ORIGIN+'/blog/']=max(updated.values())
        for u in root:
            loc=u.findtext(SITEMAP+'loc')
            self.assertEqual(u.findtext(SITEMAP+'lastmod'),updated.get(loc),loc)
            self.assertTrue(0<float(u.findtext(SITEMAP+'priority'))<=1,loc)
if __name__=='__main__': unittest.main(verbosity=2)
