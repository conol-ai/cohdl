"""What the build does with a post, a wrong page and a second run. stdlib only:

    npm ci --prefix site && python3 -I site/tools/test_collections.py

Every build is of a scratch copy of the site, never of the checkout. What an
added post must change is written here or counted from the source directory;
nothing the build wrote is used to say what the build should write, except
that a post added and taken away again leaves no trace.
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
INPUTS = ['content', '_includes', '_data', 'public', 'eleventy.config.mjs', 'highlight.mjs', 'package.json']
ATOM = '{http://www.w3.org/2005/Atom}'
SITEMAP = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
WORDS = ['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven',
         'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty']
SOURCES = sorted(p.parent.name for p in (SITE / 'content/blog').glob('*/index.html'))

POST = '''---
layout: layouts/post.njk
heading: "CoHDL 99.1.0: Braces & <Angles>"
description: "What a \\"test\\" post says."
kind: release
release: v99.1.0
published: "2099-01-02T03:04:05Z"
blurb: "Its blurb, for the index & nowhere else."
summary: "Its summary, for the feed & nowhere else."
lede: |-
  A post with <code>one file</code> and nothing else.
facts:
  - term: RFC
    value: RFC-099
---
          <h2 id="literal">Literal code</h2>
          <figure class="code"><pre data-lang="text" tabindex="0" aria-label="Code sample"><code>{{ heading }} {% if x %} {# kept #} &lt;b&gt;</code></pre></figure>
'''


def copy_site():
    work = Path(tempfile.mkdtemp(prefix='cohdl-site-'))
    for name in INPUTS:
        source = SITE / name
        shutil.copytree(source, work / name) if source.is_dir() else shutil.copy(source, work / name)
    (work / 'node_modules').symlink_to(SITE / 'node_modules')
    return work


def build(work):
    ran = subprocess.run(['npm', 'run', 'build'], cwd=work, capture_output=True, text=True)
    return ran.returncode, ran.stdout + ran.stderr


def tree(work):
    dist = work / 'dist'
    return {p.relative_to(dist).as_posix(): p.read_bytes() for p in dist.rglob('*') if p.is_file()}


def put(work, name, body):
    path = work / 'content' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding='utf-8')


# name -> (the change to a good copy, what the failed build must say)
SAME = POST.replace('99.1.0', '99.2.0')
REJECTED = {
    'two pages at one address': (
        lambda w: put(w, 'blog/copy/index.html', POST.replace('---\n', '---\npermalink: /hiring.html\n', 1)),
        r'(?i)multiple.*(same|permalink)|conflict|same output'),
    'two posts at one instant with no tieOrder': (
        lambda w: (put(w, 'blog/cohdl-99-1-0/index.html', POST), put(w, 'blog/cohdl-99-2-0/index.html', SAME)),
        r'published at the same instant'),
    'a post with no blurb': (
        lambda w: put(w, 'blog/cohdl-99-1-0/index.html', re.sub(r'blurb:.*\n', '', POST)), r'a post needs `blurb`'),
    'a date YAML would read for itself': (
        lambda w: put(w, 'blog/cohdl-99-1-0/index.html', POST.replace('"2099-01-02T03:04:05Z"', '2099-01-02')),
        r'published must be a quoted UTC time'),
    'a day that does not exist': (
        lambda w: put(w, 'blog/cohdl-99-1-0/index.html', POST.replace('2099-01-02', '2099-02-30')),
        r'published must be a quoted UTC time|Invalid time value'),
    'a code sample that does not say what it is': (
        lambda w: put(w, 'blog/cohdl-99-1-0/index.html', POST.replace(' data-lang="text"', '')),
        r'content/blog/cohdl-99-1-0/index\.html: a code sample needs data-lang'),
    'a page that does not say where it goes in the sitemap': (
        lambda w: put(w, 'new/index.html', '---\nlayout: layouts/base.njk\nheading: New\ndescription: New.\n---\n'),
        r'content/new/index\.html: needs `sitemap`'),
}


def rejected(name):
    work = copy_site()
    try:
        REJECTED[name][0](work)
        return build(work)
    finally:
        shutil.rmtree(work)


def scenario():
    """One copy built three times: as it is, with a post more, and with the post gone again."""
    work = copy_site()
    try:
        out = {'before': (build(work), tree(work))}
        put(work, 'blog/cohdl-99-1-0/index.html', POST)
        out['added'] = (build(work), tree(work))
        ran = subprocess.run(['node', str(SITE / 'tools/verify.mjs'), '--registration'], capture_output=True,
                             text=True, env={**os.environ, 'SITE_ROOT': str(work / 'dist')})
        out['registration'] = (ran.returncode, ran.stdout + ran.stderr)
        shutil.rmtree(work / 'content/blog/cohdl-99-1-0')
        out['removed'] = (build(work), tree(work))
        return out
    finally:
        shutil.rmtree(work)


def elsewhere():
    work = copy_site()
    try:
        return build(work), tree(work)
    finally:
        shutil.rmtree(work)


class Collections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (SITE / 'node_modules/@11ty/eleventy').is_dir():
            raise RuntimeError('the site is not installed: npm ci --prefix site')
        # Copies share nothing but the installed packages, which they only read.
        with ThreadPoolExecutor(3) as pool:
            runs, other = pool.submit(scenario), pool.submit(elsewhere)
            wrong = {name: pool.submit(rejected, name) for name in REJECTED}
            cls.runs, cls.other = runs.result(), other.result()
            cls.wrong = {name: run.result() for name, run in wrong.items()}

    def built(self, name):
        (code, said), files = self.runs[name]
        self.assertEqual(code, 0, said)
        return files

    def test_a_build_is_repeatable(self):
        (code, said), files = self.other
        self.assertEqual(code, 0, said)
        self.assertGreaterEqual(len(files), 86)
        self.assertEqual(files, self.built('before'))

    def test_one_file_is_one_post(self):
        before, after = self.built('before'), self.built('added')
        url, page = 'https://cohdl.org/blog/cohdl-99-1-0/', 'blog/cohdl-99-1-0/index.html'
        self.assertEqual(set(after) - set(before), {page})
        self.assertEqual({name for name in before if before[name] != after[name]},
                         {'blog/index.html', 'blog/feed.xml', 'sitemap.xml'})

        index = after['blog/index.html'].decode()
        self.assertIn(f'{WORDS[len(SOURCES) + 1]} posts since August 2026.', index)
        rows = re.findall(r'<th scope="row"><a href="/blog/([^"/]+)/">', index)
        self.assertEqual((rows[0], sorted(rows)), ('cohdl-99-1-0', sorted(SOURCES + ['cohdl-99-1-0'])))
        first = index[index.index('<tbody>'):index.index('</tr>', index.index('<tbody>'))]
        self.assertIn('<time datetime="2099-01-02">2 January 2099</time>', first)
        self.assertIn('>CoHDL 99.1.0: Braces &amp; &lt;Angles&gt;</a>', first)
        self.assertIn('<td>Its blurb, for the index &amp; nowhere else.</td>', first)
        self.assertIn('<td class="tag ref">release</td>', first)

        feed = ET.fromstring(after['blog/feed.xml'])
        entries = feed.findall(ATOM + 'entry')
        self.assertEqual(len(entries), len(SOURCES) + 1)
        self.assertEqual(feed.findtext(ATOM + 'updated'), '2099-01-02T03:04:05Z')
        self.assertEqual([entries[0].findtext(ATOM + tag) for tag in ('title', 'id', 'published', 'updated', 'summary')],
                         ['CoHDL 99.1.0: Braces & <Angles>', url, '2099-01-02T03:04:05Z', '2099-01-02T03:04:05Z',
                          'Its summary, for the feed & nowhere else.'])

        urls = {u.findtext(SITEMAP + 'loc'): u for u in ET.fromstring(after['sitemap.xml'])}
        self.assertEqual(urls[url].findtext(SITEMAP + 'lastmod'), '2099-01-02')
        self.assertEqual(urls['https://cohdl.org/blog/'].findtext(SITEMAP + 'lastmod'), '2099-01-02')

        post = after[page].decode()
        self.assertIn('<title>CoHDL 99.1.0: Braces &amp; &lt;Angles&gt; — CoHDL</title>', post)
        self.assertIn('content="What a &quot;test&quot; post says."', post)
        self.assertIn('property="article:published_time" content="2099-01-02T03:04:05Z"', post)
        self.assertNotIn('article:modified_time', post)
        facts = re.search(r'<dl class="postmeta">(.*?)</dl>', post, re.S).group(1)
        self.assertEqual(re.findall(r'<dt>(.*?)</dt>', facts), ['Published', 'Author', 'Release', 'RFC'])
        self.assertIn('<dd class="mono">v99.1.0</dd>', facts)
        self.assertIn('<code>{{ heading }} {% if x %} {# kept #} &lt;b&gt;</code>', post)

    def test_the_browser_harness_checks_an_added_post_as_a_post(self):
        # 4589 for the 58 pages and ten posts of the redesign; 73 a page added, and 5 more a post.
        code, said = self.runs['registration']
        pages = sum(name.endswith('.html') for name in self.built('added')) - 58
        total = 4589 + 73 * pages + 5 * (len(SOURCES) + 1 - 10)
        self.assertEqual(code, 0, said)
        self.assertIn(f'DECLARED {total} assertions', said)
        self.assertIn(f'REGISTERED {total} assertions', said)
        checked = re.search(r'posts checked as posts: (.*)', said).group(1).split()
        self.assertEqual(sorted(checked), sorted(f'/blog/{slug}/' for slug in SOURCES + ['cohdl-99-1-0']))

    def test_a_removed_post_leaves_nothing(self):
        self.assertEqual(self.built('removed'), self.built('before'))

    def test_wrong_pages_stop_the_build(self):
        for name, (code, said) in self.wrong.items():
            with self.subTest(page=name):
                self.assertNotEqual(code, 0)
                self.assertRegex(said, REJECTED[name][1])


if __name__ == '__main__':
    unittest.main(verbosity=2)
