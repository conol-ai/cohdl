# Phase 1 review ledger

Base design: `f4430728` on `redesign/site-registry`. PR: #166.
The previously accepted departures remain accepted and are not reopened here.
This ledger supersedes the first-pass validation claims: its 233 assertions did
not establish prototype fidelity, and its opaque-image requirement was wrong.
The old screenshots and measurement dump are no longer repository acceptance
material. `site/review/` contains this ledger only.

## CHANGES response

| Item | Resolution and evidence |
| --- | --- |
| 1 | Re-rendered with transparency. The still is now **VP8X + ALPH**, 1400 × 829. The static test requires the alpha flag, ALPH chunk and a <=64 KiB payload. At 1440, in both motion modes, the actual `0.45` screenshot is byte-identical with the image visible and hidden. Giving that same image an opaque ground makes the numeral disappear: the negative control fails the visibility condition as intended. No pointer-event or hit-test workaround is used. |
| 2 | **GA awaits the owner's decision.** No tag was restored and no further tag was removed. Static policy permits either the original complete external GA pair or its absence; a regression test exercises both choices. No inline-script permission was added. |
| 3 | All JPEG sheets, measurement JSON and audit dumps moved out of the repository. Full-page/viewport captures and paint controls are supplied as an external artifact. Only this ledger remains in `site/review/`. |
| 4 | Restored the operational instructions for `blog/feed.xml`, `sitemap.xml`, and new-RFC filename/summary lists in `gen_design_docs.py`. New span names are explicitly limited to Phase 1; the legacy `c-kw`/`c-ty` convention is documented for unconverted pages. |
| 5 | **Declared motion departure:** draw-in is dropped; figures render complete on first paint. Removed the inert `draw` class and unused authored-motion CSS. This is an accepted departure from M3, not a checklist exemption or a claim that draw-in was implemented. The PR body states the departure. |
| 6 | Removed the six offset-default/empty-selector assertions. Non-drawing pages no longer make drawing assertions. Home requires 8 actual strokes, 4 figures and 8 pads with visible ink; no-script content is compared with the scripted DOM. The paint regression also has the opaque-ground negative control. |
| 7 | Added **42 actual built-to-prototype comparisons**: title geometry/type in all 36 cases, plus home hero/land geometry in 6. All 36 title cases also have a 7 px displacement control that must fail comparison. Whole-page height deltas remain diagnostic because retained full content differs intentionally; they are not asserted or advertised as pixel parity. |
| 8 | Copper detection resolves live `--cu`; 6 token-change controls prove detection survives a changed token. They await the computed transition endpoint, not a fixed delay. K2 inspects every non-skip keyboard stop: **924 stops** across the matrix. Both `no-preference` and `reduce` run; default-mode active transition properties and reduced-mode disabled transitions are checked separately. |
| 9 | Token resolution uses only `tokens.css` plus the sheet under test. `system.css` supplies its own `.fit` ratio default. A separate regression rejects a declaration supplied only by a foreign sheet. |
| 10 | Removed clipboard-denial selection/label fallback. Denial leaves the Copy label and its bounding box unchanged; browser assertion passes. The existing command remains selectable. |
| 11 | Restored `.trim()`. Browser test injects leading/trailing newlines/spaces and verifies the exact copied one-liner. |
| 12 | Generator and geometry JSON now belong to `site/tools/`. The static suite passed in a temporary test root with no `design/` directory or Git history. No site CI test invokes the design generator. |
| 13 | `render_body.mjs` and `prepare_body.py` moved beside `design/benchmark/tools/render-body.html`. These remain development render tools, not site build dependencies. |
| 14 | Kept the install command/copy control in the getting-started head and removed the duplicate listing. Static test requires exactly one occurrence. |
| 15 | The additive site CI step now runs `python3 -I tools/test_static.py`. No existing gate was relaxed. |

## Render payload

The first export flattened alpha and used lossless RGB: **242,586 bytes**.
That combination both hid the drawing and wasted landing-page payload.
The replacement preserves lossless alpha, discards invisible RGB, and uses
quality-85 RGB encoding: **49,616 bytes**, a **79.5% reduction**.
The prototype is **37,256 bytes**; this independently rendered still is now
**1.33×**, rather than 6.51×, that payload (12,360 bytes / 33.2% larger).
It is not represented as the same bitmap or encoding as the prototype.
The 64 KiB regression budget prevents a return to the old payload size.

The paint comparison tests pixels rather than `elementFromPoint`: transparent
images still have rectangular hit boxes. The artifact includes the visible,
hidden-image and opaque-ground control crops, including an enlarged proof.
The alpha and opaque captures show the actual numeral, not just the first
viewport 2,800 pixels above it.

Reproduction, with the repository root served on loopback and existing tools:

```sh
PLAYWRIGHT_MODULE=/path/to/playwright-core node design/benchmark/tools/render_body.mjs /tmp/body.png
python3 design/benchmark/tools/prepare_body.py /tmp/body.png
```

## Validation after review

```text
python3 -I site/tools/test_static.py
Ran 13 tests; OK

The same isolated static suite in a temporary root without design/ or Git:
Ran 13 tests; OK

PLAYWRIGHT_MODULE=/path/to/playwright-core node site/tools/verify.mjs
535 assertions, 0 failures; 36 page/width/motion cases;
keyboard stops checked: 924

cargo test --locked
exit 0; 75 result summaries; 1141 passed, 0 failed, 1 existing ignored

npm run typecheck --prefix site
exit 0

wrangler deploy --cwd site --dry-run --outdir /tmp/cohdl-site-revision-build
Read 153 static assets; --dry-run: exiting now; exit 0

git diff --check
no output; exit 0
```

The existing ignored Rust test is `robot_dog_mainboard_builds_cleanly`: its
checked-in reason is the missing example. No new test is ignored.

Default-mode token controls initially exposed a synchronization error in the
harness: the colour transition had not reached its endpoint. The control now
waits for the actual computed fill. A large-page hardware capture also failed;
static captures now use software compositing. Neither failure was counted as
a pass or skipped; the complete final run above succeeded.

The external artifact is `/tmp/cohdl-site-review/revision-evidence.zip`:
72 full-page captures, 72 viewport captures, six label/control crops, an enlarged
paint proof, raw measurements and test logs. Captures are exhibits; they are not
an assertion of whole-page parity. Prototype comparisons are limited to the
explicit common geometry checks described in item 7.

No changes to `lib/`, compiler source, package manifests, lockfiles, package
sidecars, the Worker/CSP, tokens or the registry. No merge or deployment.
GA is the only outstanding owner decision; the requested implementation fixes
are complete. The interrupted agent's original stash remains preserved.
