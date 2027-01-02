// Syntax colour for code samples, put in by the build: no script in the page,
// no package, no second palette. A sample says what it is, <pre data-lang="toml">,
// and its text gains the spans css/system.css already colours (DESIGN.md 5.8):
//
//   k keyword, command   t type, device or function name   u number, unit, option
//   s string             c comment, attribute, gutter      e error
//   p shell prompt       sec table or column header
//
// Only spans are added: take them away and the page is byte for byte what its
// author wrote, less `data-lang`. A sample already marked by hand keeps its marks.

const ROLES = "k|t|u|s|c|e|p|sec";
const ENTITIES = { "&lt;": "<", "&gt;": ">", "&amp;": "&", "&quot;": '"', "&#x27;": "'", "&#39;": "'" };

// A rule is [role, sticky pattern]. At each place the first rule that matches
// takes its text; a role of null takes it as plain. A word no rule wants is
// passed over whole, so a keyword is never found inside a name.
const STRING = ["s", /"(?:[^"\\\n]|\\.)*"/y];
const WORD = [null, /\w+/y];
const words = (list) => `(?:${list.trim().split(/\s+/).join("|")})`;

const DECLARES = words("device trait part fn design subdesign footprint pad");
const NUMBER = String.raw`\d+(?:\.\d+)?(?:[pnumkMG]?(?:ohm|Hz|mm|V|F|A|s|H|W|C)\b|%)`;
const NEGATIVE = String.raw`(?:(?<![\w)\]]\s*)-)?`;
const COHDL = [
  ["c", /\/\/.*/y],
  ["c", /#\[(?:"(?:[^"\\\n]|\\.)*"|[^\]"])*\]/y],
  STRING,
  ["u", new RegExp(String.raw`\[${NUMBER}\]`, "y")],
  ["u", new RegExp(NEGATIVE + NUMBER, "y")],
  // `KEY:` names a field, except for the statements that are written that way.
  ["k", /(?<![.\w]|::)(?:nc|board_outline|courtyard|silkscreen_ref)\b/y],
  ["k", new RegExp(String.raw`(?<![.\w]|::)pub(?:\s+${DECLARES}\b)?`, "y")],
  ["k", new RegExp(String.raw`(?<![.\w]|::)${words(`device trait part fn design subdesign footprint pad impl use inst net
    pins ports spec variants layout required optional const for in step place rotate side at keepout silkscreen model
    primary alt supplier mount_hole net_class diff_pair length_match pin_1_marker polarity_marker`)}\b(?!\s*:)`, "y")],
  [null, /(?<=\bnear\s+)pad\b/y],
  ["k", /(?<![.\w]|::|:\s*|\bshape\s+)(?:line|circle|arc|polygon)\b(?!\s*:)/y],
  // A name where it is declared, called, or written as a type or through its module.
  // `subdesign motor: Stage` uses a block under a name of its own, as `inst` does.
  ["t", new RegExp(String.raw`(?<=\b(?:${DECLARES}|net_class)\s+)(?<!\bnear\s+pad\s+)(?!(?<=\bsubdesign\s+)\w+\s*:)[A-Za-z_]\w*(?!\w)`, "y")],
  ["t", /(?<=\b(?:impl|for)\s+)[A-Z]\w*(?!\w|::\w)/y],
  ["t", /(?<=::)[A-Za-z_]\w*(?!\w|::\w)/y],
  ["t", /(?<![.\w])[A-Za-z_]\w*(?=\(|::<)/y],
  ["t", /(?<=(?<!:):\s*\[?)(?![A-Z]{1,2}\d*\b)[A-Z]\w*(?![\w.]|::\w)/y],
  ["t", /(?<=\+\s*)[A-Z][a-z]\w*/y],
  WORD,
];

const codeLike = (comment, keywords) => [
  ["c", comment],
  ["c", /\/\*[\s\S]*?\*\//y],
  STRING,
  ["k", new RegExp(String.raw`(?<![.\w])${words(keywords)}\b(?!\s*:)`, "y")],
  ["u", /\d+(?:\.\d+)?\b/y],
  ["t", /[A-Z]\w*/y],
  WORD,
];

const JSON_RULES = [
  [null, /"(?:[^"\\\n]|\\.)*"(?=\s*:)/y],
  STRING,
  ["u", /-?\d+(?:\.\d+)?\b/y],
  ["u", /\b(?:true|false|null)\b/y],
  WORD,
];

const SHELL = [
  ["c", /(?<=^|\s)#.*/my],
  STRING,
  ["k", /(?<=^(?:\$ )?|[|;&] *)[\w./][\w./-]*/my],
  ["u", /(?<=[\s[])--?[A-Za-z][\w-]*/y],
  [null, /[\w./@-]+/y],
];

/** Text as [role, text] pieces. */
function scan(rules, code) {
  const out = [];
  for (let at = 0; at < code.length;) {
    let role = null, size = 1;
    for (const [name, pattern] of rules) {
      pattern.lastIndex = at;
      const found = pattern.exec(code);
      if (found?.[0]) { role = name; size = found[0].length; break; }
    }
    out.push([role, code.slice(at, at + size)]);
    at += size;
  }
  return out;
}

/** A terminal: commands after `$ `, and what they answered. */
function terminal(code) {
  const out = [], lines = code.split(/(?<=\n)/);
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    let part;
    if (line.startsWith("$ ")) {
      out.push(["p", "$ "], ...scan(SHELL, line.slice(2)));
    } else if (line.trimEnd() === "{") {
      // An answer in JSON runs to the brace that closes it.
      let end = i;
      while (end < lines.length - 1 && lines[end].trimEnd() !== "}") end++;
      out.push(...scan(JSON_RULES, lines.slice(i, end + 1).join("")));
      i = end;
    } else if ((part = /^((?:error|warning)(?:\[\w+\])?)(:.*\n?)$/.exec(line))) {
      out.push([part[1].startsWith("error") ? "e" : "u", part[1]], [null, part[2]]);
    } else if ((part = /^(\s*\d*\s*\|)(\s*)(\^+|-+)(.*\n?)$/.exec(line))) {
      out.push(["c", part[1]], [null, part[2]], [part[3][0] === "^" ? "e" : "c", part[3]], [null, part[4]]);
    } else if ((part = /^(\s*\d*\s+\|)((?:\s.*)?\n?)$/.exec(line))) {
      out.push(["c", part[1]], ...scan(COHDL, part[2]));
    } else if ((part = /^(\s*-->.*)(\n?)$/.exec(line))) {
      out.push(["c", part[1]], [null, part[2]]);
    } else if (/^\s*= /.test(line)) {
      out.push([null, line]);
    } else {
      out.push(...scan([STRING], line));
    }
  }
  return out;
}

const LANGUAGES = {
  cohdl: (code) => scan(COHDL, code),
  toml: (code) => scan([
    ["c", /#.*/y],
    ["sec", /(?<=^[ \t]*)\[.*\](?=[ \t]*(?:#.*)?$)/my],
    [null, /"[^"\n]*"(?=\s*=)/y],
    STRING,
    ["u", /(?<==\s*)(?:true|false|-?\d+(?:\.\d+)?)\b/y],
    WORD,
  ], code),
  json: (code) => scan(JSON_RULES, code),
  csv: (code) => scan([["sec", /(?<![\s\S]).+/y], STRING, WORD], code),
  sh: (code) => scan(SHELL, code),
  console: terminal,
  rust: (code) => scan(codeLike(/\/\/.*/y, "fn let mut pub use struct enum impl trait for in if else while loop match return const"), code),
  typescript: (code) => scan(codeLike(/\/\/.*/y, "import export from as function async await let const var new return if else for of in void undefined null true false"), code),
  lua: (code) => scan(codeLike(/--.*/y, "local function end return if then else elseif for in do while nil true false and or not"), code),
  // Directory trees, diagrams, pseudocode: nothing to colour, and said so.
  text: null,
};

/** Escaped text with its roles as spans. Every character keeps the spelling it was written with. */
function mark(lang, escaped) {
  const spelled = escaped.match(/&[^;\s]*;|[\s\S]/g) ?? [];
  // An entity that is not an escape (a typographic quote, say) is one character of no interest.
  const code = spelled.map((c) => ENTITIES[c] ?? (c.length > 1 ? "\ufffd" : c)).join("");
  let at = 0, html = "", count = 0;
  for (const [role, piece] of LANGUAGES[lang](code)) {
    const raw = spelled.slice(at, at += piece.length).join("");
    if (role) count++;
    html += role ? `<span class="${role}">${raw}</span>` : raw;
  }
  if (!count) throw new Error(`a code sample says data-lang="${lang}" and nothing in it is; say "text" if it has no syntax`);
  return html;
}

/** A page with its code samples coloured. Refuses a sample that does not say what it is. */
export function highlight(html, where) {
  return html.replace(/<pre\b([^>]*)>(?:<code>([\s\S]*?)<\/code><\/pre>)?/g, (all, attributes, code) => {
    const lang = / data-lang="([^"]*)"/.exec(attributes)?.[1];
    try {
      if (code === undefined) throw new Error("a code sample is <pre …><code>…</code></pre>");
      if (lang === undefined) throw new Error("a code sample needs data-lang");
      if (!Object.hasOwn(LANGUAGES, lang)) {
        throw new Error(`data-lang="${lang}" is not one of ${Object.keys(LANGUAGES).join(", ")}`);
      }
      const byHand = new RegExp(`<span class="(?:${ROLES})">`).test(code);
      if (!byHand && /<\w/.test(code)) throw new Error("a code sample holds markup that is not a syntax span");
      const body = byHand || !LANGUAGES[lang] ? code : mark(lang, code);
      return `<pre${attributes.replace(/ data-lang="[^"]*"/, "")}><code>${body}</code></pre>`;
    } catch (error) {
      throw new Error(`${where}: ${error.message} (at ${JSON.stringify((code ?? all).slice(0, 60))})`);
    }
  });
}
