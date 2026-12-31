import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { FootprintItem } from "../src/ui/land-drawing";
import { LandDrawing } from "../src/ui/land-drawing";
import { isMarkdownDoc, isTextDoc, pickFirstDoc, resolveDocPath } from "../src/ui/documents";
import { Markdown } from "../src/ui/markdown";

describe("published documents helpers", () => {
  it("classifies text and markdown paths", () => {
    expect(isTextDoc("docs/README.md")).toBe(true);
    expect(isTextDoc("docs/notes.markdown")).toBe(true);
    expect(isTextDoc("docs/errata.txt")).toBe(true);
    expect(isTextDoc("docs/datasheet.pdf")).toBe(false);
    expect(isMarkdownDoc("docs/README.md")).toBe(true);
    expect(isMarkdownDoc("docs/errata.txt")).toBe(false);
  });

  it("picks README first, then first text doc, then first binary", () => {
    expect(pickFirstDoc([])).toBeNull();
    expect(pickFirstDoc(["docs/a.pdf", "docs/README.md", "docs/guide.md"])).toBe("docs/README.md");
    expect(pickFirstDoc(["docs/a.pdf", "docs/guide.md"])).toBe("docs/guide.md");
    expect(pickFirstDoc(["docs/a.pdf", "docs/b.pdf"])).toBe("docs/a.pdf");
  });

  it("resolves same-version relative paths and blocks escaping above root", () => {
    expect(resolveDocPath("@contrib/rtc", "0.2.4", "docs/README.md", "img/pinout.png")).toBe(
      "/api/doc?pkg=%40contrib%2Frtc&version=0.2.4&path=docs%2Fimg%2Fpinout.png",
    );
    expect(resolveDocPath("misc", "0.2.0", "docs/sub/guide.md", "../README.md")).toBe(
      "/api/doc?pkg=misc&version=0.2.0&path=docs%2FREADME.md",
    );
    expect(resolveDocPath("misc", "0.2.0", "README.md", "../..")).toBeNull();
  });
});

describe("accessible Markdown rendering", () => {
  it("marks code blocks and tables keyboard-scrollable and named with scoped headers", () => {
    const md = [
      "# Title",
      "",
      "```cohdl",
      "net vcc: VDD",
      "```",
      "",
      "| Pin | Role |",
      "| --- | --- |",
      "| 1 | power_in |",
      "",
      "<script>alert(1)</script>",
    ].join("\n");
    const html = renderToStaticMarkup(<Markdown source={md} />);
    expect(html).toContain('class="md-code" tabindex="0" aria-label="Code excerpt"');
    expect(html).toContain('class="md-table" tabindex="0" role="region" aria-label="Document table"');
    expect(html).toContain('<th scope="col">Pin</th>');
    expect(html).not.toContain("<script>");
    expect(html).toContain("&lt;script&gt;alert(1)&lt;/script&gt;");
  });
});

describe("empty LandDrawing fallback", () => {
  const emptyFp: FootprintItem = {
    fq: "pkg::fp::EMPTY",
    name: "EMPTY",
    kind: "footprint",
    pub: true,
    module: "pkg::fp",
    file: "src/fp.cohdl",
    line: 1,
    footprint: { placeholder: true, pads: [] },
  };

  it("renders visible fallback text instead of an empty SVG", () => {
    const full = renderToStaticMarkup(<LandDrawing item={emptyFp} pads={new Map()} />);
    expect(full).toContain("No pad geometry declared");
    expect(full).toContain("EMPTY");
    expect(full).not.toContain("<svg");

    const plain = renderToStaticMarkup(<LandDrawing item={emptyFp} pads={new Map()} plain />);
    expect(plain).toContain("No pad geometry declared.");
    expect(plain).not.toContain("<svg");
  });
});
