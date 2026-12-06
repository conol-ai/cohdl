// cohdl.org home. External on purpose: the site's CSP allows no inline script.
// Without this file the page is complete; it adds the copy button's feedback
// and lets the two marked-up figures draw themselves once as they arrive.
(() => {
  const root = document.documentElement;
  root.classList.add("js");
  if (new URLSearchParams(location.search).has("grid")) root.classList.add("show-grid");

  document.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-copy]");
    if (!button) return;
    const source = document.querySelector(button.dataset.copy);
    const status = button.querySelector("[data-copy-status]") ?? button;
    const label = status.textContent;
    try {
      await navigator.clipboard.writeText(source.textContent.trim());
      status.textContent = "Copied";
    } catch {
      // No clipboard permission: select the command so one keystroke copies it.
      getSelection().selectAllChildren(source);
      status.textContent = "Selected";
    }
    setTimeout(() => (status.textContent = label), 1800);
  });

  const figures = document.querySelectorAll(".draw, .mark");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (still || !("IntersectionObserver" in window)) {
    figures.forEach((figure) => figure.classList.add("is-drawn"));
    return;
  }
  const seen = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add("is-drawn");
        seen.unobserve(entry.target);
      }
    },
    { threshold: 0.45 },
  );
  figures.forEach((figure) => seen.observe(figure));
})();
