// cohdl.org's static build: content/ + _includes/ + _data/ + public/ -> dist/.
//
// Pages are literal HTML bodies with front matter. They are never run through
// a template engine, so a code sample may hold any braces it likes; only the
// .njk files (layouts, partials, the blog index and the two XML files) are.
// Everything a layout prints from front matter is escaped with `text` or
// `attr`, or marked `| safe` because the field is trusted repository markup.
// The fields themselves are documented in README.md.

import { highlight } from "./highlight.mjs";

const NUMBERS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
  "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"];
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
  "October", "November", "December"];
const STAMP = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/;
const POSTS = "./content/blog/*/index.html";

const text = (value) => String(value).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

/** The address a page is served at: `/docs/cli/index.html` is `/docs/cli/`, `/hiring.html` is `/hiring`. */
const route = (url) => url.replace(/index\.html$/, "").replace(/\.html$/, "");

/** A post's dates are UTC strings, never YAML dates and never the machine's clock. */
function stamp(value, field, where) {
  if (typeof value !== "string" || !STAMP.test(value) || Number.isNaN(Date.parse(value))
    || new Date(value).toISOString() !== value.replace("Z", ".000Z")) {
    throw new Error(`${where}: ${field} must be a quoted UTC time like "2026-12-05T00:00:00Z", found ${JSON.stringify(value)}`);
  }
  return value;
}

const updated = (post) => post.data.modified ?? post.data.published;

/** Every post, newest first. Posts published at one instant are told apart by `tieOrder`, lowest first. */
function posts(api) {
  const all = api.getFilteredByGlob(POSTS);
  for (const { data, inputPath } of all) {
    for (const field of ["heading", "description", "lede", "blurb", "summary", "author", "kind"]) {
      if (typeof data[field] !== "string" || !data[field].trim()) throw new Error(`${inputPath}: a post needs \`${field}\``);
    }
    stamp(data.published, "published", inputPath);
    if (data.modified !== undefined) stamp(data.modified, "modified", inputPath);
    if (data.articlePublished !== undefined) stamp(data.articlePublished, "articlePublished", inputPath);
  }
  return all.sort((a, b) => {
    if (a.data.published !== b.data.published) return a.data.published < b.data.published ? 1 : -1;
    const tie = a.data.tieOrder - b.data.tieOrder;
    if (!tie) throw new Error(`${a.inputPath} and ${b.inputPath} are published at the same instant; give each a different \`tieOrder\``);
    return tie;
  });
}

/** Every indexable page in sitemap order. A page says where it goes, or says `sitemap: false`. */
function sitemap(api) {
  const order = posts(api).map((post) => post.inputPath);
  const pages = api.getAll().filter((page) => page.inputPath.endsWith(".html") || page.data.sitemap);
  for (const { data, inputPath } of pages) {
    if (data.sitemap === false) continue;
    if (!Number.isInteger(data.sitemap?.order) || !data.sitemap.priority) {
      throw new Error(`${inputPath}: needs \`sitemap\` with an order and a priority, or \`sitemap: false\``);
    }
  }
  return pages.filter((page) => page.data.sitemap).sort((a, b) => {
    const by = a.data.sitemap.order - b.data.sitemap.order || order.indexOf(a.inputPath) - order.indexOf(b.inputPath);
    if (!by && a !== b) throw new Error(`${a.inputPath} and ${b.inputPath} have the same sitemap order`);
    return by;
  });
}

export default function (config) {
  // The repository's .gitignore is written for the repository, not for this build.
  config.setUseGitIgnore(false);
  config.addPassthroughCopy({ public: "/" });
  config.addWatchTarget("./public/");
  config.setNunjucksEnvironmentOptions({ trimBlocks: true, lstripBlocks: true, throwOnUndefined: true });

  config.addCollection("posts", posts);
  config.addCollection("sitemap", sitemap);

  config.addTransform("highlight", function (content) {
    return this.page.outputPath?.endsWith(".html") ? highlight(content, this.page.inputPath) : content;
  });

  config.addFilter("text", text);
  // The generated record's converter writes an apostrophe as &#x27;; a hand-written page leaves it.
  config.addFilter("attr", (value, generated = false) => {
    const escaped = text(value).replace(/"/g, "&quot;");
    return generated ? escaped.replace(/'/g, "&#x27;") : escaped;
  });
  config.addFilter("route", route);
  /** A page's body without its last newline: the layout's own line ends it. */
  config.addFilter("body", (html) => html.replace(/\n$/, ""));
  config.addFilter("indent", (value, by) => String(value).replace(/\n$/, "").replace(/^(?=.)/gm, " ".repeat(by)));

  config.addFilter("day", (value) => value.slice(0, 10));
  config.addFilter("longDay", (value) => `${Number(value.slice(8, 10))} ${MONTHS[Number(value.slice(5, 7)) - 1]} ${value.slice(0, 4)}`);
  config.addFilter("month", (value) => `${MONTHS[Number(value.slice(5, 7)) - 1]} ${value.slice(0, 4)}`);
  config.addFilter("inWords", (n) => {
    if (!NUMBERS[n]) throw new Error(`the blog index counts its posts in words, and has none for ${n}; extend NUMBERS`);
    return NUMBERS[n][0].toUpperCase() + NUMBERS[n].slice(1);
  });
  config.addFilter("updated", updated);
  config.addFilter("lastUpdated", (all) => all.map(updated).sort().at(-1));
  config.addFilter("firstPublished", (all) => all.map((post) => post.data.published).sort()[0]);

  /** "On this page": the article's own h2s, in order, as {id, label}. */
  config.addFilter("headings", (html) => [...html.matchAll(/<h2 id="([^"]+)">(.*?)<\/h2>/gs)]
    .map(([, id, inner]) => ({ id, label: inner.replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim() })));
  /** The guides in reading order (the documentation index's), and what comes before and after this one. */
  config.addFilter("guidePager", (docsNav, url) => {
    const guides = docsNav.groups.flatMap((group) => group.links).filter((link) => link.guide);
    const at = guides.findIndex((link) => link.href === url);
    if (at < 0) return null;
    const before = guides[at - 1], after = guides[at + 1];
    return {
      prev: before ? { href: before.href, label: before.name ?? before.label } : docsNav.first,
      next: after ? { href: after.href, label: `Next: ${after.name ?? after.label}` } : docsNav.last,
    };
  });

  return {
    dir: { input: "content", includes: "../_includes", data: "../_data", output: "dist" },
    templateFormats: ["html", "njk"],
    htmlTemplateEngine: false,
    markdownTemplateEngine: false,
  };
}
