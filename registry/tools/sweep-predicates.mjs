// L4 (iii) (a)-(e): what is true of a page that the old sheet has left. Each
// predicate returns what it found, not a verdict, so a control can show the
// same code failing (L5) and a failure can say how many and which.
//
// Runs inside the page. `asset` is the one stylesheet `dist/client/index.html`
// names, as an absolute URL.
export function measure(asset) {
  const own = element => [...element.childNodes].some(node => node.nodeType === 3 && node.textContent.trim() !== '');
  const describe = element => {
    const cls = typeof element.className === 'string' && element.className.trim() ? '.' + element.className.trim().split(/\s+/).join('.') : '';
    return element.tagName.toLowerCase() + cls;
  };
  // (a) One stylesheet, counted by identity: a `link` and the sheet object it
  // made are two references to one URL, not two sheets.
  const sheets = [...document.styleSheets];
  const links = [...document.querySelectorAll('link[rel~="stylesheet"]')].map(link => link.href);
  const identities = [...new Set([...sheets.map(sheet => sheet.href), ...links].filter(Boolean))].sort();
  const anonymous = sheets.filter(sheet => !sheet.href).length;
  const adopted = document.adoptedStyleSheets.length;
  // (b2) A rule is counted once, at the top level, if its text names the seam
  // anywhere inside it: a grouping rule's text includes its children's.
  let seamRules = 0, unreadable = 0;
  for (const sheet of sheets) {
    let rules;
    try { rules = [...sheet.cssRules]; } catch { unreadable++; continue; }
    for (const rule of rules) if (/legacy-page|@scope/.test(rule.cssText)) seamRules++;
  }
  const all = [...document.querySelectorAll('*')];
  const main = document.querySelector('main');
  const notPlex = [], uppercase = [], image = [], radius = [], shadow = [];
  const px = value => value.split(/\s+/).some(part => part.endsWith('%') ? parseFloat(part) > 0 : parseFloat(part) > 1);
  for (const element of all) {
    const style = getComputedStyle(element);
    if (main && main.contains(element) && own(element) && !/^"?IBM Plex (Sans|Mono)"?/.test(style.fontFamily)) notPlex.push(describe(element));
    if (style.textTransform === 'uppercase') uppercase.push(describe(element));
    if (style.backgroundImage !== 'none' || (style.backdropFilter && style.backdropFilter !== 'none')) image.push(describe(element));
    if (['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'].some(corner => px(style[corner]))) radius.push(describe(element));
    // The one shadow §5 allows is on an open dialog; an inset shadow is an edge.
    if (style.boxShadow !== 'none') {
      const layers = style.boxShadow.split(/,(?![^(]*\))/);
      const outer = layers.some(layer => !/\binset\b/.test(layer));
      if (outer && !(element.tagName === 'DIALOG' && element.open)) shadow.push(describe(element));
    }
  }
  return {
    identities, anonymous, adopted, asset,
    legacy: document.querySelectorAll('.legacy-page').length,
    seamRules, unreadable,
    notPlex, uppercase, image, radius, shadow,
  };
}

// The verdicts, in the order L4 (iii) gives them. `true` is a pass.
export function verdicts(m) {
  return {
    a: m.identities.length === 1 && m.identities[0] === m.asset && m.anonymous === 0 && m.adopted === 0 && m.unreadable === 0,
    b1: m.legacy === 0,
    b2: m.seamRules === 0,
    c: m.notPlex.length === 0,
    d: m.uppercase.length === 0,
    e: m.image.length === 0 && m.radius.length === 0 && m.shadow.length === 0,
  };
}

// The asset `dist/client/index.html` names: the build's own statement of which
// sheet a page gets, read from the served document and not from the directory.
export async function builtAsset(site) {
  const html = await (await fetch(site + '/')).text();
  const hrefs = [...html.matchAll(/<link\b[^>]*rel="stylesheet"[^>]*href="([^"]+)"/g)].map(m => m[1]);
  if (hrefs.length !== 1) throw new Error(`index.html names ${hrefs.length} stylesheets, wants 1: ${hrefs.join(', ')}`);
  return new URL(hrefs[0], site).href;
}
