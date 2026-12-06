/* The one script the prototypes load. Nothing here is required for a page to
   be complete: with JavaScript off, every figure is drawn, every tab panel is
   present, and every control is a link that works. (DESIGN-CHECKLIST M2.)

   1. marks the document as scripted, which is what un-draws the figures
   2. draws each figure once when it arrives (DESIGN.md §6)
   3. the ?grid overlay, for checking the 7px rhythm
   4. copy buttons on code blocks
   5. the tab and column-set controls, which are real links the script
      upgrades so a click does not reload */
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

  /* --- 5. tabs and column sets ------------------------------------------- */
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
     hiding, so switching sets cannot reflow the rows it keeps. */
  [].slice.call(document.querySelectorAll("[data-colset]")).forEach(function (group) {
    var frame = document.getElementById(group.getAttribute("data-colset"));
    [].slice.call(group.querySelectorAll("a[data-cols]")).forEach(function (a) {
      a.addEventListener("click", function (ev) {
        ev.preventDefault();
        frame.setAttribute("data-cols", a.getAttribute("data-cols"));
        // The toolbar is a sibling of the frame, so a note that answers to the
        // set has to read it from an ancestor both of them share.
        var owner = frame.closest("section");
        if (owner) owner.setAttribute("data-cols", a.getAttribute("data-cols"));
        [].slice.call(group.querySelectorAll("a[data-cols]")).forEach(function (b) {
          b.removeAttribute("aria-current");
        });
        a.setAttribute("aria-current", "page");
      });
    });
  });
})();
