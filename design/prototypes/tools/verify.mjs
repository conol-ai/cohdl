// The gate's non-script rows, measured: D1 (a)-(e), D6, D4, K9's clipping and
// break points, B4 (the plate exception), Y8.
//
// D1's page-scroll sweep used to be the whole of what this file said about
// "All", and it could not fail: the pinned section took the parts table out of
// flow, the document fell to 994px, and a sweep over 94px of scroll proves
// nothing (gate 3). The mode is now tested as a mode -- the reader's place
// across the two transitions, its two exits, the focus behind it, and the
// width where it must not exist.
// Usage: node tools/verify.mjs      (needs the repo-root server on 5310)
import { createRequire } from "node:module";
const require = createRequire("/Users/tony/.npm/_npx/e41f203b7505f1fb/node_modules/");
const { chromium } = require("playwright-core");
const BASE = "http://127.0.0.1:5310/design/prototypes/";
const b = await chromium.launch({ channel: "chrome", headless: true });
let bad = 0;
const say = (ok, line) => { if (!ok) bad++; console.log(`${ok ? "ok  " : "FAIL"} ${line}`); };

// ---- D4: the stacked parts table at 390 --------------------------------
// In EVERY set offered at 390, not in Identity alone (gate 4): Identity was
// 140px and passed, while Sourcing was 182px against the 147 cap -- six
// fields plus the identifier, "Alt manufacturers" taking two lines of its
// 7rem label column. A cap measured in one of three sets is measured nowhere.
{
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  const STACK = `(() => {
    const t = document.querySelector("#parts");
    const set = t.getAttribute("data-cols");
    const pre = { identity: "c-id", sourcing: "c-src", fab: "c-fab" }[set];
    const rows = [...t.querySelectorAll("tbody tr:not(.group)")];
    const cells = [...t.querySelectorAll("tbody tr:not(.group) td")];
    const vis = cells.filter((c) => c.getBoundingClientRect().height > 0);
    const mine = [...t.querySelectorAll("thead th." + pre)].length;
    const tall = rows.map((x) => Math.round(x.getBoundingClientRect().height));
    const worst = rows[tall.indexOf(Math.max(...tall))];
    return {
      set, mine,
      maxRowH: Math.max(...tall),
      cells: cells.length, labelled: cells.filter((c) => c.getAttribute("data-label")).length,
      visible: vis.length, visLabelled: vis.filter((c) => c.getAttribute("data-label")).length,
      perRow: vis.length / rows.length,
      fields: [...worst.querySelectorAll("td")].filter((c) => c.getBoundingClientRect().height > 0)
        .map((c) => c.getAttribute("data-label") + "=" + Math.round(c.getBoundingClientRect().height)),
      allOffered: [...document.querySelectorAll(".dense__bar .seg a")]
        .filter((a) => a.getBoundingClientRect().height > 0).map((a) => a.textContent.trim()),
    };
  })`;
  for (const set of ["identity", "sourcing", "fab"]) {
    await p.evaluate((s) => document.querySelector(`.dense__bar .seg [data-cols="${s}"]`).click(), set);
    await p.waitForTimeout(140);
    const r = await p.evaluate(`(${STACK})()`);
    say(r.set === set, `D4 ${set} is the set under test (data-cols=${r.set})`);
    say(r.labelled === r.cells, `D4 ${set} every cell carries data-label (${r.labelled}/${r.cells})`);
    say(r.visLabelled === r.visible, `D4 ${set} every shown value prints its label (${r.visLabelled}/${r.visible})`);
    say(r.perRow === r.mine, `D4 ${set} only the active set is shown: ${r.perRow} values a row, ${r.mine} columns in the set`);
    say(r.maxRowH <= 147, `D4 ${set} a row is at most 6 lines: ${r.maxRowH}px (cap 147) -- ${r.fields.join(" ")}`);
    say(!r.allOffered.includes("All"), `D4 ${set} "All" is not offered at 390: ${r.allOffered.join(", ")}`);
  }
  await ctx.close();
}

// ---- K9 (ii): a token no line can hold stays in its own cell ------------
// Gate 4: an unmarked 17-character token in a 112px cell ran 26px into the
// next cell's name. The plate's tracks are minmax(0, 1fr), but a grid ITEM
// will not go below its min-content size unless it is told to, so the cell
// outgrew its track and `overflow-wrap: break-word` -- which breaks text
// inside a box and cannot shrink one -- never got the chance. lib/'s longest
// token is 13 characters and fits; the registry takes names lib/ has never
// seen, so the net has to be real rather than lucky.
const TOKEN = "MICROSDCARDHOLDER";
const SPILL = `((token) => {
  const cells = [...document.querySelectorAll(".lands .landcell")];
  const name = cells[0].querySelector(".landcell__name");
  name.textContent = token;                       // unmarked, on purpose
  const r = document.createRange();
  r.selectNodeContents(name);
  const rects = [...r.getClientRects()].filter((x) => x.width > 0);
  const right = Math.max(...rects.map((x) => x.right));
  const own = cells[0].getBoundingClientRect();
  const next = cells[1] ? cells[1].querySelector(".landcell__name").getBoundingClientRect() : null;
  const row = document.querySelector(".lands__row");
  return {
    cell: Math.round(own.width), lines: rects.length,
    over: Math.round(right - own.right),
    into: next ? Math.round(right - next.left) : -999,
    scrolls: row.scrollWidth > row.clientWidth + 1,
  };
})`;
for (const [w, h] of [[1440, 900], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  for (const page of ["registry/package.html", "registry/package-passive.html"]) {
    const p = await ctx.newPage();
    await p.goto(BASE + page, { waitUntil: "networkidle" });
    const r = await p.evaluate(`(${SPILL})(${JSON.stringify(TOKEN)})`);
    const tag = `${page.split("/").pop()}@${w}`;
    say(r.over <= 1 && r.into <= 0 && !r.scrolls,
        `K9 ${tag} a ${TOKEN.length}-character token breaks inside its own ${r.cell}px cell ` +
        `(${r.lines} lines, ${r.over <= 1 ? "inside" : r.over + "px past"} its edge, ` +
        `${r.into <= 0 ? "clear of" : r.into + "px into"} the next name` +
        `${r.scrolls ? ", PLATE SCROLLS" : ""})`);
    await p.close();
  }
  await ctx.close();
}

// ---- G2: a one-line data row is 35px in every set, including All -------
for (const w of [1440, 1024]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  for (const set of ["identity", "sourcing", "fab", "all"]) {
    await p.click(`.dense__bar .seg [data-cols="${set}"]`);
    const r = await p.evaluate(() => {
      const t = document.querySelector("#parts");
      const tbl = t.querySelector("table");
      const rows = [...t.querySelectorAll("tbody tr:not(.group)")];
      const th = tbl.querySelector("thead th"), r1 = tbl.querySelector("tbody tr");
      return {
        set: t.getAttribute("data-cols"),
        heights: [...new Set(rows.map((x) => Math.round(x.getBoundingClientRect().height)))],
        tblW: Math.round(tbl.getBoundingClientRect().width),
        frameW: Math.round(t.clientWidth),
        cols: tbl.querySelectorAll("thead th:not([style])").length,
        scrolls: t.scrollWidth > t.clientWidth + 1,
        sticky: getComputedStyle(th).position,
        headOverRow: Math.round(th.getBoundingClientRect().bottom - r1.getBoundingClientRect().top),
      };
    });
    say(r.heights.length === 1 && r.heights[0] === 35,
        `G2 ${set}@${w} a one-line data row is 35px (${r.heights.join("/")}), table ${r.tblW} in a ${r.frameW} frame`);
    say(r.headOverRow <= 1,
        `D1 ${set}@${w} the head sits above the first row (${r.sticky}, overlap ${r.headOverRow}px)`);
    if (set === "all") say(r.scrolls, `D1 ${set}@${w} "All" is the set that scrolls sideways (${r.scrolls})`);
    else say(!r.scrolls, `D1 ${set}@${w} fits its frame, so no scroll container (${r.scrolls})`);

    // D1 says "at no scroll position", and a check that never scrolls cannot
    // see the failure it is for: a frame-sticky head leaves the viewport with
    // its frame. Sweep the page to the bottom with the frame scrolled to its
    // own, and require the head still in view above the rows it heads.
    const sweep = await p.evaluate(async () => {
      const f = document.querySelector("#parts"), t = f.querySelector("table");
      const bar = document.querySelector(".bar").getBoundingClientRect().height;
      const max = document.documentElement.scrollHeight - innerHeight;
      const bad = [];
      for (const P of [0, Math.round(Math.max(max, 0) / 2), Math.max(max, 0)]) {
        scrollTo(0, P);
        f.scrollTop = f.scrollHeight;
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        const th = t.querySelector("thead th").getBoundingClientRect();
        const port = { top: Math.max(f.getBoundingClientRect().top, bar), bottom: Math.min(f.getBoundingClientRect().bottom, innerHeight) };
        const rows = [...t.querySelectorAll("tbody tr:not(.group)")]
          .filter((x) => { const q = x.getBoundingClientRect(); return q.bottom > port.top + 1 && q.top < port.bottom - 1; });
        if (rows.length && !(th.bottom > bar + 1 && th.top < innerHeight - 1)) bad.push(`${P}px: ${rows.length} rows, head at ${Math.round(th.top)}`);
      }
      scrollTo(0, 0);
      return { max: Math.round(max), bad };
    });
    say(sweep.bad.length === 0,
        `D1 ${set}@${w} the head is in view at every page scroll (0..${sweep.max})` + (sweep.bad.length ? ` -- ${sweep.bad.join("; ")}` : ""));
  }
  await ctx.close();
}

// ---- D1 (a)-(e): "All" is a mode, so it is a mode you can leave --------
// A page function, defined once: which row is the reader on? The first one
// clear of everything that sticks above it -- the head, and the group row
// stuck under the head. proto.js answers the same question the same way.
const READER = `(() => {
  const f = document.querySelector("#parts");
  const pinned = getComputedStyle(document.querySelector("#api")).position === "fixed";
  const headCell = f.querySelector("thead th");
  const head = headCell.getBoundingClientRect().height;
  const g = f.querySelector("tbody tr.group th");
  const land = g ? g.getBoundingClientRect().height : 0;
  const top = (pinned ? f.getBoundingClientRect().top : document.querySelector(".bar").getBoundingClientRect().height) + head + land;
  const rows = [...f.querySelectorAll("tbody tr:not(.group)")];
  const r = rows.find((x) => x.getBoundingClientRect().bottom > top + 1) || rows[0];
  return {
    name: r.querySelector("th").textContent.trim(),
    y: Math.round(r.getBoundingClientRect().top),
    scrollY: Math.round(window.scrollY),
    doc: document.documentElement.scrollHeight,
    frame: f.scrollTop,
    pinned,
    cols: f.getAttribute("data-cols"),
    head: Math.round(head),
  };
})()`;
for (const w of [1440, 1024]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  // Entering from deep in the page, by the control's own click handler: a
  // harness that scrolls the toolbar into view first cannot see the loss.
  const enter = () => p.evaluate(() => document.querySelector('.dense__bar .seg [data-cols="all"]').click());
  const read = () => p.evaluate(READER);
  const settle = () => p.waitForTimeout(140);

  await p.evaluate(() => window.scrollTo(0, Math.round((document.documentElement.scrollHeight - innerHeight) * 0.75)));
  await settle();
  const was = await read();
  await enter();
  await settle();
  const inMode = await read();
  say(inMode.pinned && inMode.doc === was.doc,
      `D1a ${w} the section's height stays in flow: document ${was.doc} -> ${inMode.doc} (it fell 2268 -> 994)`);
  say(inMode.name === was.name,
      `D1a ${w} the pane opens on the row the reader was on (${was.name} -> ${inMode.name}, frame at ${inMode.frame})`);
  await p.evaluate(() => document.querySelector('.dense__bar .seg [data-cols="identity"]').click());
  await settle();
  const back = await read();
  say(Math.abs(back.scrollY - was.scrollY) <= 35 && Math.abs(back.y - was.y) <= 35,
      `D1a ${w} leaving restores the reader: scrollY ${was.scrollY} -> ${back.scrollY}, row y ${was.y} -> ${back.y} (was 1122 -> 94, row 446 -> 1474)`);

  // Scrolled inside the pane, the row they ended on is the row they keep.
  await p.evaluate(() => window.scrollTo(0, 0));
  await enter();
  await settle();
  await p.evaluate(() => { document.querySelector("#parts").scrollTop = 900; });
  await settle();
  const deep = await read();
  await p.evaluate(() => document.querySelector('.dense__bar .seg [data-cols="fab"]').click());
  await settle();
  const kept = await read();
  say(kept.name === deep.name,
      `D1a ${w} a row reached inside the pane survives leaving it (${deep.name} -> ${kept.name})`);

  // (b) the two exits. Back comes first, because pushing from anywhere but
  // the tip of the history truncates what is ahead -- after one traversal
  // the length stops growing and the count below would read a working push
  // as a missing one.
  // Entering must push an entry of its own, and Back must land on the page
  // that is already loaded. A page with nothing pushed goes back to its own
  // URL and RELOADS, which also ends up "not in the mode, same path" -- and
  // loses the reader, the scroll and the fetches. The sentinel is what tells
  // the two apart: a reload clears it.
  const before = await p.evaluate(() => {
    window.__same = 1;
    return { path: location.pathname, len: history.length };
  });
  await enter();
  await settle();
  const entered = await p.evaluate(() => history.length);
  say(entered === before.len + 1, `D1b ${w} entering the mode pushes one history entry (${before.len} -> ${entered})`);
  await p.goBack();
  await settle();
  // Back may have left the page altogether -- that is one of the things this
  // asserts -- so nothing here may assume the table is still there. A control
  // fails; it does not crash. (It did: with the push patched out, #parts was
  // null, the TypeError killed the run at assertion 41 and the 123 after it,
  // D6 and all of K9 among them, never ran.)
  const popped = await p.evaluate(() => {
    const f = document.querySelector("#parts"), a = document.querySelector("#api");
    return { there: !!f && !!a, cols: f ? f.getAttribute("data-cols") : null, path: location.pathname,
             pinned: a ? getComputedStyle(a).position === "fixed" : false, same: window.__same === 1 };
  });
  say(popped.there && popped.path === before.path,
      `D1b ${w} Back stays on the page` +
      (popped.there && popped.path === before.path ? "" : ` -- Back left the page (now ${popped.path.split("/").pop()}${popped.there ? "" : ", no table"})`));
  say(popped.there && popped.cols !== "all" && !popped.pinned && popped.same,
      `D1b ${w} and it leaves the mode, unreloaded (cols=${popped.cols}, ${popped.same ? "same document" : "RELOADED"})`);
  // Reporting the miss is half of it: with nothing pushed, Back went past this
  // page's own entry to about:blank, and every assertion after this point died
  // with the page rather than failing. Walk back to the page and carry on.
  if (!popped.there || popped.path !== before.path) {
    await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
    await settle();
  }
  await enter();
  await settle();
  await p.keyboard.press("Escape");
  await settle();
  const esc = await read();
  say(!esc.pinned && esc.cols !== "all", `D1b ${w} Escape leaves the mode (cols=${esc.cols}, ${esc.pinned ? "fixed" : "in flow"})`);

  // (b, gate 4) Escape on a SHARED link. The entry the reader arrived on was
  // not pushed by this page, so there is nothing of ours behind it and
  // history.back() leaves the site -- it went to home.html, the page the link
  // was followed from. The click handler stamps its entry `pushed`, and only
  // that stamp may take the back() branch; everything else replaces.
  {
    const q = await ctx.newPage();
    await q.goto(BASE + "registry/home.html", { waitUntil: "networkidle" });
    await q.goto(BASE + "registry/package-passive.html?cols=all", { waitUntil: "networkidle" });
    await q.waitForTimeout(200);
    const arrived = await q.evaluate(() => {
      window.__shared = 1;
      const f = document.querySelector("#parts");
      return { cols: f.getAttribute("data-cols"), len: history.length,
               pinned: getComputedStyle(document.querySelector("#api")).position === "fixed" };
    });
    say(arrived.cols === "all" && arrived.pinned,
        `D1b ${w} a shared ?cols=all link does arrive in the mode (cols=${arrived.cols}, ${arrived.pinned ? "fixed" : "in flow"})`);
    await q.keyboard.press("Escape");
    await q.waitForTimeout(200);
    const left = await q.evaluate(() => {
      const f = document.querySelector("#parts"), a = document.querySelector("#api");
      return { there: !!f && !!a, page: location.pathname.split("/").pop(), search: location.search,
               cols: f ? f.getAttribute("data-cols") : null, len: history.length,
               pinned: a ? getComputedStyle(a).position === "fixed" : false, same: window.__shared === 1 };
    });
    say(left.there && left.page === "package-passive.html" && left.same,
        `D1b ${w} Escape on a shared link stays on the page (${left.page}${left.same ? ", same document" : ", NAVIGATED AWAY"})`);
    say(left.cols !== "all" && !left.pinned && left.search === `?cols=${left.cols}` && left.len === arrived.len,
        `D1b ${w} ... and replaces the entry with the previous set (cols=${left.cols}, url ${left.search}, history ${arrived.len} -> ${left.len})`);
    await q.close();
  }

  // (c) nothing the pane covers is focusable.
  await enter();
  await settle();
  await p.evaluate(() => document.querySelector(".bar nav a:last-child").focus());
  await p.keyboard.press("Tab");
  const first = await p.evaluate(() => {
    const a = document.activeElement;
    return { inSeg: !!a.closest(".seg"), what: a.tagName + "[" + (a.textContent || "").trim().slice(0, 14) + "]" };
  });
  say(first.inSeg, `D1c ${w} Tab from the bar's last link lands on the column-set control (${first.what})`);
  const stops = [];
  for (let i = 0; i < 14; i++) {
    stops.push(await p.evaluate(() => {
      const a = document.activeElement, pane = document.querySelector("#api");
      if (a === document.body || a === document.documentElement) return "";
      const r = a.getBoundingClientRect(), q = pane.getBoundingClientRect();
      const covered = !pane.contains(a) && r.height > 0 && r.bottom > q.top && r.top < q.bottom;
      return covered ? a.tagName + "." + (String(a.className) || "") + "[" + (a.textContent || "").trim().slice(0, 12) + "]" : "";
    }));
    await p.keyboard.press("Tab");
  }
  const covered = stops.filter(Boolean);
  say(covered.length === 0, `D1c ${w} no focus stop sits behind the pane (was nine: Copy, "All 21", three lands, four tabs)` + (covered.length ? ` -- ${[...new Set(covered)].join(", ")}` : ""));

  // (d) the pane says what it is a pane of.
  const named = await p.evaluate(() => {
    const e = [...document.querySelectorAll(".dense__bar .t-label")].filter((x) => x.getBoundingClientRect().height > 0);
    const txt = e.map((x) => x.textContent.replace(/\s+/g, " ").trim()).join(" ");
    const h1 = document.querySelector("h1").textContent.trim();
    const ver = document.querySelector(".pkghead__facts .mono").textContent.trim();
    return { txt, h1, ver, hasName: txt.includes(h1), hasVer: txt.includes(ver) };
  });
  say(named.hasName && named.hasVer,
      `D1d ${w} the pane carries the package and version in words ("${named.txt}")`);
  await ctx.close();
}

// (e) the mode exists only where "All" is offered.
{
  const ctx = await b.newContext({ viewport: { width: 1024, height: 768 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  await p.evaluate(() => document.querySelector('.dense__bar .seg [data-cols="all"]').click());
  await p.waitForTimeout(120);
  await p.setViewportSize({ width: 390, height: 844 });
  await p.waitForTimeout(300);
  const r = await p.evaluate(() => {
    const t = document.querySelector("#parts");
    const cur = document.querySelector(".dense__bar .seg [aria-current]");
    const rows = [...t.querySelectorAll("tbody tr:not(.group)")];
    return { pos: getComputedStyle(document.querySelector("#api")).position, cols: t.getAttribute("data-cols"),
      maxRow: Math.max(...rows.map((x) => x.getBoundingClientRect().height)),
      current: cur ? cur.textContent.trim() : "(none)", shown: cur ? cur.getBoundingClientRect().height > 0 : false,
      held: !!document.querySelector(".has-pinned"), wide: document.documentElement.scrollWidth > innerWidth };
  });
  say(r.pos !== "fixed" && !r.held, `D1e a mode entered at 1024 does not survive a narrowing to 390 (position: ${r.pos})`);
  say(r.cols !== "all" && r.maxRow <= 147, `D1e the set is coerced, so a row is a row again (cols=${r.cols}, tallest ${r.maxRow}px, cap 147)`);
  say(r.shown, `D1e the current item is a control the reader can see (${r.current})`);
  say(!r.wide, `D1e and the page does not scroll sideways (G4)`);
  await ctx.close();
  // A link is still a link: ?cols=all opened on a phone has to land somewhere.
  const phone = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const q = await phone.newPage();
  await q.goto(BASE + "registry/package-passive.html?cols=all", { waitUntil: "networkidle" });
  await q.waitForTimeout(200);
  const direct = await q.evaluate(() => ({ cols: document.querySelector("#parts").getAttribute("data-cols"),
    pos: getComputedStyle(document.querySelector("#api")).position, url: location.search }));
  say(direct.cols !== "all" && direct.pos !== "fixed",
      `D1e ?cols=all opened at 390 lands on a set that exists there (cols=${direct.cols}, url ${direct.url})`);
  await phone.close();
}

// ---- D1 (f): the restore this page owes, having taken it ----------------
// Gate 4: `scrollRestoration = "manual"` was set unconditionally, so a reload
// at scrollY 1000 landed at 0 -- and so did leaving for footprint.html and
// pressing Back, where a page with no table script keeps its 400. On 8,977
// rows, following a link and coming back is the commonest trip there is. The
// set and the reader's ROW ride in the history entry now; the tolerance below
// is one row, because a row restored under the head can sit up to its own
// height away from the scroll it was saved at.
for (const w of [1440, 1024]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
  const p = await ctx.newPage();
  const read = () => p.evaluate(READER);
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  await p.evaluate(() => window.scrollTo(0, 1000));
  await p.waitForTimeout(450);                 // the entry is written 250ms after a scroll
  const was = await read();
  say(was.scrollY >= 900, `D1f ${w} the reader is somewhere worth returning to (scrollY ${was.scrollY}, row ${was.name})`);
  await p.reload({ waitUntil: "networkidle" });
  await p.waitForTimeout(450);
  const again = await read();
  say(again.name === was.name && again.cols === was.cols && Math.abs(again.scrollY - was.scrollY) <= 40,
      `D1f ${w} a reload comes back to the same row in the same set (${was.name} at ${was.scrollY} -> ${again.name} at ${again.scrollY}, cols=${again.cols})`);
  await p.goto(BASE + "registry/footprint.html", { waitUntil: "networkidle" });
  await p.goBack({ waitUntil: "networkidle" });
  await p.waitForTimeout(450);
  const ret = await read();
  say(ret.name === was.name && ret.cols === was.cols && Math.abs(ret.scrollY - was.scrollY) <= 40,
      `D1f ${w} and so does Back from another document (${ret.name} at ${ret.scrollY})`);
  // The same trip taken from inside the pane: the row is in the frame, and
  // the set has to come back with it or the row means nothing.
  await p.evaluate(() => document.querySelector('.dense__bar .seg [data-cols="all"]').click());
  await p.waitForTimeout(160);
  await p.evaluate(() => { document.querySelector("#parts").scrollTop = 700; });
  await p.waitForTimeout(450);
  const deep = await read();
  await p.reload({ waitUntil: "networkidle" });
  await p.waitForTimeout(450);
  const mode = await read();
  say(mode.cols === "all" && mode.pinned && mode.name === deep.name,
      `D1f ${w} a reload in the mode comes back to the mode and the row (${deep.name} -> ${mode.name}, cols=${mode.cols}, ${mode.pinned ? "fixed" : "IN FLOW"})`);
  await ctx.close();
}

// ---- D6: the current landmark is readable, in every set ------------------
// "At any frame scroll in either direction" is a sweep, not a lucky position:
// the one scroll the gate's numbers came from (7px under the head, "arts",
// x -31) is one of forty here. At every step the landmark's position is
// PREDICTED from the rows' own geometry and compared, because a test that
// only inspects whatever happens to sit at the head's bottom inspects nothing
// at all when the offset is wrong -- which is how a first draft of this block
// passed with the 3q offset back in place. Three things are asked: the
// landmark is where the geometry says, no two landmarks ever share a band,
// and the one that is held reads, flush with the frame's left edge.
const SWEEP = `(async (sideways) => {
  const f = document.querySelector("#parts"), t = f.querySelector("table");
  const pinned = getComputedStyle(document.querySelector("#api")).position === "fixed";
  const headCell = t.querySelector("thead th");
  const span = (tr) => tr.querySelector("th > span");
  const bad = [];
  const seen = new Set();
  let checked = 0, held = 0, pushed = 0;
  const steps = 40;
  const span0 = pinned ? f.scrollHeight - f.clientHeight : document.documentElement.scrollHeight - innerHeight;
  for (let i = 0; i <= steps; i++) {
    const at = Math.round((span0 * i) / steps);
    if (pinned) f.scrollTop = at; else window.scrollTo(0, at);
    if (sideways) f.scrollLeft = f.scrollWidth;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const head = headCell.getBoundingClientRect();
    const frame = f.getBoundingClientRect();
    const port = { top: Math.max(frame.top, 0), bottom: Math.min(frame.bottom, innerHeight) };
    // A group ROW is never displaced -- the cell inside it is what sticks --
    // so a row's own box is its landmark's natural, unpinned position.
    const rows = [...t.querySelectorAll('tbody tr.group')].map((tr) => {
      const r = tr.getBoundingClientRect();
      return { tr, top: r.top, h: r.height, cell: tr.querySelector('th').getBoundingClientRect() };
    });
    // (1) no two landmarks share a band: the pile-up a sticky table cell
    // gives you for free, being bounded by the table and not its row group.
    const shown = rows.filter((g) => g.cell.bottom > port.top && g.cell.top < port.bottom);
    for (let a = 0; a < shown.length; a++)
      for (let c = a + 1; c < shown.length; c++)
        if (shown[a].cell.bottom > shown[c].cell.top + 0.5 && shown[a].cell.top < shown[c].cell.bottom - 0.5)
          bad.push(at + 'px: [' + span(shown[a].tr).textContent.trim().slice(0, 14) + '] overlaps [' + span(shown[c].tr).textContent.trim().slice(0, 14) + ']');
    let cur = null, next = null;
    for (const g of rows) {
      if (g.top <= head.bottom + 0.5) cur = g;
      else if (!next) next = g;
    }
    if (!cur || cur.cell.bottom <= port.top || cur.cell.top >= port.bottom) continue;
    checked++;
    seen.add(span(cur.tr).textContent.trim());
    // (2) predicted: pinned at the head's bottom, less whatever the next
    // landmark has already pushed it up by, and never above its own row.
    const shift = next ? Math.min(0, Math.round(next.top - head.bottom - cur.h)) : 0;
    const want = Math.max(cur.top, head.bottom + shift);
    if (Math.abs(cur.cell.top - want) > 1.5) {
      bad.push(at + 'px: [' + span(cur.tr).textContent.trim().slice(0, 14) + '] is at ' + Math.round(cur.cell.top) + ', not ' + Math.round(want) + ' (head bottom ' + Math.round(head.bottom) + ', shift ' + shift + ')');
      continue;
    }
    if (want > cur.top + 1) held++;
    if (shift < 0) { pushed++; continue; }   // on its way out, behind the head
    // (3) and it reads there.
    const sr = span(cur.tr).getBoundingClientRect();
    const hit = document.elementFromPoint(Math.round(sr.left + 3), Math.round(sr.top + sr.height / 2));
    const reads = !!(hit && (hit === span(cur.tr) || span(cur.tr).contains(hit) || hit.contains(span(cur.tr))));
    if (!reads) bad.push(at + 'px: the label is behind ' + (hit ? hit.tagName + '.' + (String(hit.className) || '') : 'nothing'));
    else if (Math.abs(sr.left - frame.left) > 1)
      bad.push(at + 'px: the label starts at x ' + Math.round(sr.left) + ', frame at ' + Math.round(frame.left));
  }
  if (pinned) { f.scrollTop = 0; f.scrollLeft = 0; } else window.scrollTo(0, 0);
  return { bad, checked, held, pushed, landmarks: seen.size, head: Math.round(headCell.getBoundingClientRect().height), span: Math.round(span0) };
})`;
for (const w of [1440, 1024]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package-passive.html", { waitUntil: "networkidle" });
  // Thirty rows in two groups put the second landmark among the last of them,
  // so a sweep over the real page never gets past the first one -- and a
  // handover that is never reached is a handover no assertion can hold. The
  // last group gets 24 more rows of its own (same shape as the K9 block
  // injecting lib/'s longest name: the test states the condition it tests).
  await p.evaluate(() => {
    const body = [...document.querySelectorAll("#parts tbody")].pop();
    const row = [...body.querySelectorAll("tr:not(.group)")].pop();
    for (let i = 0; i < 24; i++) body.appendChild(row.cloneNode(true));
  });
  for (const set of ["identity", "sourcing", "fab", "all"]) {
    await p.evaluate((s) => document.querySelector(`.dense__bar .seg [data-cols="${s}"]`).click(), set);
    await p.waitForTimeout(120);
    // In All the frame scrolls both ways, so the sweep is run sideways too --
    // that is where the label used to start at x -31, outside the frame.
    for (const sideways of set === "all" ? [0, 1] : [0]) {
      const r = await p.evaluate(`(${SWEEP})(${sideways})`);
      const where = `${set}@${w}${sideways ? " scrolled sideways" : ""}`;
      // The non-vacuity floor: a landmark was actually held (not merely sitting
      // in the flow), and the sweep got past the first one -- the pile-up D6
      // is about cannot happen until a second landmark arrives.
      say(r.bad.length === 0 && r.held >= 3 && r.landmarks >= 2,
          `D6 ${where} the landmark is where the geometry says and reads there (${r.checked} positions over ${r.span}px, ${r.held} held, ${r.pushed} mid-handover, ${r.landmarks} landmarks)` +
          (r.bad.length ? ` -- ${r.bad.slice(0, 3).join("; ")}${r.bad.length > 3 ? ` (+${r.bad.length - 3})` : ""}` : ""));
      say(r.head === 28, `D6 ${where} the head is the 4q the landmark's offset is derived from (${r.head}px)`);
    }
  }
  await ctx.close();
}

// ---- K9 (gate 3): an identifier is neither clipped nor broken badly -----
// The rule tools/wbr.py applies, and the only breaks the plate may show:
// after "_", or before a letter that follows a digit (an IPC token).
const LONGEST = "KICAD_ST_WLCSP_80_3_5X3_27MM_LAYOUT10X16_P0_35MM_STAGGER_OFFCENTER";
const PLATE = `(() => {
  const out = [];
  for (const e of document.querySelectorAll(".landcell__name")) {
    const walk = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    const glyphs = [];
    for (let n; (n = walk.nextNode()); ) for (let i = 0; i < n.length; i++) {
      const g = document.createRange(); g.setStart(n, i); g.setEnd(n, i + 1);
      const c = g.getClientRects()[0];
      if (c && c.width) glyphs.push({ ch: n.textContent[i], top: Math.round(c.top) });
    }
    const text = glyphs.map((g) => g.ch).join("");
    const starts = [];
    for (let i = 1; i < glyphs.length; i++) if (glyphs[i].top !== glyphs[i - 1].top) starts.push(i);
    // A "_" between two digits is a decimal point, not a joint (gate 4).
  const joint = (i) => (text[i - 1] === "_" && !(/[0-9]/.test(text[i - 2] || "") && /[0-9]/.test(text[i])))
    || (/[0-9]/.test(text[i - 1]) && /[A-Za-z]/.test(text[i]));
  const bad = starts.filter((i) => !joint(i));
    out.push({
      text,
      clipped: e.scrollHeight > e.clientHeight + 0.5,
      lines: starts.length + 1,
      bad: bad.map((i) => text.slice(Math.max(0, i - 6), i) + " / " + text.slice(i, i + 6)),
    });
  }
  const row = document.querySelector(".lands__row");
  const chips = [...new Set([...document.querySelectorAll(".landcell__state")].map((e) => Math.round(e.getBoundingClientRect().top)))];
  return { names: out, scrolls: row.scrollWidth > row.clientWidth + 1, chipLines: chips.length,
           wide: document.documentElement.scrollWidth > innerWidth };
})()`;
for (const [w, h] of [[1440, 900], [1024, 768], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  for (const page of ["registry/package.html", "registry/package-passive.html"]) {
    const p = await ctx.newPage();
    await p.goto(BASE + page, { waitUntil: "networkidle" });
    for (const stress of [0, 1]) {
      if (stress)
        // The premise was 28 characters. Of 332 footprints in lib/, 76 are
        // longer and the longest is 66 -- so the longest is what the plate is
        // tested with, not the names these pages happen to ship.
        await p.evaluate((n) => {
          const mark = (s) => [...s].map((ch, i) => {
            const pv = i ? s[i - 1] : "", nx = s[i + 1] || "";
            return ch + (((ch === "_" && nx && !(/[0-9]/.test(pv) && /[0-9]/.test(nx)))
              || (/[0-9]/.test(ch) && /[A-Za-z]/.test(nx))) ? "<wbr>" : "");
          }).join("");
          document.querySelector(".landcell__name").innerHTML = mark(n);
        }, LONGEST);
      const r = await p.evaluate(PLATE);
      const tag = `${page.split("/").pop()}@${w}${stress ? " + the 66-character name" : ""}`;
      const clipped = r.names.filter((n) => n.clipped);
      say(clipped.length === 0,
          `K9 ${tag} no identifier is clipped (${r.names.map((n) => n.lines + "L").join(",")})` +
          (clipped.length ? ` -- ${clipped.map((n) => n.text.slice(0, 24)).join(", ")}` : ""));
      const bad = r.names.flatMap((n) => n.bad);
      say(bad.length === 0,
          `K9 ${tag} every break falls after "_" or before an IPC token letter` +
          (bad.length ? ` -- ${bad.join(" | ")}` : ` (${r.names.reduce((a, n) => a + n.lines, 0)} lines over ${r.names.length} names)`));
      say(!r.scrolls && !r.wide && r.chipLines === 1,
          `K9 ${tag} the plate still fits: no scroll either way, chips on one line`);
    }
    await p.close();
  }
  await ctx.close();
}

// ---- K9: the break marks themselves -------------------------------------
// Geometry alone cannot hold this rule up. A name only breaks when it has to,
// so the shipped names break at a legal joint whatever the stylesheet asks
// for (SOP8P65X490X110N does, even with `overflow-wrap: anywhere`), and a
// test that injects a long name supplies its own marks and is then measuring
// the test. What IS checkable is the markup: every joint carries a mark and
// nothing else does. The rule is written out again here rather than imported
// from tools/wbr.py, so the tool and the test are two expressions of it.
const MARKS = `(() => {
  const rule = (s) => [...s].map((ch, i) => {
    const pv = i ? s[i - 1] : '', nx = s[i + 1] || '';
    const joint = (ch === '_' && nx && !(/[0-9]/.test(pv) && /[0-9]/.test(nx)))
      || (/[0-9]/.test(ch) && /[A-Za-z]/.test(nx));
    return ch + (joint ? '<wbr>' : '');
  }).join('');
  const out = [];
  for (const e of document.querySelectorAll('.landcell__name, .fphead h1')) {
    const html = e.innerHTML.trim();
    const text = html.replace(/<wbr\\s*\\/?>/g, '');
    out.push({ ok: html === rule(text), html, want: rule(text) });
  }
  return out;
})`;
{
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  for (const page of ["registry/package.html", "registry/package-passive.html", "registry/package-loading.html",
                      "registry/package-error.html", "registry/footprint.html", "registry/footprint-pending.html",
                      "registry/footprint-nobody.html", "registry/footprint-viewer-error.html"]) {
    const p = await ctx.newPage();
    await p.goto(BASE + page, { waitUntil: "networkidle" });
    const r = await p.evaluate(`(${MARKS})()`);
    const wrong = r.filter((x) => !x.ok);
    say(r.length > 0 && wrong.length === 0,
        `K9 ${page.split("/").pop()} every identifier is marked at its joints and nowhere else (${r.length})` +
        (wrong.length ? ` -- ${wrong.map((x) => x.html + " should be " + x.want).slice(0, 2).join(" | ")}` : ""));
    await p.close();
  }
  await ctx.close();
}

// ---- K9: the other identifier -- the one a footprint page is named by ---
// The plate is not the only place a land name is set as one word. The title
// carries the same rule and the same marks (tools/wbr.py), and it was the
// place the rule did NOT hold: with `overflow-wrap: anywhere` and no marks,
// lib/'s 66-character name broke "T10X16 / _P0_35" and "ER_OFF / CENTER" at
// 390 -- the gate's own defect, one page over.
const IDENT = `((sel) => {
  const e = document.querySelector(sel);
  const walk = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
  const glyphs = [];
  for (let n; (n = walk.nextNode()); ) for (let i = 0; i < n.length; i++) {
    const g = document.createRange(); g.setStart(n, i); g.setEnd(n, i + 1);
    const c = g.getClientRects()[0];
    if (c && c.width) glyphs.push({ ch: n.textContent[i], top: Math.round(c.top) });
  }
  const text = glyphs.map((g) => g.ch).join('');
  const starts = [];
  for (let i = 1; i < glyphs.length; i++) if (glyphs[i].top !== glyphs[i - 1].top) starts.push(i);
  const joint = (i) => (text[i - 1] === '_' && !(/[0-9]/.test(text[i - 2] || '') && /[0-9]/.test(text[i])))
    || (/[0-9]/.test(text[i - 1]) && /[A-Za-z]/.test(text[i]));
  const bad = starts.filter((i) => !joint(i));
  // A title is not a box with a reserved height: nothing can cut it unless
  // something asks for an overflow, so that is what is checked. (On the plate
  // the cell DID ask -- overflow hidden, with three reserved lines -- which is
  // why the plate's own test compares the two heights instead.)
  const ov = getComputedStyle(e);
  return { text, lines: starts.length + 1, overflow: ov.overflow,
           clipped: ov.overflow !== 'visible' && e.scrollHeight > e.clientHeight + 0.5,
           bad: bad.map((i) => text.slice(Math.max(0, i - 6), i) + ' / ' + text.slice(i, i + 6)) };
})`;
for (const [w, h] of [[1440, 900], [1024, 768], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  for (const page of ["registry/footprint.html", "registry/footprint-nobody.html"]) {
    const p = await ctx.newPage();
    await p.goto(BASE + page, { waitUntil: "networkidle" });
    for (const stress of [0, 1]) {
      if (stress)
        await p.evaluate((n) => {
          const mark = (s) => [...s].map((ch, i) => {
            const pv = i ? s[i - 1] : "", nx = s[i + 1] || "";
            return ch + (((ch === "_" && nx && !(/[0-9]/.test(pv) && /[0-9]/.test(nx)))
              || (/[0-9]/.test(ch) && /[A-Za-z]/.test(nx))) ? "<wbr>" : "");
          }).join("");
          document.querySelector(".fphead h1").innerHTML = mark(n);
        }, LONGEST);
      const r = await p.evaluate(`(${IDENT})('.fphead h1')`);
      const tag = `${page.split("/").pop()}@${w}${stress ? " + the 66-character name" : ""}`;
      say(r.bad.length === 0 && !r.clipped,
          `K9 ${tag} the title breaks only at the name's joints (${r.lines}L, overflow: ${r.overflow})` +
          (r.bad.length ? ` -- ${r.bad.join(" | ")}` : "") + (r.clipped ? " -- CLIPPED" : ""));
    }
    await p.close();
  }
  await ctx.close();
}

// ---- B4: the plate exception, at all three widths ----------------------
for (const [w, h] of [[1440, 900], [1024, 768], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  for (const page of ["registry/package.html", "registry/package-passive.html"]) {
    const p = await ctx.newPage();
    await p.goto(BASE + page, { waitUntil: "networkidle" });
    const r = await p.evaluate(() => {
      const cells = [...document.querySelectorAll(".lands .landcell")];
      const box = (e) => { const c = getComputedStyle(e); return { bg: c.backgroundColor, sh: c.boxShadow, bd: c.borderTopWidth }; };
      return {
        n: cells.length,
        tops: [...new Set(cells.map((e) => Math.round(e.getBoundingClientRect().top)))],
        boxed: cells.filter((e) => { const x = box(e); return x.bg !== "rgba(0, 0, 0, 0)" || x.sh !== "none" || x.bd !== "0px"; }).length,
        kids: cells.map((e) => [...e.children].map((c) => c.className).join("+")),
        chips: cells.map((e) => e.querySelectorAll(".chip").length),
      };
    });
    say(r.tops.length === 1, `B4 ${page}@${w} plate is one row (${r.n} cells, ${r.tops.length} distinct tops)`);
    say(r.boxed === 0, `B4 ${page}@${w} no cell has a fill, ring or border (${r.boxed} boxed)`);
    say(new Set(r.kids).size === 1 && r.kids[0] === "landcell__draw+landcell__name+landcell__state",
        `B4 ${page}@${w} under each drawing: an identifier and one state (${r.kids[0]})`);
    say(r.chips.every((c) => c === 1), `B4 ${page}@${w} exactly one state chip a cell (${r.chips.join(",")})`);
    await p.close();
  }
  await ctx.close();
}

// ---- B4 hover: colour only ---------------------------------------------
{
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + "registry/package.html", { waitUntil: "networkidle" });
  const before = await p.evaluate(() => { const e = document.querySelector(".lands .landcell"); const r = e.getBoundingClientRect(); return { bg: getComputedStyle(e).backgroundColor, w: r.width, h: r.height }; });
  await p.hover(".lands .landcell");
  const after = await p.evaluate(() => { const e = document.querySelector(".lands .landcell"); const r = e.getBoundingClientRect(); return { bg: getComputedStyle(e).backgroundColor, w: r.width, h: r.height }; });
  say(before.bg === after.bg && before.w === after.w && before.h === after.h,
      `B4 hover adds no fill and moves nothing (${before.bg} -> ${after.bg}, ${before.w}x${before.h} -> ${after.w}x${after.h})`);
  await ctx.close();
}

// ---- Y8: nothing below 13px, on every page -----------------------------
{
  const fs = await import("node:fs");
  const PAGES = ["site", "registry"].flatMap((d) =>
    fs.readdirSync(new URL(`../${d}/`, import.meta.url)).filter((f) => f.endsWith(".html")).map((f) => `${d}/${f}`));
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const small = [];
  for (const rel of PAGES) {
    const p = await ctx.newPage();
    await p.goto(BASE + rel, { waitUntil: "networkidle" });
    const r = await p.evaluate(() => {
      const out = [];
      for (const e of document.querySelectorAll("body *")) {
        if (e.closest("svg")) continue;
        if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
        const px = parseFloat(getComputedStyle(e).fontSize);
        if (px < 13) out.push(`${e.tagName}.${typeof e.className === "string" ? e.className : ""}=${px.toFixed(2)}`);
        const bp = parseFloat(getComputedStyle(e, "::before").fontSize);
        const bc = getComputedStyle(e, "::before").content;
        if (bc && bc !== "none" && bc !== "normal" && bp < 13) out.push(`${e.tagName}::before=${bp.toFixed(2)}`);
      }
      return [...new Set(out)];
    });
    if (r.length) small.push(`${rel}: ${r.join(" | ")}`);
    await p.close();
  }
  say(small.length === 0, `Y8 no rendered text below 13px${small.length ? ": " + small.join(" ;; ") : ""}`);
  await ctx.close();
}

await b.close();
console.log(bad ? `${bad} failures` : "D4, B4 and Y8 all pass");
process.exit(bad ? 1 : 0);
