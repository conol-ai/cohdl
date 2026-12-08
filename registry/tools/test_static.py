#!/usr/bin/env python3
"""Static registry gates; runtime fidelity/density lives in verify.mjs."""
import hashlib
import pathlib
import re
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / 'registry/src/ui'
NEW = ['registry.css', 'registry-pages.tsx', 'parts-table.tsx', 'land-drawing.tsx', 'index-model.ts']
class RegistryStatic(unittest.TestCase):
    def test_shared_sheet_unchanged(self):
        sheet=(ROOT/'site/public/css/system.css').read_text()
        self.assertEqual(sheet.count('  --ratio: 1;'), 1)
        frozen=sheet.replace('  --ratio: 1;\n', '').replace('/css/tokens.css', '/site/public/css/tokens.css')
        self.assertEqual(hashlib.sha256(frozen.encode()).hexdigest(), '19172a6a170a0dccf8706f67bffc825d9717dc4cc068924339557b324721ae15')
        self.assertEqual(hashlib.sha256((ROOT/'site/public/css/tokens.css').read_bytes()).hexdigest(), 'cdbbf2ece7149799e03779a0856dd6769f1002fc1d01698230bf753c9fd4a267')
    def test_import_order(self):
        css = re.findall(r'import "([^"]+\.css)"', (UI/'main.tsx').read_text())
        self.assertEqual(css, ['../../../site/public/css/tokens.css','../../../site/public/css/system.css','./registry.css'])
    def test_new_surface_has_no_colour_or_font_literals(self):
        for file in NEW:
            s=(UI/file).read_text()
            self.assertFalse(re.search(r'#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(|\boklch\(',s),file)
            self.assertNotIn('@font-face',s,file)
            self.assertFalse(re.search(r'font-family:\s*(?!var\()[\w"\']',s),file)
    def test_new_css_bans(self):
        s=(UI/'registry.css').read_text()
        for bad in [r'border-radius\s*:',r'border-(top|bottom)\s*:',r'@keyframes',r'animation\s*:',r'backdrop-filter',r'(?:linear|radial)-gradient',r'text-transform:\s*uppercase',r'font-style:\s*italic']:
            self.assertFalse(re.search(bad,s),bad)
        self.assertEqual(set(re.findall(r'@media[^{]*?(?:max|min)-width:\s*([\d.]+rem)',s)),{'47rem','68rem'})
    def test_body_payload(self):
        b=(ROOT/'registry/public/img/SOP8P65X490X110N.webp').read_bytes()
        self.assertLessEqual(len(b),65536)
        self.assertIn(b'VP8X',b);self.assertIn(b'ALPH',b)
        self.assertEqual(hashlib.sha256(b).digest(),hashlib.sha256((ROOT/'site/public/img/footprints/SOP8P65X490X110N.webp').read_bytes()).digest())
    def test_no_inline_scripts_or_remote_fonts(self):
        s=(ROOT/'registry/index.html').read_text()
        for tag in re.findall(r'<script\b[^>]*>',s):self.assertRegex(tag,r'\bsrc=')
        self.assertNotIn('fonts.googleapis',s)
        self.assertIn('content="#0e0f11"',s)
    def test_viewer_is_lazy(self):
        s=(UI/'registry-pages.tsx').read_text()
        self.assertIn('React.lazy(() => import("./viewer3d"))',s)
        self.assertNotRegex(s,r'import\s+[^\n]+from\s+[\'"](?:three|\./viewer3d)')
    def test_no_js_drawing_opt_in(self):
        s=(UI/'land-drawing.tsx').read_text()
        self.assertIn('threshold: 0.45',s)
        self.assertIn('observer.disconnect()',s)
        self.assertIn('prefers-reduced-motion: reduce',s)
        self.assertNotIn('dangerouslySetInnerHTML',s)
if __name__=='__main__':unittest.main(verbosity=2)
