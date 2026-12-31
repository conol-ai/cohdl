# RFC-036 stabilization checks

RFC-036 remains a prototype. The Rust compiler resolves references, checks
units and exports schema 2. Both board runners use the same
[translator](clauses.py), [physical bindings](selected_parts.py),
[proof rules](proof_evidence.py) and [evidence format](evidence_report.py).
The package locks and Lean toolchain pins are unchanged.

| Baseline | Proved | Refuted | Trusted | Unknown | Scope |
|---|---:|---:|---:|---:|---|
| [FocDrive](../boards/bldc-foc/formal/results/report.md) | 131 | 0 | 5 | 0 | 11 requirements, 22 semiconductor rating paths, 51 capacitor grades, 2 startup invariants |
| [OpenWalkieTalkie Rev B](results/report.md) | 16 | 5 | 6 | 0 | 63 round-1 theorems and 8 source invariants evaluated on three designs |

The verdict columns count instantiated source clauses. FocDrive includes
its design requirements and grade checks in those counts and lists 79
quantity definitions separately. The OWT count includes four quantity
domain proofs. Two refutations expose the same nominal charging limit
at two levels. Two more apply the fitted resistor grade to the 500 mAh
and 450 mAh cases. A fifth counterexample concerns the display's
recommended supply limit. All five belong to the regression baseline.

## Source syntax and interchange

The following excerpt uses a locked library part without changing its
package. The letter names are the generic unit parameters of this MLCC.

```cohdl
contract for passive::C_10u_25V_X5R_0805 mpn "CC0805KRX5R8BB106" {
    #[source("Project logic converter input selection, docs/spec.md R9")]
    requires grade: C == 10uF && T <= 10% && V >= FocDrive.gate_max
}
```

An attachment adds requirements and cited guarantees in the selected
device scope. Inherited names are reserved. The consuming project owns
the attachment. The compiler rejects a duplicate, an empty or different
primary MPN and attachments supplied by a dependency. A library can
declare clauses in its own `device` or `part`. A selected `part` contributes
its obligations even when part selection happens after expansion.

Hover over a clause in the editor to see its role. Design requirements
are trusted inputs. Device and part guarantees are trusted subject to
their requirements. A subdesign or design guarantee needs a proof. On
an attachment the hover also shows the reviewed primary MPN and citation.
These descriptions are independent of the last backend run.

The compiler emits `<name>-contracts.json` only for reachable contracts
or sequences. A consumer must check `schema_version` and
`required_features` before using the document. The shared reader also
supports older schema-2 documents without the manifest.

| Feature | Consumer obligation |
|---|---|
| `selected_pads` | Check every selected variant's pin and pad table against the physical netlist. Reject mismatches, omitted pads and conflicting designators. |
| `selected_specs` | Read the selected part, manufacturer, primary MPN, variant and typed decimal fields from each binding. |
| `generic_specs` | Match a referenced parameter to its selected field projections. Missing or inconsistent projections are errors. |
| `part_contracts` | Instantiate the selected part's additions once per expanded physical instance, including array elements. |
| `external_part_contracts` | Check the `contract_for` ordering code and inventory of attached clauses. |
| `supplier_selections` | Require complete primary selections. An alternate or unselected entry needs independent review. |
| `resistance_paths` | Check every resolved physical terminal and ordered resistor path. |
| `resistance_path_specs` | Check the unique fitted resistor between the terminals, then read that resistor's selected tolerance by designator, MPN and unit. |

Unknown features, duplicate JSON keys, unbound declarations and
inconsistent clause owners stop the reader. The supplied contracts file
must match the compiler artifact in the build directory byte for byte.
Duplicate component or net names and conflicting BOM rows also stop
extraction. External consumers that ignore the
manifest have no compatibility guarantee. The [compiler tests](../tests/contracts.rs)
cover reachable and unused declarations, formatting, arrays, merged nets,
selected parts, supplier changes and builds without contracts. A CLI test
adds and removes the last attachment and checks the output inventory,
ordinary build artifacts and lock files across consecutive builds.

## Evidence a merge should preserve

| Change to a disposable input | Required outcome |
|---|---|
| Supply a proof for `a_b.c` only | `a.b_c` and `a.b.c` stay unknown. Ambiguous sequence keys or stale metadata stop the run. |
| Remove a prerequisite or create a dependency cycle | No affected device guarantee or consumer earns credit. A counterexample relying on a blocked `Flat` input also stays unknown. |
| Reverse a quantifier interval or use a zero denominator | Reject literal mistakes in the front end where supported. Require kernel proofs of `lo ≤ hi` and `denominator ≠ 0` on translated closed expressions. |
| Substitute 19 V for the 18 V witness against `x > 18V` | The witness is in the domain but does not falsify the inequality. Lean rejects it. |
| Test `x + 1V - x ≤ 1V` or `x * x > 0V * 0V` across zero | An affine certificate proves the first claim. A checked specialization at zero refutes the second. |
| Test `(x - 1V) * (x - 1V) > 0V * 0V` on [−18 V, 18 V] | The available samples miss the root at 1 V. The result must remain unknown. |
| Replace R1 and R36 together by 5% catalog grades | The nominal path still holds. The modeled 0.3273 V drop violates the 0.32 V limit. |
| Apply the nominal 1.5 mV reset target at the upper R1 corner | `PowerPath.release_corner` witnesses 1.515 mV with PB1 sourcing 150 nA. The actual R5 disable-threshold check still holds. |
| Move a 10 V bypass to VDRV or reverse a polarized link capacitor | The terminal-pair voltage check or polarity check fails. Nonpolar parts accept either orientation. |
| Attach a 10 V replacement to C17's input role | The grade obligation and R9 fail with the same nominal capacitance. |
| Cite a child guarantee through two aliases | A missing child input blocks the enclosing refutation. A counterexample must discharge that input on the very same observation. |
| Remove a pad from a multi-pad voltage pin, split its pads across nets or substitute a DNP component | No usable pin binding or resistance. A contract on an absent or DNP device stops extraction. |
| Source 300 mA from U6 BAT | Both charging clauses reject the negative pin current. The USB500 ceiling and the TS bias remain conditional inputs. |
| Swap an adjustable part for a fixed variant of the same device | The old guarantee is unavailable. A stale MPN, missing binding or incorrect unit stops extraction. |
| Widen just the 453 kΩ upper arm to 5% | At 1.218 V feedback the ideal model permits 12.75 V. This violates the 12.7 V upper limit. |
| Strengthen the OWT divider premise to assume its target | `Feedback.divider_model` fails. A 3.36 V witness must remain possible. |
| Rebuild OWT with three different 1% R37 parts | At minimum resistance 3.9 kΩ exceeds 250 mA, 4.02 kΩ meets 250 mA, and 4.42 kΩ also meets 225 mA. |
| Swap the 3.6 kΩ part for the 5% ordering code | At 975 A·Ω the generated point sources 65/228 A. It and an independent 280 mA observation violate the 275 mA upper bound. |
| Keep IO feedback at 500 mV and vary the output within its divider relation | The generated point at 5941/1782 V meets the 3.6 V limit and exceeds the 3.3 V limit. Both claims refer to the same point. |
| Move U2 VDD to VDRV, leaving VDDA on VDD | `rails.logic` holds. The automatic local counterexample to `U2.supply` and R9 cites U2.VDD on VDRV at 12 V. The dependent `U2.released` blocks global credit. |
| Substitute a 48 V reading for 47 V on LINK | Both exceed a 46 V test bound. Only 47 V matches the checked point. Lean rejects 48 V. A separate 70 V point refutes a 47 V bound. |
| Pair compiled checks with another run's metadata or a stale Lean build | The report checks the translation digest. Lean checks that digest against the imported module, even when every theorem name matches. |
| Connect the U leg to 3.3 V | `rails.gate`, U9 and U11 still hold. The U input requirement and U7 fail. |
| Set VDRV to 0 V or 18 V at unchanged feedback | The U4 checks hold while the divider relation, VDRV guarantee, U5 supply and all three driver checks fail. |
| Use the target VDRV range as an assumption | `PowerPath.divider_model` requires equivalence to the independently stated LINK and feedback relation. |
| Add a VDD pull-up on ARM_CMD behind R36 | The direct ARM pull stays low in the model. The board-specific node set and startup wiring check fail. |
| Stop search before expanding the initial state of the 40-bit test | Closure fails because the all-on state is missing. |
| Reuse a certificate restricted by firmware for the unrestricted controller | Closure fails. Booting and driving high gives a counterexample. |
| Delete an OWT sequence proof, trace refutation or matching wiring theorem | The affected result becomes unknown and the report command fails. |
| Add a firmware prerequisite to a reviewed hardware-only invariant | The board report rejects the change of scope. |
| Move the OWT `fw_logic_first` assumption above the first power-up input | The generated Lean model and invariant evidence keys stay identical. |

### How to read a result

Schema 2 bindings carry the primary `mpn` and a `specs` map of field names
to unit names and exact decimal values after parameter substitution.
Percentages are in percentage points. The backend requires relative
tolerances in [0, 100). The nominal resistance, capacitance and inductance
queries require agreement with typed netlist values. Other fields, such
as power ratings, rely on the compiler's selected specification and its
transcription. Lean checks the fitted MPN, field, unit and unique lookup.
This verifies a description of a build. It cannot measure an assembly.

Voltage observations share the resolved IR net name. Pin currents are
keyed by designator and logical pin, positive into the component.
Every pad of an observed pin must reach the same physical net.
`resistance_between(A, B)` queries one unique fitted resistor.
`resistor_tolerance_between(A, B)` reads its relative tolerance in
percentage points. Lean checks both endpoints and the resistor identity
inside the query before accepting the selected field. A second resistor
with the same value or grade cannot substitute for that component.
`series_resistance(A, M, B)` adds two segments and requires M to have
no additional fitted loads. Longer chains work the same way. The checker
rejects repeated nets, a parallel part or a resistor bypassing a hop.
The [shared netlist model](lean/Netlist.lean) checks all documented
lands even when the query names only nets. Grouped Kelvin lands must
account for exactly two electrical nodes, with every logical pin wholly
on one side. Parts without a pin table need exactly two connected pads.
The compatibility query `PIN.resistance` uses the same rule with
`GND` as its second terminal. Use the explicit path operator for a
different return or a pull-up. An ambiguous resistor can expose a
neighbour without proving a definite pull. These rules do not calculate
the equivalent resistance of a general network.

A device requirement can use a voltage guarantee of its enclosing
subdesign or an immediate child. A subdesign input can use a sibling's
guarantee on the same IR net. Its own guarantees are excluded. Device guarantees
become available only after their own requirements pass. For example,
`U5.supply → U5.initial → rails.logic → U2.supply → U2.released` is an
admission order. `U5.initial` is a datasheet assumption. No implication
in this chain establishes the accuracy of the datasheet.

The reporter starts with all statuses unknown and admits a checked proof
or trusted input when all its prerequisites are admitted. This least fixed
point prevents circular credit. Local device guarantees are filtered by
direct citation or shared observables. The dependency list describes
available hypotheses and may include unused inputs.

`Flat` is the conjunction of translated device assumptions and design
requirements. `Consistent` supplies one witness. For every admitted
implication, `ClauseCheck.<board>.composed.*` checks the application of
the local proof to the actual premises under `Flat`. A trusted device
output is paired with evidence for its inputs. A refutation supplies
`∃ o, Flat o ∧ guards o ∧ ¬goal o`, including ancestor requirements and
the inputs of cited child guarantees. An unavailable trusted output
blocks every refutation using that `Flat`. The occurrence of an observable
in a trusted input does not establish that its range is fully specified.

Both gates produce `results/evidence.json` locally. Check
`board_gate_passed` before using a result. Each row carries a source
span, dependencies, applicable physical reads and evidence names.
`unknown` includes unsupported and blocked goals. A missing required
domain or binding proof fails the run. Incomplete runs can have no JSON
at all. An automatically refuted row contains an exact `witness` and a
`witness_source` with the clause chain, quantified variables, units and
inputs of the failed comparison. For the Rev B charging target this is
`design.charge_rate_robust → power.charge_rate_robust → U6.I_CHG`.
The ISET–VSS path in `resistance_paths` identifies R37. Lean checks the
specialization at 975 A·Ω and the two current operands 13/48 A and 1/4 A.
For `power.charge_corner` and `power.charge_hw006`, the same path also
identifies `R37.tolerance`. At −1%, 975/3564 A = 325/1188 A. This exceeds
both 1/4 A and 9/40 A. These are modeled programming limits. The actual
pin-current guarantee in USB500 mode remains a cited assumption.
Source positions and unit labels come from the compiler. For a checked
observation, `sample_proof` identifies the theorem and
`witness_source.readings` records the physical net, terminal and exact SI
value. When the point violates a clause but prerequisites block the
global verdict, the row stays `unknown`. Only `local_example` carries that
diagnostic. An automated repair tool must check `verdict` and `blocked`.

The full gate requires `audit.scope = "board"` and
`board_gate_passed = true`. If the board build fails, both runners
attempt a separate build of `ClauseCheck`. This module imports the
value proofs independently of `SequenceProofs`, `SequenceCheck` and
the board acceptance theorems. The diagnostic audit covers the project
modules actually loaded through this import, including the binding and
domain proofs. It publishes `scope = "clauses"`, a false board flag and
an empty sequence list. The board command still fails. An earlier report
in Markdown can describe a previous run. If the value proofs themselves
fail, the runner leaves no evidence JSON. The
[failure regression](../boards/bldc-foc/formal/test-diagnostics.sh)
exercises both cases against a disposable copy of FocDrive.

The `audit` object identifies the actual Lean version, the project pin,
whether they match, the build mode and coverage. `contracts_sha256` covers
the exact bytes of the compiler's contracts file. `proof_input_sha256`
covers the translator metadata before admission, including the proposed
specializations, readings and physical bindings. The generated module
defines this digest as a string. A separate Lean invocation proves its
equality to the expected value by reflexivity. The reporter checks that
the input metadata hashes to the same value. `lean_sources_sha256`
covers a compact, key-sorted JSON object mapping each audited Lean module
name to the lowercase SHA-256 of its source bytes. This identifies the
inputs independently of checkout paths and excludes timings. These
digests support comparison between runs. They do not authenticate the
compiler, extractor or board data.

### Automatic arithmetic

Both extractors use [automatic.py](automatic.py) to propose certificates
for arithmetic and a subset of scoped observations. Manual proofs have priority.
Each generated `ClauseCheck.<board>.auto.*` theorem has the original
`.Proved` or `.Refuted` type. A plan in the metadata earns no credit.
The reporter applies the same domain, prerequisite and consistency checks
to both proof paths and rejects competing automatic and manual evidence.

Closed comparisons use `decide +kernel`. For a bounded universal the
generator builds a term from [ContractBounds.lean](lean/ContractBounds.lean).
The rules cover addition, subtraction, negation, exact cancellation of
the same bound variable, products at all four corners and quotients with
a strictly positive or negative denominator interval. The kernel infers
coefficients from the goal and checks signs and endpoint comparisons.
Python uses exact fractions to choose rules. The generator projects
conjunctions from the local hypotheses, propagates linked input and output
intervals and eliminates an existential upper bound only when it holds
for all possible witnesses. A disjunction or implication supplies no
unconditional fact. Overlap alone can never refute a claim.

When intervals overlap, a second set of lemmas can retain one shared
variable across both sides. `Affine t value k b` proves the equation
`value = t * k + b`. The comparison checks the minimum difference on
the original domain. The same technique applies to one repeated
observation with a two-sided local bound. Two variables with identical
ranges remain distinct. Disequality needs a strict sign throughout the
interval, since opposite signs at the endpoints imply a zero inside.

Every translated divisor must be nonzero and every quantifier domain
ordered. Scoped checks quantify over the enclosing binders, including
every possible existential witness. A quantity reading a pin or another
observed quantity receives the caller's `Obs`. Separate device input
requirements may justify its denominator. A consumer of that quantity
cannot supply the justification. Unconstrained quantity parameters in
domain checks and unsupported open guards stop the gate.

For a false closed conjunct or a violating specialization the generated proof
takes a witness of `Flat` from the board's consistency proof and derives a
contradiction from the selected conjunct. Lean checks interval membership
and the failed comparison. The search tries endpoints first and then zero and rational
midpoints inside the domain. The witness lists `endpoints` for the
first pass or `samples` for the second. Failure to find an example
cannot prove a universal. The search supports up to eight independent nested variables.
Limits of 4096 visits or expanded certificate nodes and 2048 bits per
folded arithmetic result bound proof generation. Out-of-scope goals need
a hand proof or remain unknown.

For a goal that reads a net or pin, the prover first tries to prove the
claim from its local hypotheses. If that fails, it can try the board's
explicit consistency point. All observables in `Flat` must have named
readings and each goal observable must occur in `Flat`. The generator
does not use default values to construct a counterexample. Lean checks
`Flat sample`, the reported readings and the failing comparison at that
same observation. The ordinary admission and scope checks still apply.
Passing at one point never discharges a universal obligation.

The search can then vary one named reading at a time. It proposes
boundaries of comparisons in the trusted inputs, keeping every other
field fixed. An input with one outer existential can supply either end
of its parameter interval. Lean checks each changed input again, including
the chosen parameter and its interval membership. The remaining inputs
reuse the original proof only when the propositions are definitionally
equal. The resulting theorem checks the original reading, the new
reading, the full `Flat` at the new point and the failed comparison.
`witness_source.variation` identifies the changed field, the proposing
input, the rechecked inputs and any new existential witnesses.

This search tries up to 32 distinct changes for a goal with up to eight
observations and 64 trusted inputs. It can miss interior points and
changes that require several readings to move together. For example,
the FocDrive test for `LINK.voltage != 49V` remains unknown because the
sample and both endpoints satisfy the inequality.

### Changing a part without rewriting a proof

[test-charge.sh](test-charge.sh) recompiles the Rev B fixture with four
catalog parts in temporary projects. The three 1% alternatives prove the 250 mA
bound over `K_ISET` at nominal resistance. Two additional source requirements
use the fitted resistance and its selected tolerance. They check the
low-resistance corner at every `K_ISET` in [797, 975] A·Ω. The two 0.5C limits
reflect the 500 mAh fixture and the 450 mAh capacity in HW-006.
Each 1% substitution also checks a deliberately restrictive 190 mA requirement.
The signed U6.BAT reading of −1/5 A violates it at the selected point.

| R37 | Minimum resistance | Current at 975 A·Ω | 250 mA limit | 225 mA limit |
|---|---:|---:|---|---|
| 3.6 kΩ ±1% (baseline) | 3564 Ω | 273.57 mA | refuted | refuted |
| 3.6 kΩ ±5% | 3420 Ω | 285.09 mA | refuted | refuted |
| 3.9 kΩ ±1% | 3861 Ω | 252.53 mA | refuted | refuted |
| 4.02 kΩ ±1% | 3979.8 Ω | 244.99 mA | proved | refuted |
| 4.42 kΩ ±1% | 4375.8 Ω | 222.82 mA | proved | proved |

With `RC0402JR-073K6L`, the 5% part, a 200 mA sample remains possible.
The automatic search changes only the BAT reading to −65/228 A and
checks the existential input with `K_ISET` = 975 A·Ω. It verifies
`Flat` and both Power inputs at that point for both the module and
its design-level alias. Replacing only 975 by 890 still satisfies the
parameter range but no longer permits this current. Lean rejects the
changed proof. An independent
280 mA observation also violates the limit at both module and design
level. The script rechecks the observation
witness and the ISET-to-R37 binding for each build. These are model
results and cannot qualify a hardware change.
The original 3.6 kΩ board remains the input to the published report.

### Sequence certificates

Both boards use [one translator](lean_emit.py) and [one Lean model](lean/SequenceCore.lean).
Rail and controller guards read earlier items in settlement order. Firmware
assumptions and invariants can read the entire settled state, including items
declared below them. The shared [wiring checker](lean/SequenceWiring.lean)
compares source items with reviewed IC pin roles, controller identity,
nonpolar links and pulls. Board-specific designators and ordering codes
belong in the board's role map.

The worklist records discovered state codes in a list. A bitmap of at
most 8192 bits indexes small codes. A `Std.TreeSet Nat` indexes larger
codes. Every positive lookup must have a proof of membership in the list.
The maximum number of encodings bounds the number of worklist steps.
There is no full-state enumeration or allocation. The kernel checks
the initial state, encoding bounds, every invariant and closure under each
allowed event. Induction over reachable states justifies any passing set.
There is no assumption that the search found the exact set. A failed closure
check gives no refutation. Refuting an invariant requires an allowed trace.

For these models the observed search sizes were

| Model | State bits | Possible encodings | Entries checked per certificate |
|---|---:|---:|---:|
| FocDrive startup | 6 | 64 | 7 |
| OWT rev A or B, hardware | 13 | 8,192 | 259 |
| OWT rev A or B, both firmware assumptions | 13 | 8,192 | 151 |
| [Shared regression](lean/SequenceTests.lean) | 40 | 1,099,511,627,776 | 2 |

The counts describe these inputs only. The number of reachable states can
still grow exponentially with independent inputs. The 40-bit fixture proves
the exact two encodings and checks invalid certificates and a violating trace.
Run `(cd formal/lean && lake build SequenceTests)` for this standalone check.
The OWT gate audits these tests and both gates audit the shared soundness proofs.

For a denser comparison, `denseCheck n` gives each of n inputs an independent
switch and adds one derived rail. It checks the expected size, closure and
the rail invariant. On one arm64 macOS run with Lean 4.31.0, one thread
and previously built imports, a fresh Lean process took 1.14 s for 64
states, 2.03 s for 128 and 4.90 s for 256. Peak resident memory at 256
states was 1.35 GB. A tree-only index took 11.06 s and 2.31 GB on the same
fixture. These measurements include imports and do not predict a cost on
the project's pinned toolchain or another model. Reproduce the 256-state
check from the repository root with

```sh
(
  cd formal/lean
  lake build SequenceTests
  LEAN_NUM_THREADS=1 lake env lean --stdin <<'LEAN'
import SequenceTests
theorem dense_8 : SequenceTests.denseCheck 8 = true := by decide +kernel
#print axioms dense_8
LEAN
)
```

### Proof inventory

Both gates use [the same audit](lean_audit.py). Lean inspects each compiled
module, rejects new axiom declarations, and checks the transitive dependencies
of every theorem, including private proofs and generated helpers. The allowed
axioms are `propext`, `Classical.choice` and `Quot.sound`. For public theorems
with source locations, the gate also requests `#print axioms` and matches the
full multiset of returned names. The resulting table includes hand proofs,
their ascriptions, generated bindings and model lemmas. Its length measures
audit coverage. Use the clause and invariant tables to count obligations.

The pre-build source scan supplies optional hand-proof names for ascription.
The compiled inventory supplies the names that can earn credit. The token
check is an additional lint. Running Lake and the extractor still requires
trusted project code.
The [audit fixture](test-audit.sh) checks a nested, attributed theorem
and requires rejection of a stale imported digest, an unused private
proof hole and a private axiom.

## Reproduction

Use the pinned Lean toolchain, the packages in each project's lock file,
and a local OpenWalkieTalkie checkout as described in the
[OWT guide](README.md) and [FocDrive guide](../boards/bldc-foc/formal/README.md).
From the repository root run

```sh
cargo test --test contracts -- --nocapture
cargo test --test lsp hover_contract
python3 -I -m unittest discover -s tools/tests -t tools/tests -p test_formal.py -v
cargo build --release
bash formal/test-audit.sh
OWT_REPO=/path/to/openwalkietalkie bash formal/check.sh
bash formal/test-charge.sh
bash boards/bldc-foc/formal/check.sh
bash boards/bldc-foc/formal/test-registry.sh
bash boards/bldc-foc/formal/test-wiring.sh
bash boards/bldc-foc/formal/test-limits.sh
bash boards/bldc-foc/formal/test-diagnostics.sh
```

Run each board's scripts sequentially because they share its Lake build
directory. Check for a skipped Rev B fixture if old packages are missing.
Inspect the version sections in both generated reports before comparing runs.
The OWT baseline retains four refuted charge-rate claims and a refuted
display operating limit. The source proof of the 3.6 V limit assumes
settled regulation. [Feedback.lean](lean/Feedback.lean) checks two
observations above 3.3 V at different feedback voltages.

## Boundaries for review

* The [FocDrive proof](../boards/bldc-foc/formal/lean/PowerPath.lean)
  derives VDRV and VDD windows for the stated regulated mode and covers
  all eleven IC supply paths. The capacitor screen assumes reviewed
  differential budgets. Load dynamics, startup delays, ripple, bias,
  faults and thermal qualification require separate engineering work.
* The compiler, extraction and translation, selected catalog fields,
  datasheet transcriptions and board-specific pin roles remain trusted.
  A passing proof does not validate the data against a manufactured unit.
* The prototype supports additive primary-MPN attachments. Alternate
  selections, unprojected generics and direct array references need
  separate semantics. No approval or standardization of the draft
  syntax or schema is implied.
* Review actual tool versions in the generated reports. A cold run
  with the pinned Lean version is required to claim reproduction on
  that version. Runs using an explicit local override are labeled by
  the actual toolchain.
