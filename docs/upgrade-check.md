# Reviewing physical changes before a package upgrade

**Discussion draft and offline prototype.** No RFC number or compiler behaviour is reserved by this draft. The prototype lives in [tools/upgrade_check.py](../tools/upgrade_check.py).

An existing board can still compile when the copper under a routed track moves. A package version and content hash establish which version was built. A board author also needs to know which designators changed, what moved and what to inspect before reusing the layout.

## Try it

Use Python 3.12 or later and build this checkout's compiler once. Run from the CoHDL repository.

```sh
cargo build --locked
python3 -I tools/upgrade_check.py git:b5768b1a git:0da20797
python3 -I tools/upgrade_check.py git:b5768b1a git:0da20797 --project examples/sf32-miniboard
python3 -I tools/upgrade_check.py git:HEAD . --package @contrib/ldo --json
```

Each input is a repository directory containing `lib/`, or `git:REV` for a locally available commit in this tool's repository. Use a directory for an uncommitted candidate. Both trees must resolve with one version per family in `lib/name` or `lib/@scope/name`. `--cohdl PATH` selects a single trusted local binary for both inputs. For large comparisons a release build is faster.

- With no selector, compare all library declarations covered below.
- `--package NAME` includes the package and its resolved dependencies. Repeat for several roots. An unchanged part can use a different dependency's land. Changes anywhere in the selected closure can therefore appear.
- `--project RELATIVE_PATH` builds the project at that path in each tree, including its pinned dependencies, and limits the comparison to fitted primary footprints and actual instances. Choose one scope per run. Check the library as well for unplaced changes.
- `--json` writes a single deterministic schema-1 report with complete changes. The terminal view abbreviates long lists. Reports can contain private part numbers, instance paths and net names. Store them accordingly.

A completed comparison exits 0. `--fail-on-review` changes this to 3 if any finding needs review. An incomplete comparison exits 1, an invalid invocation exits 2. Neither produces a success report. The review status is independent of the compiler verdict.

The tool copies each input into a separate temporary directory, including the same compiler executable. It uses an empty `COHDL_HOME`, clears `COHDL_STD`, and runs only `docs` and optionally `build`. No install, update, registry fetch, git checkout or source rewrite is involved. A first resolution can create a lock in the copy. If the compiler rejects or would change an existing dependency lock, stop and prepare a consistent candidate. Project output is rebuilt from scratch. Symbolic links and package-local `deps/` overrides are outside the prototype.

## What the comparison means

The unit of a library finding is a declaration kind and its fully qualified name. Compare each footprint with pad definitions resolved by [the compiler's documentation projection](apidocs.md). Preserve coordinates as canonical millimetre strings. Compare repeated placements as multisets, including duplicates. Module names, variants and physical pin identifiers matter. File layout, declaration order and the spelling of a referenced pad symbol alone do not.

| Evidence | Question for the reviewer |
|---|---|
| Device pins per variant, pin numbers, roles and obligations | Which signal or supply reaches each terminal? |
| Part device, variant, primary land and alternate land overrides | Did a part switch to a different land even though both definitions stayed fixed? |
| Placed copper, local rotation, shape, polygon vertices, chamfers, corner radii and plating | Can tracks, vias and clearances at those positions be reused? |
| Plated drills, slots, locating holes and windows | Do the fabrication drill and routing layers still match the part and enclosure? |
| Mask and paste definitions, including openings that follow copper | Do openings, mask webs, exposed pads and the stencil need rechecking? |
| Courtyard and all-copper keepout regions | Do neighbouring bodies, traces, pours, vias or pads now conflict? |

A unique old and new number at the same local centre and layer is reported as an observation. It supplies no evidence that two signals are interchangeable. For a designator using that land in both builds, `renumbered_centres[].nets_by_ref` reports the net at each side of the change when at least one side is connected. A null net means no netlist node. Check placement separately since a fixed local coordinate can move on the board.

The mask, paste and drill comparisons ignore a permutation of electrical numbers that leaves the multiset of openings unchanged. Independent stencil apertures follow their own dimensions. The report compares compiler inputs to these layers. It does not compute polygon unions, process tolerances or Gerber equivalence.

Project mode joins freshly emitted KiCad netlist designators to qualified footprint names and `design.lock`. It compares the fitted MFR/MPN, footprint, physical pin-to-net assignments and explicit placements. It reports the designators on each side of a changed land. It also records STEP hash, offset and rotation changes from the model manifest as separate information. Review these for enclosure fit. A hash change alone cannot establish a shape change. Library mode excludes STEP bytes and silkscreen graphics.

A project report compares two builds as a whole. If project source also changes, it cannot attribute all differences to a dependency. Matching is by designator. Renumbering or net renaming may cause extra findings. Netlist comparison cannot distinguish pins tied to one net or two unconnected pins. Use the library comparison to inspect those mappings. The project view excludes unused declarations and alternate supplier selections. A declaration entering or leaving the selected scope appears as added or removed. Removal needs review. Addition by itself is informational.

The JSON contains `before` and `after` with revision, package versions, counts and, for projects, references, paths and placements. Every finding has a `kind`, `name`, `level`, list of `areas` and field-level `changes` with `id`, `before` and `after`. For a change of scope the values are presence flags. Use the `actions` map to display the review task for each area. Neither a clean comparison nor the absence of a particular field authorizes manufacturing.

## Acceptance examples

| Local range | Expected findings |
|---|---|
| `b5768b1a..cdde1fd3` ([#177](https://github.com/conol-ai/cohdl/pull/177)) | Seven footprints with changed copper, plus one device change for optional MFF2 EP pin 9 |
| `cdde1fd3..0da20797` ([#178](https://github.com/conol-ai/cohdl/pull/178)) | Five footprints with changed placement constraints, including two keepout changes. Zero copper changes |
| `b5768b1a..0da20797` with the three public examples individually | Zero review findings. The SF32 miniboard has one additional model notice for XC6206 |
| `a21f2be1..6fd572ef` with the same examples | Three placement changes from [#172](https://github.com/conol-ai/cohdl/pull/172). J2 and U2 on the SF32 miniboard and J4 on rpi-pico2 all shift +1.33 mm along X |

For ETA5060, the upper right centre at (1.5, −1.75) mm changes from pad 5 to pad 4. The logical IN and OUT declarations remain stable. Trace both nets before reusing the board. For WROOM-32E the antenna keepout grows from 5.95 to 6.19 mm in height. Review the affected copper layers even though the pad positions are unchanged.

Run the focused suite after building the debug compiler.

```sh
COHDL_REQUIRE_BINARY=1 python3 -I -m unittest discover -s tools/tests -t tools/tests -p test_upgrade_check.py
```

## Proposed integration, subject to maintainer review

1. Start with this opt-in library comparison during package review. Store the baseline and candidate revisions with a migration note for confirmed physical changes. Keep the review decision with a person.
2. Consider a read-only preview on the existing `cohdl update` command. Resolve the candidate in memory, show the exact versions and hashes, and compare both expanded designs before any write. Reuse RFC-029's transitive closure and root overrides. Keep ordinary check, build, install and update semantics byte-stable. Decide separately whether a future preview may fetch missing versions.
3. Coordinate with the [frame-change notice proposal](design/rfc-0xx-footprint-frame-change-notice.md). That proposal covers declared rigid transforms, composing placements and acknowledgement. This check also finds resized lands, split pads, repointed parts and keepouts. Only a verified rigid transform could justify suggesting a placement rewrite. No rewrite or acknowledgement is produced here.
4. Decide whether an unresolved baseline should block an explicit preview, whether to enable an advisory library CI report, and which changes merit a version-policy check. No new compiler diagnostic, lock key, release gate, manufacturer threshold or fifth DRC rule is introduced.
