// What site/highlight.mjs does with each language the site writes, and what it
// refuses. Node only: node site/tools/test-highlight.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { highlight } from "../highlight.mjs";

const escape = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const page = (lang, code) => `<p>before</p><pre data-lang="${lang}" tabindex="0"><code>${code}</code></pre><p>after</p>`;
const body = (html) => /<code>([\s\S]*)<\/code>/.exec(html)[1];
/** The sample's coloured pieces as `role:text`, in order. */
const roles = (lang, code) => [...body(highlight(page(lang, escape(code)), "x.html")).matchAll(/<span class="(\w+)">(.*?)<\/span>/gs)]
  .map(([, role, text]) => `${role}:${text.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&amp;/g, "&")}`);

const SMOKE = {
  cohdl: ['#[bypass(mcu.VDD, 100nF)]\npub device MLCC<C: Capacitance, V: Voltage = 10V> {\n    pins { A: 1 [passive] } // pads\n}\ninst c: passive::C_100n[C0402]\nnet V3V3 [3.3V]: c.A\nplace c at (-1.5mm, 2mm) rotate 90\nmfr: "Yageo"\nmotor.net',
    ["c:#[bypass(mcu.VDD, 100nF)]", "k:pub device", "t:MLCC", "t:Capacitance", "t:Voltage", "u:10V", "k:pins", "c:// pads",
      "k:inst", "t:C_100n", "k:net", "u:[3.3V]", "k:place", "k:at", "u:-1.5mm", "u:2mm", "k:rotate", 's:"Yageo"']],
  toml: ['# a lock\n[[package]]\nname = "std" # tier 1\n"@ti/dcdc" = "1.0.0"\nyanked = false',
    ["c:# a lock", "sec:[[package]]", 's:"std"', "c:# tier 1", 's:"1.0.0"', "u:false"]],
  json: ['{ "nc": true, "pins": ["5", -12.5, null] }', ["u:true", 's:"5"', "u:-12.5", "u:null"]],
  csv: ['Comment,Designator\n"RC0402","R1"\nC9,U2', ["sec:Comment,Designator", 's:"RC0402"', 's:"R1"']],
  sh: ['curl -fsSL https://x.org/a#b | sh\ncohdl build [--emit ipc2581] "a b" # note',
    ["k:curl", "u:-fsSL", "k:sh", "k:cohdl", "u:--emit", 's:"a b"', "c:# note"]],
  console: ['$ cohdl check . --json\n{\n  "verdict": "fail"\n}\nerror[E113]: a bare number\n --> src/main.cohdl:6:39\n  |\n6 |     inst r: R<470>\n  |               ^^^ here\n  = help: "x"\n  wrote ./out/a.net',
    ["p:$ ", "k:cohdl", "u:--json", 's:"fail"', "e:error[E113]", "c: --> src/main.cohdl:6:39", "c:  |", "c:6 |", "k:inst", "c:  |", "e:^^^"]],
  rust: ["pub struct MLCC { /* ... */ }", ["k:pub", "k:struct", "t:MLCC", "c:/* ... */"]],
  typescript: ['import { A } from "b"; // c', ["k:import", "t:A", "k:from", 's:"b"', "c:// c"]],
  lua: ['local x = { "a", true } -- c', ["k:local", 's:"a"', "k:true", "c:-- c"]],
};

for (const [lang, [code, want]] of Object.entries(SMOKE)) {
  test(`${lang}: each role where it belongs, and no character changed`, () => {
    assert.deepEqual(roles(lang, code), want);
    const out = highlight(page(lang, escape(code)), "x.html");
    assert.equal(out.replace(/<span class="\w+">|<\/span>/g, ""), page(lang, escape(code)).replace(` data-lang="${lang}"`, ""));
  });
}

test("text is left alone", () => {
  assert.equal(body(highlight(page("text", "fn a &amp; b"), "x.html")), "fn a &amp; b");
});

test("a sample marked by hand keeps its marks", () => {
  const code = '<span class="k">inst</span> net design';
  assert.equal(body(highlight(page("cohdl", code), "x.html")), code);
});

test("an entity keeps the spelling it was written with", () => {
  assert.equal(body(highlight(page("cohdl", "net A // it&rsquo;s &#x27;x&#x27;"), "x.html")),
    '<span class="k">net</span> A <span class="c">// it&rsquo;s &#x27;x&#x27;</span>');
});

for (const [name, html, says] of [
  ["a sample that does not say what it is", "<pre><code>x</code></pre>", /x\.html: a code sample needs data-lang/],
  ["a language it does not know", page("cobol", "x"), /data-lang="cobol" is not one of cohdl, toml/],
  ["a language that is not the sample's", page("toml", "plain words"), /says data-lang="toml" and nothing in it is/],
  ["a pre without its code", '<pre data-lang="sh">x</pre>', /a code sample is <pre/],
  ["markup that is not a syntax span", page("sh", "a <b>c</b>"), /holds markup/],
]) {
  test(`refused: ${name}`, () => assert.throws(() => highlight(html, "x.html"), says));
}
