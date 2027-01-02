# FocDrive verification guide

Run `boards/bldc-foc/formal/check.sh` from anywhere in this repository.
Use the prototype compiler built with `cargo build --release` at the root,
Python 3.10+ and elan with the pinned Lean 4.37.1 toolchain. No Mathlib or
Python packages are required. The default compiler is in the root release
directory. Set `COHDL_BIN` to an absolute path to override it. Exact package
versions resolve from the repo library or local cache. For editing,
`FORMAL_INCREMENTAL=1` reuses the Lake build.

## Reading a verdict

The [report](results/report.md) counts 136 instantiated propositions.
**131 are proved conditional on cited datasheet inputs and design assumptions.**
Four are device guarantees and one is an environment assumption.
Zero are refuted or unknown. The
[trusted inputs table](results/report.md#trusted-inputs) groups the
transcriptions by declaration and external ordering code. Each row can
cover multiple constants and repeated instances. The two startup invariants
are proved separately. The 73 shared quantities and six device quantity
instances are definitions, excluded from these totals.

The runner also writes `results/evidence.json`. Use `board_gate_passed`
to check acceptance before using individual results. Each clause records
its source span, hypotheses, any blocking prerequisites and the audited
Lean names. The [stabilization guide](../../../formal/STABILIZATION.md)
describes the shared evidence and the regression commands.

[PowerPath.lean](lean/PowerPath.lean) checks the entire supply path
for every observation in the stated mode. Voltage and current fields of
`Obs` are mathematical variables. The kernel rechecks the pad binding
of every observed pin against the extracted netlist. Current is positive
into the pin and summed across its pads.

1. `design.regulated` assumes a powered LINK and the ideal divider relation
   from `rails.feedback_path`. The independent `divider_model` equivalence
   fixes the reviewed formula and the 453 kΩ / 49.9 kΩ pair with ±1% spread.
   Substituting the desired voltage window as a premise breaks this check.
2. With U4 feedback in range, `gate_path` derives 11.5–12.7 V at VDRV,
   U5 input compliance and R4. Each leg discharges its input requirement
   using `rails.gate` on the same IR net. U7, U9 and U11 then check their
   own VDD pins against the 10–17.5 V rating.
3. Adding the U5 initial accuracy assumption, `logic_path` derives the
   logic window, U2 VDD and VDDA compliance and R9. The `consumers`
   theorem propagates that window to the three amplifiers, the encoder
   and CAN, yielding R6, R7 and, with the CAN load assumption, R8.
   The sample establishes consistency and can exhibit a failing input.
   These interval proofs quantify over all observations in the model.
4. `missing_rail` and `excessive_rail` hold U4 feedback at 1.2 V and set
   VDRV to 0 or 18 V. U4 timing and reference still hold. The divider
   assumption, gate guarantee, U5 input and all three driver checks fail.
   Two additional checks set VDD to 0 or 12 V and show that all six
   logic loads reject the voltage. These fault examples lie outside
   the regulated operating model.

R1–R11 are the design-level theorem clauses in
[main.cohdl](../src/main.cohdl). Each also has a companion wiring check
in [Theorems.lean](lean/Theorems.lean). The chip matrix follows explicit
source references to each proved rating check. The gate requires a cited
device precondition on such a path for every fitted U, D and Q (22 parts).
All eleven IC supply checks follow the connected net. Generic device
clauses state pin limits. Board-specific stress and timing budgets belong
to selected parts or enclosing instances. The related requirements column
is an engineering index.
The source table lists generated hypotheses, including unused ones.

* The **trusted** clause verdict identifies a cited device guarantee or
  the regulated-mode assumption. Ratings embedded in proved statements or definitions
  are also trusted engineering inputs. They receive no separate verdict.
  Further assumptions enter as ranges, budgets and constants in the
  [specification](../docs/spec.md) and theorem statements.
* **Proved** requires a kernel-checked ascription of the declared obligation.
  A device precondition is checked using its enclosing scope. Parent proofs
  can cite child guarantees. Every generated hypothesis must itself be
  proved or trusted. The kernel checks the composition under `Flat`.
  The reporter withholds credit for circular or missing dependencies.
* **Refuted** requires a checked counterexample consistent with the trusted
  facts and the applicable ancestor input requirements. Trusted clauses
  must mention every involved observable.
  A sequence refutation needs a reachable violating state.
* **Unknown** includes missing evidence and unsupported translations.
  Either a refutation or an unknown fails this board's release check.

If the full Lean build fails, the script attempts to audit just the
value clauses. [test-diagnostics.sh](test-diagnostics.sh) moves U2.VDD
to VDRV in a disposable build. The resulting local example names the
12 V net and the failing supply bound. `U2.released` depends on that
supply, so the globally admitted verdict stays unknown. The JSON is
marked `audit.scope = "clauses"` and `board_gate_passed = false`.
The script exits with failure even if that smaller audit succeeds.

## What comes from the netlist

The [direct reads](results/report.md#netlist-resistance-reads) and
[22 paths](results/report.md#resistance-paths) bind nominal values to
fitted components and endpoints. Thirteen direct paths additionally
check their selected resistor grade by both physical terminals. This
includes the individual R3 and R4 monitor segments alongside their
unloaded series sum, the three shunts, the grading stack, both ARM
resistors and both feedback arms. The compiler exports the selected part,
MPN, pad map and typed specifications. Lean checks the MPN and unique
specification lookup. Nominal resistance, capacitance and, where available,
inductance are checked against independent netlist values. The selected
tolerance, voltage and power ratings come from the part descriptions.

| Clauses | Netlist evidence |
|---|---|
| R10 | R33–R35 grading ratios, R3/R4/R7 monitor divider and R14 temperature pull |
| R4, R5, R9 and each driver’s `drive` | R1 ARM pull-down, R36 command limiter and pull resistance at each EN |
| `rails.feedback_path`, `U4.timing` | R12/R8 feedback divider and RON resistance |
| Each leg’s `bridge` | Two fitted gate resistors compared with `gate_r` |
| Each leg’s `shunt_budget`, `measurement` and `dissipation` | Selected shunt tolerance, power budget and path from INP to INM |
| `encoder.angle`, `comm.end_node` | CS and interrupt pull-ups and CAN termination |

All 51 capacitors have a grade obligation. Thirty-three are catalog
MLCCs covered by eleven project-local `contract for` declarations.
`PowerPath.capacitor_ratings` checks every populated capacitor using
its A and B nets, selected MPN, voltage rating and nominal capacitance.
[Board.capacitorBudget](lean/CohdlVerify/Contracts/Board.lean) maps a
reviewed net pair to 95 V, 12.7 V or 3.45 V. Any unknown pair fails.
The grouping assumes the stated peak differential voltages, especially
across the floating bootstrap and ripple networks. C2–C5 also require
the correct polarity. Bias loss, ripple current and transient peaks still
require qualification.

## Reproduction and audit

1. Two temporary copies of the same source are built and documented. Both
   locks must remain byte-identical. The full build outputs, translated
   design, clause metadata and generated propositions must match across runs.
2. [extract.py](extract/extract.py) reads the KiCad netlist, docs pin tables
   and schema-2 contracts. Exact rational values and symbol IDs are used.
   [Generated/Drive.lean](lean/Generated/Drive.lean) is the flat design.
   [ClausesDrive.lean](lean/Generated/ClausesDrive.lean) gives each instantiated
   statement and checks proposed resistance constants against that design.
   It resolves qualified references such as `FocDrive.bus_max` to the same
   Lean definition used by the top-level theorem. Design quantities are
   parameterless arithmetic over constants and other design quantities.
   Definitions are emitted in dependency order. The kernel checks
   denominators and quantified intervals in all translated expressions.
   Every pad of an observed pin must agree on its physical net.
   A resistance path is an ordered chain of unique fitted segments.
   Extra loads at interior nodes, parallel resistors or bypasses fail.
   The [shared model](../../../formal/lean/Netlist.lean) also checks that
   every land of a grouped Kelvin terminal connects to the same net.
   General equivalent resistance is outside this model.
3. [ClauseCheck.lean](lean/ClauseCheck.lean) checks the manual proofs in
   [ClauseProofs.lean](lean/ClauseProofs.lean) against their original targets.
   It also contains all 131 `auto.*` proofs and the applications of
   their local hypotheses under the common assumptions. The extractor
   lists the powered readings. Hand-written proofs establish their joint
   consistency. [SequenceCheck.lean](lean/SequenceCheck.lean) re-ascribes
   the independent startup proofs in [SequenceProofs.lean](lean/SequenceProofs.lean).
   The [interval rules](../../../formal/lean/ContractBounds.lean) are shared
   with OpenWalkieTalkie. A separate consistency witness
   rules out contradictions among the five trusted inputs at
   the powered sample. Board-specific physical
   pad checks in [Board.lean](lean/CohdlVerify/Contracts/Board.lean) compare
   selected fitted MPNs and numbered pads with a hand-authored acceptance
   map. These checks include the complete MCU pin order and each bridge
   cell, even when a library passive has no named pin table in docs.
4. The token gate strips comments and strings, then rejects forbidden proof
   escapes including `sorry`, `admit`, `axiom` and `native_decide`. The default
   run cleans Lake before building. Lean enumerates theorem declarations
   in every board module and the shared libraries, including private and
   generated proofs. It rejects local axioms and permits dependencies on
   only `propext`, `Classical.choice` and `Quot.sound`. The reporter checks the
   complete log of public theorems with source locations before deriving verdicts. It
   compares unit literals in propositions and device quantities against
   the reviewed input inventory. It includes the cold resistance in
   `design.hot_r` explicitly. Other design quantities are engineering
   choices or calculations listed separately. Zeros and unit factors
   are excluded. This check detects changed literal sets. It cannot
   validate a transcription, its sign, the selected operating conditions
   or whether a future design choice needs a new citation.
5. [test-wiring.sh](test-wiring.sh) is a negative control. It swaps PA8 and
   PB13 on a disposable copy, rebuilds successfully and proves in the kernel
   that the MCU acceptance map now evaluates to false. An extra 470 Ω
   pull-up on ARM_CMD preserves the direct ARM pull but fails the exact
   node and startup wiring checks. Moving just the CPU VDD pin to VDRV
   preserves `rails.logic` and violates `U2.supply` at the powered sample.
   Connecting only the U leg to 3.3 V breaks its input requirement and
   U7's rating while U9, U11 and the VDRV guarantee still hold.
   A fixture part then widens R12 from 1% to 5% at the same 453 kΩ.
   The model admits 12.75 V at 1.218 V feedback, exceeding 12.7 V.
   The divider reads R12 and R8 tolerances from the selected compiler
   specifications. The kernel checks the fitted MPN and typed lookup.
   The specification values themselves are trusted inputs.
   Other fixtures change an encoder pull, load a divider midpoint,
   widen shunt, grading or monitor tolerances, and substitute two 5%
   ARM resistors. A 10 V replacement for C17 breaks R9. A disposable
   inductor fixture checks 6.8 µH against 68 µH. The production inductors
   retain their original device labels in the netlist.
   No production source or generated design is replaced.
6. [test-limits.sh](test-limits.sh) exercises signed interval arithmetic,
   products, quotients, nested binders and observation-dependent quantities.
   An alias of VDD must retain its pin binding. A separate supply
   requirement must justify its use as a nonzero divisor.
   It checks that replacing a counterexample with an in-range value
   satisfying the claim fails kernel checking. It rebuilds disposable source variants
   and requires byte-identical extracted wiring. It proves at the same
   sample point that raising the bus limit to 72 V violates D3 standby,
   a 96 V node budget breaks the required margin on Q1, a 1.6 V gate
   loss breaks the minimum floating supply at U7, 11 V
   ringing violates the R10 clamp budget and an 80 °C inlet violates the
   R11 diode junction bound. Changing the shared site resistance from
   0.24 to 0.35 K/W also breaks the D2 limit, exercising the combined
   heating term. A 500 nA installed leakage ceiling fails to
   cover the TVS3300 at 85 °C. A 3 µA ceiling breaks R10 grading, and
   86 °C exceeds the selected leakage characterization point. These
   negative controls are separate from the verdict counts. Two further
   mutations check that Lean rejects division by `bus_max - bus_max`
   and quantification over `bus_max .. bus_min` at the exact generated
   domain proof lines. A denominator spanning zero also fails, even
   when both endpoints are nonzero. An arithmetic fixture tests affine
   equalities, strict comparisons on a repeated voltage observation,
   counterexamples at zero and 1.5 V, and two nonlinear cases that
   must remain inconclusive. A LINK bound at 46 V fails at the checked
   47 V operating point. Reporting 48 V instead fails the reading check.
   A 47 V bound passes at the sample but fails at a second checked
   point of 70 V. The claim `LINK.voltage != 49V` stays inconclusive
   because none of these samples reach 49 V.
7. [test-registry.sh](test-registry.sh) substitutes the locked STM32
   catalog part in a temporary build. It compares the pad map and MPNs,
   rechecks the supply proofs, and rejects a different ordering code.
   The local CPU declaration is retained in the production fixture to
   preserve the existing KiCad component labels.

The Boolean startup model allows arbitrary input changes, soft rail rises,
boot, halt and ARM drive changes. A stopped MCU releases ARM. The released
level comes from actual pulls. The [shared sequence checker](../../../formal/lean/SequenceCore.lean)
visits the seven states in the startup certificate and checks initial membership,
encoding bounds, closure and both invariants with no firmware assumptions.
The [pin-role check](../../../formal/lean/SequenceWiring.lean) requires U4 and U5 VIN,
EN and SW on the modeled paths through L1 and L2, U5 VOS on VDD, and all
reviewed MCU power pads. For ARM it requires U2 PB1 on ARM_CMD, the fitted
470 Ω R36 and exact node membership on both sides. Inductors and resistors
may face either way. The [mutation tests](lean/WiringTests.lean) cover these
orientations, unpopulated links, missing pads and a controller substitution. The logical
drive abstracts the series resistor. An asserted driver fault can only
pull the shared line low. Delay, fault dynamics, leakage, input current and
contention still require circuit analysis. The board owns its reviewed role map.

## Trust and interpretation

The Lean kernel checks implications about the generated design. We trust
CoHDL resolution and emission, the extractor, the part-to-pin transcriptions,
datasheet readings and the choice of models. The symbol and netlist consistency
checks reduce extraction risk. [The prototype PCB](../docs/layout.md)
has a separate pad-map comparison and KiCad DRC. Lean does not check
placement, copper distribution, spacing, thermal paths or routing.
Both runners use [shared evidence rules](../../../formal/proof_evidence.py).
This board extends the prototype
compiler with shared design limits and optional rating citations on device
preconditions. The compiler verifies types and references. The source
citations, numerical transcriptions and adequacy of the limits still need
engineering review. A source path shows a dependency in the statement.
The reporter does not infer causal sensitivity from a successful proof.

The prototype has no independent observable for a component rating.
A device `quantity` is a definition. An `ensures` equating a definition
to its own literal could be proved by reduction without a hypothesis.
The report therefore identifies the transcriptions separately. For
example, the FET stress check uses 100 V directly, and R10 uses 40 V
through the TVS3300 `clamp` quantity. Both values require human review.

Four additional facts enter Lean as observation hypotheses.
U1 dominant-mode current is used in
the CAN load check, released PB1 leakage in R5, U4 feedback voltage in
the gate divider proof and U5 initial output in the logic supply proof.
`ClauseCheck.Drive.consistent` requires these four facts, the divider
assumption and a powered operating point. The witness uses VIN 48 V, LINK 47 V, VDRV 12 V, VDD
3.3 V, FB 1.2 V, released ARM low and 50 mA at the CAN VCC pin.
This shows joint logical satisfiability. The observation model enforces
neither conservation laws nor a simultaneous bench test. Initial accuracy,
feedback and dominant current retain their cited test conditions. The
reset bound covers PB1 alone. At 150 nA, R1 yields 1.5 mV nominal and
1.515 mV at +1%. `PowerPath.release_corner` checks this difference at an
observation satisfying all five premises. R5 compares the tolerance
corner with the 0.7 V threshold. The high-level drop and clamp checks
use the selected R1/R36 tolerances and power ratings in separate static
load cases.

R2/R3 check voltage and current arithmetic for every modeled link voltage,
conditional on modulation, power factor and efficiency. R6 checks the
two reference extremes across the signed current interval at the design
gain ceiling. R10 combines fitted grading and divider resistance queries
with datasheet limits. For the selected 35 A positive 8/20 µs pulse,
the 89.5 V sum mixes two TVS3300 maxima at 27 °C unbiased and a
TVS0500 maximum at 125 °C prebiased. Applying them together, limiting
overshoot to 5 V and holding installed leakage to 1 µA per section
through 85 °C at ±1% total resistance variation require qualification.
R11 applies the full bridge plus diode load to the same 0.24 K/W
site-to-inlet budget for both junctions, then adds the local package
and interface rises. Hot resistance,
switching loss, sharing and achieved cooling require measurement.
No theorem establishes the burst duration.
The Boolean model excludes analog delays, bounce and brownout thresholds.
The CAN and encoder checks establish physical connections and selected
limits. Firmware must still configure clocks, sampling, commutation,
dead time, break response and diagnostics. No proof establishes FOC stability,
rotor alignment, EMC, isolation, cooling, fault energy or safe operation
under external transients. See the integration limits before physical design.
