"""Static-site contract checks. stdlib only: python3 site/tools/test_static.py."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import re
import subprocess
import unittest
ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / 'site/public'
PAGES = ['index.html', 'docs/index.html', 'docs/errors/index.html',
         'docs/getting-started/index.html', 'blog/index.html', 'blog/cohdl-0-11-0/index.html']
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
                self.assertEqual(scripts, ['/js/site.js'] if rel in ('index.html','docs/getting-started/index.html') else [])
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
                self.assertNotRegex(s,r'[→←✓◆•Ω]')
                self.assertNotRegex(s,r'@keyframes|animation-name:')
                self.assertNotRegex(s,r'@font-face|font-family:\s*["\']')
    def test_tokens_resolve(self):
        tokens=(PUBLIC/'css/tokens.css').read_text()
        for rel in ['css/system.css','css/site.css']:
            s=(PUBLIC/rel).read_text()
            used=set(re.findall(r'var\((--[\w-]+)',s))
            defined=set(re.findall(r'(--[\w-]+)\s*:', tokens+s+(PUBLIC/'css/site.css').read_text()))
            self.assertFalse(used-defined, f'{rel}: {used-defined}')
    def test_shared_tokens_own_colors_and_fonts(self):
        for rel in PAGES+['css/system.css','css/site.css']:
            text=(PUBLIC/rel).read_text()
            # These are the contract's sole literal exceptions.
            text=re.sub(r'<meta name="theme-color" content="#[0-9a-f]+" />','',text)
            text=re.sub(r'rgba\(255, 255, 255, 0\.06\)','',text)
            text=re.sub(r'rgba\(109, 141, 181, 0\.(?:45|14)\)','',text)
            self.assertNotRegex(text,r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|oklch\(',rel)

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
        }
        for rel,headings in required.items():
            text=(PUBLIC/rel).read_text()
            actual=re.findall(r'<h[23][^>]*>(.*?)</h[23]>',text,re.S)
            for heading in headings: self.assertIn(heading,actual,rel)
        self.assertEqual((PUBLIC/'blog/index.html').read_text().count('<th scope="row">'),10)

    def test_guide_manifest_and_line_numbers(self):
        s=(PUBLIC/'docs/getting-started/index.html').read_text()
        self.assertEqual(s.count('std = "0.3.0"'),1)
        for pin in ['connectors = "0.5.5"','led = "0.2.3"','passive = "1.3.4"']:
            self.assertIn(pin,s)
        self.assertIn('blinky-models.json (3 3D model files',s)
        self.assertIn('4 fetched from the registry',s)
        self.assertIn('src/main.cohdl:6:39',s)
        self.assertIn('src/main.cohdl:4:5',s)
    def test_body_still_is_opaque_and_has_the_declared_size(self):
        import struct
        data=(PUBLIC/'img/footprints/SOP8P65X490X110N.webp').read_bytes()
        self.assertEqual(data[:4],b'RIFF')
        self.assertEqual(data[8:16],b'WEBPVP8L')
        bits=struct.unpack('<I',data[21:25])[0]
        self.assertEqual(((bits & 0x3fff)+1, ((bits >> 14) & 0x3fff)+1),(1400,829))
        self.assertEqual((bits >> 28) & 1,0, 'flatten alpha before WebP encoding')

    def test_land_geometry_is_generated(self):
        actual=subprocess.check_output(['node','design/benchmark/tools/gen-land.mjs'],cwd=ROOT,text=True).strip()
        home=(PUBLIC/'index.html').read_text()
        svg=re.search(r'<svg class="land".*?</svg>',home,re.S).group()
        self.assertEqual(svg,actual)
if __name__=='__main__': unittest.main(verbosity=2)
