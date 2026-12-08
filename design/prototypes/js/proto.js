/* The one script the prototypes load. Nothing here is required for a page to
   be complete: with JavaScript off, every figure is drawn, every tab panel is
   present, and every control is a link that works. (DESIGN-CHECKLIST M2.)

   1. marks the document as scripted, which is what un-draws the figures
   2. draws each figure once when it arrives (DESIGN.md §6)
   3. the ?grid overlay, for checking the 7px rhythm
   4. copy buttons on code blocks
   5. the alternates list, summarised -- the one rule here that is about
      DATA rather than behaviour (D4)
   6. the tab and column-set controls, which are real links the script
      upgrades so a click does not reload
   7. the current group row, marked so that one landmark sticks (D6) */
(function () {
  var doc = document.documentElement;
  doc.classList.add("js");

  /* --- 2. the draw-in ----------------------------------------------------- */
  /* .draw is a figure that strokes itself in; .mark is the correction,
     which rings and annotates itself. Both draw once, on arrival. */
  var figures = [].slice.call(document.querySelectorAll(".draw, .mark"));
  var still =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (still || !("IntersectionObserver" in window)) {
    figures.forEach(function (f) {
      /* classList, not className: on an SVG element className is an
         SVGAnimatedString and assigning to it does nothing. */
      f.classList.add("is-drawn");
    });
  } else {
    var obs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.intersectionRatio < 0.45) return;
          e.target.classList.add("is-drawn");
          obs.unobserve(e.target);
        });
      },
      { threshold: [0.45] }
    );
    figures.forEach(function (f) {
      obs.observe(f);
    });
  }

  /* --- 3. the grid overlay ------------------------------------------------ */
  if (/[?&]grid\b/.test(location.search)) doc.classList.add("show-grid");

  /* --- 4. copy --------------------------------------------------------- */
  [].slice.call(document.querySelectorAll("[data-copy]")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      var src = document.getElementById(btn.getAttribute("data-copy"));
      if (!src || !navigator.clipboard) return;
      navigator.clipboard.writeText(src.textContent.replace(/^\s+|\s+$/g, ""));
      var was = btn.textContent;
      btn.textContent = "Copied";
      setTimeout(function () {
        btn.textContent = was;
      }, 1400);
    });
  });

  /* --- 5. the alternates list --------------------------------------------- */
  /* D4, gate 5: a cap on a row's height has to hold for any data, not for the
     package that happens to be open. A part's alternates are a list of any
     length -- five names took the Sourcing row to 161px against the 147 cap
     at 390, and put 139px on the "All" table at 1440 (1332 -> 1471, in a
     1200px frame) -- so the cell shows the first two names and a count, on
     one line.
     The whole list stays in `data-alts`, because a summary that threw the
     rest away would throw away sorting by how many alternates a part has,
     which is the one thing the separate count column used to offer. */
  function alternates(td) {
    var all = td.getAttribute("data-alts");
    if (all === null) {
      all = td.textContent.replace(/^\s+|\s+$/g, "");
      td.setAttribute("data-alts", all);
    }
    var names = [];
    all.split(",").forEach(function (n) {
      n = n.replace(/^\s+|\s+$/g, "");
      if (n) names.push(n);
    });
    var span = document.createElement("span");
    span.className = "alts";
    span.textContent = names.slice(0, 2).join(", ");
    if (names.length > 2) {
      var more = document.createElement("span");
      more.className = "alts__more";
      more.textContent = " +" + (names.length - 2);
      span.appendChild(more);
    }
    td.textContent = "";
    td.appendChild(span);
  }
  function summarise() {
    [].slice.call(document.querySelectorAll(".c-alts")).forEach(alternates);
  }
  summarise();
  /* The only thing this file puts on `window`, and it is there for the test:
     a rule is a rule only if it holds for data these pages do not ship, so
     verify.mjs writes five names into `data-alts` and re-runs the rule --
     the same shape as the K9 blocks injecting lib/'s longest name. */
  window.__alternates = summarise;

  /* --- 6. tabs and column sets ------------------------------------------- */
  /* Each group is a set of <a href="#panel"> inside [data-tabs]; the panels
     are siblings carrying [data-panel]. Without the script the anchors are
     ordinary in-page links and every panel is visible. */
  [].slice.call(document.querySelectorAll("[data-tabs]")).forEach(function (group) {
    var scope = document.getElementById(group.getAttribute("data-tabs")) || document;
    var links = [].slice.call(group.querySelectorAll("a[href^='#']"));
    var panels = links.map(function (a) {
      return scope.querySelector("[data-panel='" + a.getAttribute("href").slice(1) + "']");
    });
    var show = function (i) {
      panels.forEach(function (p, j) {
        if (p) p.hidden = j !== i;
      });
      links.forEach(function (a, j) {
        if (j === i) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      });
    };
    var start = links.findIndex(function (a) {
      return a.hasAttribute("aria-current");
    });
    show(start < 0 ? 0 : start);
    links.forEach(function (a, i) {
      a.addEventListener("click", function (ev) {
        ev.preventDefault();
        show(i);
        if (group.hasAttribute("data-scroll")) scope.scrollIntoView({ block: "start" });
      });
    });
  });

  /* The column set is one attribute on the table's wrapper; CSS does the
     hiding, so switching sets cannot reflow the rows it keeps.

     "All" is more than a set: it pins the section under the bar as a pane,
     because that is the only place a frame-sticky head holds over its rows at
     every page scroll position (DESIGN.md 5.3). A mode you can enter is a
     mode you must be able to leave -- by Escape, by Back, or by choosing
     another set -- and leave standing on the row you were reading. That is
     what the rest of this block is: CHECKLIST D1 (a) the reader's place,
     (b) the two exits, (c) nothing focusable behind the pane, (e) no mode at
     a width where "All" is not offered. */
  [].slice.call(document.querySelectorAll("[data-colset]")).forEach(function (group) {
    var frame = document.getElementById(group.getAttribute("data-colset"));
    if (!frame) return;
    /* The toolbar is a sibling of the frame, so a note that answers to the
       set has to read it from an ancestor both of them share. */
    var owner = frame.closest("section");
    var cell = owner && owner.parentElement; /* the grid cell the pane leaves */
    var stop = owner && owner.closest("main");
    var links = [].slice.call(group.querySelectorAll("a[data-cols]"));
    var narrow = window.matchMedia("(max-width: 47rem)");
    var MODE = "all";
    var mark = null; /* where the reader was when the pane went up */
    var fallback = frame.getAttribute("data-cols");
    if (fallback === MODE) fallback = "identity";

    /* Where the reader is on this page is this script's business, because
       only it knows whether they are in the pane or the page. The browser
       consults this flag AFTER popstate, so leaving "auto" on -- or handing
       it back during the traversal that leaves the mode -- restores the
       scroll recorded for the entry and overwrites the row we just worked
       out. Every restore below is explicit instead.
       D1 (f), gate 4: taking the flag is taking an obligation. A reload at
       scrollY 1000 landed at 0, and so did leaving for footprint.html and
       pressing Back -- and on 8,977 rows, following a link and coming back
       is the commonest trip there is. So the set and the reader's ROW ride
       in the history entry (remember), and load, a bfcache pageshow and
       every traversal put them back (resume). The row, not the offset: it is
       the same thing D1 (a) carries across the pane, and it survives a
       reflow the offset would not -- but only where a row is where the
       reader is, which is what inTable() below is for (gate 5). */
    if ("scrollRestoration" in history) history.scrollRestoration = "manual";

    function cols() {
      return frame.getAttribute("data-cols");
    }
    function height(sel) {
      var e = document.querySelector(sel);
      return e ? e.getBoundingClientRect().height : 0;
    }
    /* D1 (e): at or below 47rem "All" is not offered (D4), so no link, no
       URL and no resize can put the page in a mode that does not exist
       there. The stylesheet refuses to pin at that width; only this can
       move the set, and the current item is never a hidden control. */
    function allowed(c) {
      return c === MODE && narrow.matches ? fallback : c;
    }
    function url(c) {
      return location.pathname + "?cols=" + c + location.hash;
    }
    function asked() {
      var m = /[?&]cols=([a-z]+)/.exec(location.search);
      return m ? m[1] : "";
    }

    /* The row the reader is on. In the page it is the first row clear of the
       bar and the head; in the pane, the first clear of the frame's head.
       Carrying it across the transition is what makes the mode a view of the
       same table rather than a different place. */
    function rowAt(top) {
      /* Data rows only. A group row is a sticky landmark, so its rect is
         always just under the head -- ask which row is below the head and a
         stuck group row answers every time, which is how the frame came to
         scroll to 0 whatever the reader was reading. */
      var rows = frame.querySelectorAll("tbody tr:not(.group)");
      for (var i = 0; i < rows.length; i++)
        if (rows[i].getBoundingClientRect().bottom > top + 1) return rows[i];
      return null;
    }
    /* What stands between the top of the frame and the first row anyone can
       actually read: the head, and the group row stuck under it. Leave the
       landmark out and the row the reader was on arrives half behind it. */
    function headH() {
      var th = frame.querySelector("thead th");
      return th ? th.getBoundingClientRect().height : 0;
    }
    function readable() {
      var g = frame.querySelector("tbody tr.group th");
      return headH() + (g ? g.getBoundingClientRect().height : 0);
    }
    /* A row's identifier is its key: it is in the markup, it is unique in
       this table, and it means the same thing after a reload. */
    function rowKey(r) {
      var c = r && r.querySelector("th, td");
      return c ? c.textContent.trim() : null;
    }
    function rowByKey(k) {
      var rows = frame.querySelectorAll("tbody tr:not(.group)");
      for (var i = 0; i < rows.length; i++) if (rowKey(rows[i]) === k) return rows[i];
      return null;
    }
    /* The row under the head, wherever the reader is reading it. */
    function reading() {
      return cols() === MODE
        ? rowAt(frame.getBoundingClientRect().top + readable())
        : rowAt(height(".bar") + readable());
    }
    /* ... and putting one back there. */
    function showRow(r) {
      if (!r) return false;
      if (cols() === MODE)
        frame.scrollTop +=
          r.getBoundingClientRect().top - (frame.getBoundingClientRect().top + readable());
      else
        window.scrollTo(
          0,
          window.scrollY + r.getBoundingClientRect().top - (height(".bar") + readable())
        );
      return true;
    }
    /* Is the reader IN the table? A sticky head is displaced from its own
       table's top for exactly as long as the table spans the line it sticks
       to, so that displacement is the question -- and it answers the same
       way in the pane, where the head sticks inside the frame, and at 390,
       where the head does not stick at all and the answer is always no.
       D1 (f), gate 5: the row is the reader's place only while the head is
       stuck over it. Above the table there is no row to come back to, and
       saying "the first one" threw a reader who had never reached the table
       onto it: a reload at scrollY 300 or 700 landed at 784. */
    function inTable() {
      var th = frame.querySelector("thead th"),
        tbl = frame.querySelector("table");
      if (!th || !tbl) return false;
      return th.getBoundingClientRect().top - tbl.getBoundingClientRect().top > 1;
    }
    /* D1 (f). What the entry remembers: the set, the row the head is stuck
       over, the page scroll for every other position of the reader -- and
       the frame's own sideways position, which in "All" is half of where
       they were (gate 5: it came back 120 -> 0 on every trip). */
    var saving = 0;
    function remember() {
      var st = history.state || {};
      history.replaceState(
        {
          cols: cols(),
          pushed: !!st.pushed,
          row: inTable() ? rowKey(reading()) : null,
          y: window.scrollY,
          x: frame.scrollLeft,
        },
        "",
        location.href
      );
    }
    function rememberSoon() {
      if (saving) return;
      saving = setTimeout(function () {
        saving = 0;
        remember();
      }, 250);
    }
    function resume(st) {
      if (!st) return;
      if (st.cols) {
        var want = allowed(st.cols);
        if (want !== cols()) apply(want);
      }
      /* The set first, because it decides what the frame's width is;
         sideways next, because showRow only moves the other axis. */
      if (typeof st.x === "number") frame.scrollLeft = st.x;
      if (!(st.row && showRow(rowByKey(st.row))) && typeof st.y === "number")
        window.scrollTo(0, st.y);
    }
    window.addEventListener("scroll", rememberSoon, { passive: true });
    frame.addEventListener("scroll", rememberSoon, { passive: true });
    /* Leaving for another document is the one case with no second chance. */
    window.addEventListener("pagehide", remember);

    /* D1 (a). A fixed pane is out of flow: without this the document fell
       from 2268px to 994px, the browser clamped the reader's scroll to 94,
       and leaving the mode dropped them 1,000px from the row they were on.
       Measure first, pin second. */
    function hold(on) {
      if (!cell) return;
      if (on) {
        var h = Math.round(cell.getBoundingClientRect().height / 7) * 7;
        cell.style.setProperty("--pin-h", h + "px");
        cell.classList.add("has-pinned");
      } else {
        cell.classList.remove("has-pinned");
        cell.style.removeProperty("--pin-h");
      }
    }

    /* D1 (c). Nine focus stops sat behind the pane: Copy, "All 21", three
       land links and four package tabs. Every sibling of the pane's
       ancestors inside <main> goes inert, so Tab from the bar's last link
       lands on the column-set control. The bar itself is NOT covered -- the
       pane starts below it -- and the skip link stays first in the tab
       order (K3). */
    function shroud(on) {
      if (!owner || !stop) return;
      for (var n = owner; n && n !== stop; n = n.parentElement) {
        var kin = n.parentElement ? n.parentElement.children : [];
        for (var i = 0; i < kin.length; i++) if (kin[i] !== n) kin[i].inert = on;
      }
    }

    function set(c) {
      frame.setAttribute("data-cols", c);
      if (owner) owner.setAttribute("data-cols", c);
      links.forEach(function (a) {
        if (a.getAttribute("data-cols") === c) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      });
    }

    function apply(c) {
      c = allowed(c);
      var was = cols();
      if (c === was) return;
      if (c === MODE) {
        var row = rowAt(height(".bar") + readable());
        mark = { y: window.scrollY, row: row };
        hold(true);
        set(c);
        shroud(true);
        /* The page is held where it was: the document is still its full
           length, so this is a no-op unless the browser's scroll anchoring
           chased the rows out of flow. */
        window.scrollTo(0, mark.y);
        if (row)
          frame.scrollTop +=
            row.getBoundingClientRect().top - (frame.getBoundingClientRect().top + readable());
      } else if (was === MODE) {
        var at = rowAt(frame.getBoundingClientRect().top + readable());
        var same = mark && at === mark.row;
        shroud(false);
        set(c);
        frame.scrollTop = 0;
        hold(false);
        /* Unmoved inside the pane: the scroll they had, to the pixel.
           Moved: the row they ended on, under the head where the pane had
           it. Either way the reader leaves looking at the same row. */
        if (same) window.scrollTo(0, mark.y);
        else if (at)
          window.scrollTo(
            0,
            window.scrollY + at.getBoundingClientRect().top - (height(".bar") + readable())
          );
        mark = null;
      } else {
        set(c);
      }
      if (c !== MODE) fallback = c;
    }

    links.forEach(function (a) {
      a.addEventListener("click", function (ev) {
        ev.preventDefault();
        var c = allowed(a.getAttribute("data-cols"));
        /* D1 (b): entering pushes an entry, so Back leaves the mode instead
           of leaving the site. The set is in the URL either way (D5). The
           entry is stamped `pushed` because only an entry WE pushed may be
           left with history.back(): see Escape below. */
        history.pushState({ cols: c, pushed: true }, "", url(c));
        apply(c);
      });
    });

    /* D1 (b): Escape is the other exit. Back where WE pushed the entry --
       one mechanism, so the two exits cannot disagree -- and a plain
       replacement otherwise.
       Gate 4: the test for "otherwise" used to be `state.cols === MODE`,
       and the startup below stamps the arrival entry with exactly that, so
       the branch was unreachable and Escape on a shared ?cols=all link went
       back to whatever page the reader came from -- off the page, which is
       the one thing an exit may not do. The stamp is what tells them apart. */
    document.addEventListener("keydown", function (ev) {
      if (ev.key !== "Escape" || cols() !== MODE) return;
      ev.preventDefault();
      if (history.state && history.state.cols === MODE && history.state.pushed) history.back();
      else {
        history.replaceState({ cols: fallback, pushed: false }, "", url(fallback));
        apply(fallback);
      }
    });

    window.addEventListener("popstate", function () {
      apply((history.state && history.state.cols) || asked() || fallback);
    });

    narrow.addEventListener("change", function () {
      if (!narrow.matches || cols() !== MODE) return;
      history.replaceState({ cols: fallback, pushed: false }, "", url(fallback));
      apply(fallback);
    });

    /* What the entry already knows, read BEFORE anything is stamped over it:
       a reload of a ?cols=all entry runs the block below, and stamping a
       fresh state there is how the first attempt at D1 (f) lost the row it
       had just saved -- the reader came back to the mode and to row one. */
    var entry = history.state;
    if (asked()) {
      var want = allowed(asked());
      /* An arrival is not a push: `pushed` stays false unless this page set
         it, or Escape would go back to the page the link came from (D1 b,
         gate 4). A reload keeps whatever the entry already carried. */
      history.replaceState(
        {
          cols: want,
          pushed: !!(entry && entry.pushed),
          row: entry ? entry.row : null,
          y: entry ? entry.y : undefined,
        },
        "",
        url(want)
      );
      apply(want);
    }
    resume(entry);
    /* A font swap or a late stylesheet moves the rows under the restore, so
       it is taken again when everything has loaded -- unless the reader has
       touched the page by then, in which case they are where they want. */
    if (document.readyState !== "complete") {
      var touched = false;
      ["wheel", "touchstart", "keydown", "mousedown"].forEach(function (e) {
        window.addEventListener(e, function () { touched = true; }, { once: true, passive: true });
      });
      window.addEventListener("load", function () {
        if (!touched) resume(history.state);
      });
    }
    window.addEventListener("pageshow", function (ev) {
      if (ev.persisted) resume(history.state);
    });
  });

  /* --- 7. the current landmark ------------------------------------------- */
  /* A worked table's group rows are its landmarks, and exactly one of them is
     current. Chrome bounds a sticky table cell to the TABLE rather than to
     its row group, so left to CSS every group row the reader has scrolled
     past stays pinned at the head's bottom: the labels stack, and the stale
     one paints over the live one (CHECKLIST D6). So the current row is
     marked and only the marked one takes a sticky offset. With no script the
     landmarks simply sit in the flow, which is what they are. */
  [].slice.call(document.querySelectorAll(".dense--long")).forEach(function (frame) {
    var groups = [].slice.call(frame.querySelectorAll("tbody tr.group"));
    var head = frame.querySelector("thead th");
    if (!groups.length || !head) return;
    var queued = false;

    function mark() {
      queued = false;
      /* Where a landmark would stick: the head's own bottom edge, wherever
         the head is -- under the bar, at the frame's top, or still down the
         page before the table has been reached. */
      var edge = head.getBoundingClientRect().bottom;
      var current = null;
      var next = null;
      groups.forEach(function (g) {
        /* The CELL is what sticks, so the row's own box stays where the flow
           put it: its top is the landmark's honest position. */
        if (g.getBoundingClientRect().top <= edge + 0.5) current = g;
        else if (!next) next = g;
      });
      groups.forEach(function (g) {
        if (g === current) g.setAttribute("data-stuck", "");
        else {
          g.removeAttribute("data-stuck");
          g.style.removeProperty("--stuck-shift");
        }
      });
      /* And it is pushed out by the next one rather than painted over by it:
         once the incoming landmark touches this one, this one rises with it
         and goes behind the head, which is opaque and above it. Without this
         the two labels overlap for a row's worth of scrolling and neither
         can be read (D6). */
      if (current) {
        var room = next
          ? next.getBoundingClientRect().top - edge - current.getBoundingClientRect().height
          : 0;
        current.style.setProperty("--stuck-shift", (room < 0 ? Math.round(room) : 0) + "px");
      }
    }
    function queue() {
      if (queued) return;
      queued = true;
      requestAnimationFrame(mark);
    }

    mark();
    window.addEventListener("scroll", queue, { passive: true });
    frame.addEventListener("scroll", queue, { passive: true });
    window.addEventListener("resize", queue);
    /* A column set changes every row's position, and it changes an
       attribute, not the scroll. */
    if (window.MutationObserver)
      new MutationObserver(queue).observe(frame, { attributes: true, attributeFilter: ["data-cols"] });
  });
})();
