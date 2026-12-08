import { DatabaseSync } from "node:sqlite";
import { describe, expect, it } from "vitest";
import worker from "../src/worker/index";
import type { Env } from "../src/worker/auth";
// Execute the Worker's actual SQL against SQLite, including LIKE, ordering,
// LIMIT and OFFSET. A SQL-shaped mock would not test filtered pagination.
function database() {
  const db = new DatabaseSync(":memory:");
  db.exec("CREATE TABLE packages(name TEXT PRIMARY KEY, tier TEXT); CREATE TABLE versions(name TEXT, version TEXT, published_at TEXT, description TEXT)");
  for (let i = 0; i < 69; i++) {
    const name = `pkg-${String(i).padStart(2, "0")}`;
    db.prepare("INSERT INTO packages VALUES (?, ?)").run(name, "official");
    db.prepare("INSERT INTO versions VALUES (?, ?, ?, ?)").run(name, "1.0.0", `2026-12-${i % 2 ? "05" : "04"}`, i % 2 ? "matched" : "other");
  }
  const env = {
    DB: {
      prepare(sql: string) {
        return {
          bind(...args: (string | number)[]) {
            return { first: async () => db.prepare(sql).get(...args), all: async () => ({ results: db.prepare(sql).all(...args) }) };
          }
        };
      }
    }
  } as unknown as Env;
  return { db, env };
}
async function request(query: string) {
  const { db, env } = database();
  try {
    const response = await worker.fetch(new Request(`http://localhost/api/search${query}`), env);
    return {
      status: response.status, body: await response.json() as {
        results: {
          name: string;
        }[];
        total: number;
        truncated: boolean;
      }
    };
  }
  finally {
    db.close();
  }
}
describe("worker package listing pagination", () => {
  it("preserves the 50-row default and total", async () => {
    const { status, body } = await request("?sort=name");
    expect(status).toBe(200);
    expect(body.total).toBe(69);
    expect(body.results).toHaveLength(50);
    expect(body.results[0].name).toBe("pkg-00");
    expect(body.truncated).toBe(true);
  });
  it("returns an empty terminal page past the end", async () => {
    const { body } = await request("?offset=100");
    expect(body.results).toEqual([]);
    expect(body.total).toBe(69);
    expect(body.truncated).toBe(false);
  });
  it("applies offset to the filtered ordered set", async () => {
    const { body } = await request("?q=matched&sort=name&limit=3&offset=30");
    expect(body.total).toBe(34);
    expect(body.results.map(r => r.name)).toEqual(["pkg-61", "pkg-63", "pkg-65"]);
    expect(body.truncated).toBe(true);
    const last = await request("?q=matched&sort=name&limit=3&offset=33");
    expect(last.body.results.map(r => r.name)).toEqual(["pkg-67"]);
    expect(last.body.truncated).toBe(false);
  });
  it("clamps over-ceiling limits to the existing work ceiling", async () => {
    expect((await request("?limit=50")).body.results).toHaveLength(50);
    expect((await request("?limit=200&offset=50")).body.results).toHaveLength(19);
    expect((await request("?limit=51")).body.results).toHaveLength(50);
  });
  it.each(["?offset=-1", "?offset=foo", "?offset=1.5", "?offset=9007199254740992"])("rejects invalid pagination %s", async (query) => {
    expect((await request(query)).status).toBe(400);
  });
  it.each([["0", 1], ["-1", 1], ["1e3", 50], [" 10", 10], ["foo", 50]])("keeps legacy limit %s successful and bounded", async (limit, length) => {
    const response = await request(`?limit=${encodeURIComponent(limit)}`);
    expect(response.status).toBe(200); expect(response.body.results).toHaveLength(length);
  });
  it("counts the same joined package population as the page", async () => {
    const { db, env } = database();
    try {
      db.prepare("INSERT INTO packages VALUES (?, ?)").run("orphan", "official");
      const response = await worker.fetch(new Request("http://localhost/api/search"), env);
      expect((await response.json() as {total: number}).total).toBe(69);
    } finally { db.close(); }
  });
  it("keeps updated order with deterministic name ties", async () => {
    const { body } = await request("?limit=2&offset=1");
    expect(body.results.map(r => r.name)).toEqual(["pkg-03", "pkg-05"]);
  });
});
