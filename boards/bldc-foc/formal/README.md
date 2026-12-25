# FocDrive verification guide

Run `boards/bldc-foc/formal/check.sh` from anywhere in this repository.
Use the prototype compiler built with `cargo build --release` at the root,
Python 3.10+ and elan with the pinned Lean 4.37.1 toolchain. No Mathlib or
Python packages are required. The default compiler is in the root release
directory. Set `COHDL_BIN` to an absolute path to override it. Exact package
versions resolve from the repo library or local cache. For editing,
`FORMAL_INCREMENTAL=1` reuses the Lake build.

## Reading a verdict

The [report](results/report.md) counts 50 instantiated propositions.
**46 are proved conditional on cited datasheet inputs and design assumptions.**
Four are trusted observation clauses. Zero are refuted or unknown. The
[trusted inputs table](results/report.md#trusted-inputs) groups the
transcriptions into 27 rows, including those four clauses. Each row can
cover multiple constants and repeated instances. The two startup invariants
are proved separately. The 70 shared quantities and six device quantity
instances are definitions, excluded from these totals.

A rating proof means **the design limit satisfies the cited datasheet
limit**. No device voltage rating is checked against a net voltage.
Voltage and current fields of `Obs` are mathematical variables. For
example, `rails.gate` uses an assumed U4 feedback range with a fitted
divider, and `rails.logic` uses U5 initial accuracy on VDD. Neither
supplies measured voltages. Wiring proofs establish selected connections.

R1–R11 are the design-level theorem clauses in
[main.cohdl](../src/main.cohdl). Each also has a companion wiring check
in [Theorems.lean](lean/Theorems.lean). The chip matrix follows explicit
source references to each proved rating check. The gate requires a cited
device precondition with a reference to a shared design limit on such a
path for every fitted U, D and Q (22 parts). It separately lists related
requirements chosen by engineering review.
The source table lists generated hypotheses, including unused ones.

* The **trusted** clause verdict identifies a cited device guarantee used
  as a hypothesis. Ratings embedded in proved statements or definitions
  are also trusted engineering inputs. They receive no separate verdict.
  This board has no design-level environment clauses. Operating
  assumptions enter explicitly as ranges, budgets and constants in the
  [specification](../docs/spec.md) and theorem statements.
* **Proved** requires a kernel-checked ascription of the declared obligation.
  A device precondition is checked using its enclosing scope. Parent proofs
  can cite child guarantees. Every generated hypothesis must itself be
  proved or trusted. The report propagates missing dependencies.
* **Refuted** requires a checked counterexample consistent with the trusted
  facts and with all involved observables covered by trusted clauses.
  A sequence refutation needs a reachable violating state.
* **Unknown** includes missing evidence and unsupported translations.
  Either a refutation or an unknown fails this board's release check.

## What comes from the netlist

Resistance is the only numeric electrical property queried from the
extracted design in these clauses. The [direct reads](results/report.md#netlist-resistance-reads)
table is generated from the translator and checked against the audited
resistance equalities. The following groups explain their roles.

| Clauses | Netlist evidence |
|---|---|
| R10 | R33–R35 grading ratios, R3/R4/R7 monitor divider and R14 temperature pull |
| R5, R9 and each driver’s `drive` | R1 ARM pull-down, R36 command limiter and pull resistance at each EN |
| `rails.gate`, `U4.timing` | R12/R8 feedback divider and RON resistance |
| Each leg’s `bridge` | Two fitted gate resistors compared with `gate_r` |
| Each leg’s `measurement`, `dissipation` and each amplifier’s `input_range` | Shunt part values and resistance seen from INP |
| `encoder.angle`, `comm.end_node` | CS and interrupt pull-ups and CAN termination |

## Reproduction and audit

1. Two temporary copies of the same source are built and documented. Both
   locks must remain byte-identical. The full build outputs, translated
   design, clause metadata and generated propositions must match across runs.
2. [extract.py](extract/extract.py) reads the KiCad netlist, docs pin tables
   and schema-2 contracts. Exact rational SI values and symbol IDs are used.
   [Generated/Drive.lean](lean/Generated/Drive.lean) is the flat design.
   [ClausesDrive.lean](lean/Generated/ClausesDrive.lean) gives each instantiated
   statement and checks proposed resistance constants against that design.
   It resolves qualified references such as `FocDrive.bus_max` to the same
   Lean definition used by the top-level theorem. Design quantities are
   parameterless arithmetic over constants and other design quantities.
   Definitions are emitted in dependency order. Nonzero divisors in these
   quantities get audited kernel checks.
   The single fitted resistor to ground query is syntactic. It does not
   calculate equivalent resistance through other components.
3. [ClauseProofs.lean](lean/ClauseProofs.lean) proves the obligations.
   [ClauseCheck.lean](lean/ClauseCheck.lean) is generated by ascribing each
   proof to its matching obligation. A separate consistency witness
   prevents proof by contradictory hypotheses. Board-specific physical
   pad checks in [Board.lean](lean/CohdlVerify/Contracts/Board.lean) compare
   selected fitted MPNs and numbered pads with a hand-authored acceptance
   map. These checks include the complete MCU pin order and each bridge
   cell, even when a library passive has no named pin table in docs.
4. The token gate strips comments and strings, then rejects forbidden proof
   escapes including `sorry`, `admit`, `axiom` and `native_decide`. The default
   run cleans Lake before building. The axioms audit covers the wiring and
   sanity theorems, all clause and sequence ascriptions, consistency, and
   every generated resistance lemma. It permits only `propext`,
   `Classical.choice` and `Quot.sound`. The reporter compares the logged
   theorem names with the requested list before deriving verdicts. It
   compares unit literals in propositions and device quantities against
   the reviewed input inventory. It includes the cold resistance in
   `design.hot_r` explicitly. Other design quantities are engineering
   choices or calculations listed separately. Zeros and unit factors
   are excluded. This check detects changed literal sets. It cannot
   validate a transcription, its sign, the selected operating conditions
   or whether a future design choice needs a new citation.
5. [test-wiring.sh](test-wiring.sh) is a negative control. It swaps PA8 and
   PB13 on a disposable copy, rebuilds successfully and proves in the kernel
   that the MCU acceptance map now evaluates to false. No production source
   or generated design is replaced.
6. [test-limits.sh](test-limits.sh) rebuilds disposable source variants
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
   negative controls are separate from the verdict counts.

The Boolean startup model allows arbitrary input changes, soft rail rises,
boot, halt and ARM drive changes. A stopped MCU releases ARM. The released
level comes from actual pulls. The reachable-set certificate checks initial
membership, closure and both invariants with no firmware assumptions.
The sequence wiring check accepts an IC path through a fitted series
inductor from pad 1 to pad 2. For ARM it requires U2 pad 17 on ARM_CMD,
the fitted 470 Ω R36 and its exact ARM_CMD → ARM pad pair. The logical
drive abstracts the series resistor. An asserted driver fault can only
pull the shared line low. Delay, fault dynamics, leakage, input current and
contention still require circuit analysis. The stronger supply check fixes both buck
MPNs, switch pads, inductors and destinations. This extension is local to
the board.

## Trust and interpretation

The Lean kernel checks implications about the generated design. We trust
CoHDL resolution and emission, the extractor, the part-to-pin transcriptions,
datasheet readings and the choice of models. The symbol and netlist consistency
checks reduce extraction risk. [The prototype PCB](../docs/layout.md)
has a separate pad-map comparison and KiCad DRC. Lean does not check
placement, copper distribution, spacing, thermal paths or routing.
The original PoC remains independent. This board extends the prototype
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
`ClauseCheck.Drive.consistent` requires their conjunction **and** a powered
operating point. The witness uses VIN 48 V, LINK 47 V, VDRV 12 V, VDD
3.3 V, FB 1.2 V, released ARM low and 50 mA at the CAN VCC pin.
This shows joint logical satisfiability. The observation model enforces
neither conservation laws nor a simultaneous bench test. Initial accuracy,
feedback and dominant current retain their cited test conditions. The
reset bound covers PB1 alone at nominal pull resistance.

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
