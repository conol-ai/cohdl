import { describe, expect, it, vi } from "vitest";
import worker from "../src/worker/index";
import { projectLands } from "../src/worker/lands";
import { APIDOCS_BUFFER_MAX_BYTES } from "../src/worker/apidocs";
import type { Env } from "../src/worker/auth";
const document = { schema_version: 1, generator: "cohdl 0.11.0", package: { name: "pkg", version: "1.0.0" }, items: [
  { kind: "device", fq: "pkg::Device" },
  { kind: "footprint", fq: "pkg::Footprint", footprint: { pads: [] } },
  { kind: "pad", fq: "pkg::Pad", pad: { size: ["1", "2"] } },
  ...Array.from({ length: 10 }, (_, i) => ({ kind: "part", fq: `pkg::Part${i}` })),
], foreign: [{ kind: "pad", fq: "dep::Pad" }, { kind: "device", fq: "dep::Device" }] };
async function request(path: string, size = 1000) {
  let parsed = false;
  const env = { DB: { prepare: () => ({ bind: () => ({ first: async () => ({ api_docs_size: size, api_docs_r2_key: "docs" }) }) }) }, PKG: { get: async () => ({ body: JSON.stringify(document), json: async () => { parsed = true; return document; } }) } } as unknown as Env;
  const response = await worker.fetch(new Request(`http://localhost${path}?pkg=pkg&version=1.0.0`), env);
  return { response, parsed };
}
describe("independent real land projection", () => {
  it("retains exact geometry and counts all declarations without retaining every part", () => {
    const projected = projectLands(document);
    expect(projected.items).toHaveLength(5);
    expect(projected.items[0]).toBe(document.items[1]);
    expect(projected.summary.part).toBe(10);
    expect(projected.summary.device).toBe(1);
    expect(projected.foreign).toEqual([document.foreign[0]]);
  });
  it("serves the projection through the real worker route", async () => {
    const { response, parsed } = await request("/api/lands");
    expect(response.status).toBe(200); expect(parsed).toBe(true);
    expect(await response.json()).toEqual(projectLands(document));
  });
  it("keeps the full API response byte-for-byte and does not parse it", async () => {
    const { response, parsed } = await request("/api/apidocs");
    expect(parsed).toBe(false); expect(await response.text()).toBe(JSON.stringify(document));
  });
  it("rejects oversized projection before parsing, preserving the streaming full-doc path", async () => {
    const { response, parsed } = await request("/api/lands", APIDOCS_BUFFER_MAX_BYTES + 1);
    expect(response.status).toBe(413); expect(parsed).toBe(false);
  });
  it("caches by sidecar identity, bypasses R2 on a hit and changes key after re-upload", async () => {
    const entries = new Map<string, Response>();
    let key = "docs/first", gets = 0, parses = 0;
    vi.stubGlobal("caches", { default: {
      match: async (request: Request) => entries.get(request.url)?.clone(),
      put: async (request: Request, response: Response) => { entries.set(request.url, response.clone()); },
    } });
    const env = {
      DB: {prepare: () => ({bind: () => ({first: async () => ({api_docs_size: 1000, api_docs_r2_key: key})})})},
      PKG: {get: async () => { gets++; return {json: async () => {parses++; return document;}}; }},
      SESSIONS: {get: () => {throw new Error("Public lands must not read KV");}},
    } as unknown as Env;
    try {
      const get = () => worker.fetch(new Request("http://localhost/api/lands?pkg=pkg&version=1.0.0"), env);
      expect((await get()).status).toBe(200);
      expect((await get()).status).toBe(200);
      expect([gets, parses, entries.size]).toEqual([1, 1, 1]);
      key = "docs/reuploaded";
      expect((await get()).status).toBe(200);
      expect([gets, parses, entries.size]).toEqual([2, 2, 2]);
    } finally { vi.unstubAllGlobals(); }
  });
  it("rejects a malformed envelope", () => {
    expect(() => projectLands(null)).toThrow();
    expect(() => projectLands({ items: [] })).toThrow();
  });
});
