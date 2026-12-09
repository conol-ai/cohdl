"""Static-site contract checks. stdlib only: python3 site/tools/test_static.py."""
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urlsplit, unquote
import re
import subprocess
import unittest
ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / 'site/public'
POSTS = ['ai-native-programming-language-for-hardware', 'cohdl-0-5-0', 'cohdl-0-6-0',
         'cohdl-0-7-0', 'cohdl-0-7-1', 'cohdl-0-8-0', 'cohdl-0-8-1', 'cohdl-0-9-0',
         'cohdl-0-10-0', 'cohdl-0-11-0']
# CHECKLIST W6: every page of the tree, found by walking it, not a list of some.
PAGES = sorted(str(p.relative_to(PUBLIC)) for p in PUBLIC.rglob('*.html'))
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
class StaticSite(unittest.TestCase):
    def test_content_security(self):
        for rel in PAGES:
            s=(PUBLIC/rel).read_text(); p=Page(s)
            with self.subTest(page=rel):
                self.assertNotIn('/design/prototypes/', s)
                self.assertNotRegex(s, r'<style\b|\sstyle=|\son[a-z]+=')
                self.assertTrue(all(a.get('src') for t,a in p.tags if t=='script'))
                self.assertEqual(len(p.ids),len(set(p.ids)))
    def test_semantics_and_static_completeness(self):
        for rel in PAGES:
            p=Page((PUBLIC/rel).read_text())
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
            p=Page((PUBLIC/rel).read_text())
            for tag,a in p.tags:
                for attr in ('href','src'):
                    if attr not in a: continue
                    url=urlsplit(a[attr]); target=None
                    if url.scheme or url.netloc: continue
                    with self.subTest(page=rel,url=a[attr]):
                        self.assertNotEqual(a[attr],'#')
                        target=PUBLIC/unquote(url.path).lstrip('/') if url.path else PUBLIC/rel
                        if target.is_dir(): target=target/'index.html'
                        if not target.exists() and target.suffix=='': target=target.with_suffix('.html')
                        self.assertTrue(target.is_file(),str(target))
                        if url.fragment and target.suffix=='.html':
                            self.assertIn(unquote(url.fragment),Page(target.read_text()).ids)
    def test_token_order_and_preloads(self):
        for rel in PAGES:
            p=Page((PUBLIC/rel).read_text())
            with self.subTest(page=rel):
                css=[a['href'] for t,a in p.tags if t=='link' and a.get('rel')=='stylesheet']
                self.assertEqual(css,['/css/tokens.css','/css/system.css','/css/site.css'])
                fonts=[a['href'] for t,a in p.tags if t=='link' and a.get('as')=='font']
                self.assertIn('/fonts/ibm-plex-sans.woff2',fonts)
                self.assertTrue(set(fonts)<={'/fonts/ibm-plex-sans.woff2','/fonts/ibm-plex-mono-400.woff2'})
    def test_design_bans(self):
        for rel in PAGES+['css/system.css','css/site.css']:
            s=(PUBLIC/rel).read_text()
            with self.subTest(file=rel):
                self.assertNotRegex(s,r'font-weight:\s*(?:700|800|900|bold)|font-style:\s*italic|text-transform:\s*uppercase|<(?:i|em)>')
                self.assertNotRegex(s,r'eyebrow|kicker|backdrop-filter|background-clip:\s*text|conic-gradient|data-tilt|edge-hud|marquee')
                self.assertFalse(glyphs_outside_the_subset(s,rel))
                self.assertNotRegex(s,r'@keyframes|animation-name:')
                self.assertNotRegex(s,r'@font-face|font-family:\s*["\']')
    def test_tokens_resolve(self):
        tokens=(PUBLIC/'css/tokens.css').read_text()
        for rel in ['css/system.css','css/site.css']:
            s=(PUBLIC/rel).read_text()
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
        reference=(PUBLIC/'docs/language/index.html').read_text()
        snippet=re.search(r'    <!-- Google tag \(gtag.js\).*?    <script src="/js/analytics.js"></script>',reference,re.S).group()
        for rel in PAGES:
            head=(PUBLIC/rel).read_text().split('</head>',1)[0]
            self.assertTrue(head.rstrip().endswith(snippet),rel)

    def test_shared_tokens_own_colors_and_fonts(self):
        for rel in PAGES+['css/system.css','css/site.css']:
            self.assertFalse(unexpected_colors((PUBLIC/rel).read_text(),rel),rel)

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
        css=(PUBLIC/'css/system.css').read_text()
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
        }
        for rel,headings in required.items():
            text=(PUBLIC/rel).read_text()
            actual=re.findall(r'<h[23][^>]*>(.*?)</h[23]>',text,re.S)
            for heading in headings: self.assertIn(heading,actual,rel)
        self.assertEqual((PUBLIC/'blog/index.html').read_text().count('<th scope="row">'),10)
        self.assertEqual(len(PHASE4_LANDMARKS),43)
        for rel,marks in PHASE4_LANDMARKS.items():
            page=(PUBLIC/rel).read_text()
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
        index=(PUBLIC/'blog/index.html').read_text()
        feed=(PUBLIC/'blog/feed.xml').read_text()
        rows={m.group(2):(m.group(1),words(m.group(3))) for m in re.finditer(
            r'<td class="when"><time datetime="([^"]+)">[^<]+</time></td>\s*<th scope="row"><a href="/blog/([^/"]+)/">(.*?)</a></th>',index,re.S)}
        entries={m.group(2):words(m.group(1)) for m in re.finditer(
            r'<entry>\s*<title>(.*?)</title>.*?<id>https://cohdl.org/blog/([^/<]+)/</id>',feed,re.S)}
        self.assertEqual(sorted(rows),sorted(POSTS))
        self.assertEqual(sorted(entries),sorted(POSTS))
        for slug in POSTS:
            text=(PUBLIC/f'blog/{slug}/index.html').read_text()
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
        index=(PUBLIC/'blog/index.html').read_text()
        feed=(PUBLIC/'blog/feed.xml').read_text()
        number=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve',
                'thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty']
        lede=words(re.search(r'<p class="head__lede t-lead">(.*?)</p>',index,re.S).group(1))
        written=re.search(r'(\w+) posts since',lede).group(1).lower()
        rows=index.count('<th scope="row">')
        self.assertEqual((number.index(written),feed.count('<entry>'),len(POSTS)),(rows,rows,rows))
        cells=re.findall(r'<td class="when">(.*?)</td>',index,re.S)
        self.assertEqual(len(cells),rows)
        for cell in cells:
            self.assertRegex(cell,r'^<time datetime="\d{4}-\d{2}-\d{2}">\d{1,2} [A-Z][a-z]+ \d{4}</time>$')

    def test_guide_manifest_and_line_numbers(self):
        s=(PUBLIC/'docs/getting-started/index.html').read_text()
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
        data=(PUBLIC/'img/footprints/SOP8P65X490X110N.webp').read_bytes()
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
        home=(PUBLIC/'index.html').read_text()
        svg=re.search(r'<svg class="land".*?</svg>',home,re.S).group()
        self.assertEqual(svg,actual)
if __name__=='__main__': unittest.main(verbosity=2)
