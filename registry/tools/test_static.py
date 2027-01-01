#!/usr/bin/env python3
"""Static registry gates; runtime fidelity/density lives in verify.mjs."""
import hashlib
import pathlib
import re
import sys
import unittest
TOOLS = pathlib.Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import class_coverage
ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / 'registry/src/ui'
# Tightly scoped exceptions for literal-colour checks (R4): physical neutral
# white scene lighting in the lazy 3D viewer, never a UI or drawing colour.
ALLOWED_HEX_LINES = {
    'viewer3d.tsx': {
        'const SCENE_LIGHT_WHITE = 0xffffff;',
    },
}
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
    def test_shell_does_not_choose_a_stylesheet(self):
        # L1. The side door was six lines: a path test, a wrapper class, two
        # `?url` imports, an effect appending `link`s, and a rule in each
        # sheet. Until the old sheet is deleted (L6) its own scope line is
        # the one hit that is right; once it is gone, nothing is.
        hits = []
        for file in sorted(UI.rglob('*')):
            if not file.is_file() or file.suffix not in {'.ts', '.tsx', '.css'}: continue
            for number, line in enumerate(file.read_text().splitlines(), 1):
                if re.search(r'legacy-page|\.css\?url|createElement\(.(link|style)', line):
                    hits.append(f'{file.relative_to(UI)}:{number}')
        self.assertEqual(hits, ['styles.css:2'] if (UI/'styles.css').exists() else [])
        self.assertNotIn('pathname', (UI/'registry-pages.tsx').read_text())
    def test_one_file_imports_css(self):
        # L2: T5 with the rest of the tree included.
        found = []
        for file in sorted(UI.rglob('*')):
            if not file.is_file() or file.suffix not in {'.ts', '.tsx'}: continue
            for line in file.read_text().splitlines():
                if re.match(r'import\b.*\.css', line): found.append((str(file.relative_to(UI)), line))
        self.assertEqual(found, [('main.tsx', f'import "{sheet}";') for sheet in
            ['../../../site/public/css/tokens.css', '../../../site/public/css/system.css', './registry.css']])
    def test_new_surface_has_no_colour_or_font_literals(self):
        # R4: scan every TS, TSX, and CSS file under registry/src/ui, including
        # lazy modules and Three.js hexadecimal colour literals.
        colour_re = re.compile(r'#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(|\boklch\(|\b0x[0-9a-fA-F]{6}\b')
        font_re = re.compile(r'font-family:\s*(?!var\()[\w"\']')
        for file in sorted(UI.rglob('*')):
            if not file.is_file() or file.suffix not in {'.ts', '.tsx', '.css'}:
                continue
            rel = str(file.relative_to(UI))
            allowed = ALLOWED_HEX_LINES.get(rel, set())
            for lineno, line in enumerate(file.read_text(encoding='utf-8').splitlines(), 1):
                stripped = line.strip()
                if stripped in allowed:
                    continue
                # Ignore pure single-line comments that quote documentation/tokens.
                if stripped.startswith('//'):
                    continue
                self.assertFalse(colour_re.search(line), f'{rel}:{lineno}: {stripped}')
                self.assertNotIn('@font-face', line, f'{rel}:{lineno}')
                self.assertFalse(font_re.search(line), f'{rel}:{lineno}: {stripped}')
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
    def test_error_state_uses_design_5_15(self):
        s = (UI / 'registry.css').read_text()
        self.assertRegex(s, r'\.error\s*\{[^}]*box-shadow:\s*inset 0 2px 0 var\(--bad\)')
        self.assertRegex(s, r'\.error\s*>\s*h2\s*\{[^}]*color:\s*var\(--bad\)')
        self.assertRegex(s, r'\.error\s*>\s*h2\s*\{[^}]*font-size:\s*var\(--sub-size\)')
    def test_class_coverage(self):
        errors, _, _ = class_coverage.audit()
        self.assertEqual(errors, [], '\n'.join(errors))
    def test_no_js_drawing_opt_in(self):
        s=(UI/'land-drawing.tsx').read_text()
        self.assertIn('threshold: 0.45',s)
        self.assertIn('observer.disconnect()',s)
        self.assertIn('prefers-reduced-motion: reduce',s)
        self.assertNotIn('dangerouslySetInnerHTML',s)
if __name__=='__main__':unittest.main(verbosity=2)
