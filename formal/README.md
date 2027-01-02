# CoHDL × Lean 4 — formal-verification PoC

User requirements are written as theorems about a design, and devices and subdesigns as
contracts. The Lean 4 kernel checks both against facts extracted from real compiler
output.

See [RFC-036 stabilization](STABILIZATION.md) for the cross-board checks
and remaining design questions.

There are two layers:

* **Round 1, hand-stated (`Theorems.lean`, 63 theorems).** Contracts are Lean
  `structure`s and requirements are Lean `Prop`s, written by hand.
* **Round 3, source-stated (`Generated/ClausesRevB.lean` + `ClauseProofs.lean`).**
  The statements come from **clauses written in CoHDL source**: `requires` / `ensures` /
  `theorem` / `quantity`, plus a `sequence` block. The compiler prototype on this branch
  exports them as `<name>-contracts.json`, `extract.py clauses` translates that file into
  Lean propositions over the extracted `Design`. Generated arithmetic proofs and
  manual Lean proofs share the same kernel checks. This applies to
  `formal/poc/rev-b`, a copy of rev B carrying 26 clauses and one
  8-invariant sequence. See [Source clauses](#source-clauses--lean-round-3).

The example is the OpenWalkieTalkie main board. Rev A (the r6 release) has known
hardware bugs and rev B fixes them, so the theorems should fail on A and pass on B. They
do, and the checks also expose four issues beyond the README tables (see
[Findings beyond the brief](#findings-beyond-the-brief)).

Round 1 changed nothing outside `formal/`. Rounds 2–3 added the clause syntax to the
compiler (a prototype, not an RFC; see `docs/compliance-report.md`). For round 1 the
compiler is still a black box. The OpenWalkieTalkie checkout is only read.

## Run it

```sh
formal/check.sh                 # default builds CoHDL v0.9.0 and the local compiler
OWT_REPO=/path/to/openwalkietalkie COHDL_BIN=/path/to/cohdl-0.9.0 formal/check.sh
```

`check.sh` does the following:
1. Builds CoHDL **v0.9.0** from this repository's tag, in a git worktree under
   `formal/tmp/`. That is the version rev B's README pins. It also builds **this
   repository's compiler** (`cargo build --release`), which is the one that understands
   clauses.
2. Runs every extractor **twice** into separate directories and `diff -r`s the results.
   Any byte difference fails the run. Round 3 adds two steps here:
   * `formal/poc/rev-b` is built with the new compiler, and its `contracts.json` is
     translated into `Generated/ClausesRevB.lean` plus `clauses-revb.json` (metadata
     for the report).
   * A gate checks that the copy extracts to **the same `Design`** as the original
     `rev-b/source/main` built by 0.9.0. The clauses change no netlist fact.

   Then `extract.py checks` writes `lean/ClauseCheck.lean` and
   `lean/SequenceCheck.lean`. They re-ascribe the hand proofs to their
   respective obligations. The extractor and reporter validate the same mapping from clause
   IDs to theorem names. The [arithmetic generator](automatic.py) uses scoped
   observations, rational intervals and checked specializations. It finds
   the 975 A·Ω endpoint for all four refuted charge-rate claims and
   varies IO_3V3 at nominal feedback to refute the operating limit. The kernel
   also checks the applications of the local proofs under `Flat`.
3. Runs the token gate: no `sorry`, `admit`, `axiom`, `native_decide`, `implemented_by`,
   `extern`, `unsafe`, `opaque` or `debug.skipKernelTC` in Lean *code*. Comments and
   strings are stripped first.
4. Runs `lake build` **from clean** (`FORMAL_INCREMENTAL=1` reuses `.lake`), which
   kernel-checks every theorem.
5. Reads each compiled project module through Lean. The audit rejects local
   axiom declarations and checks the transitive axioms of **all** theorems,
   including private proofs and generated helpers. Only `propext`,
   `Classical.choice` and `Quot.sound` are permitted. The gate also runs
   `#print axioms` for public theorems with source locations. The returned
   names must match that inventory exactly, including multiplicities.
6. Writes `results/report.md`. Each verdict there comes from *which* theorem the kernel
   accepted (`T2_revB` vs `T2_revA_fails`, `ClauseCheck.RevB.auto.power_charge_rate_proved` vs
   `…_refuted`). If a round-1 theorem is missing, the report fails; it cannot claim an
   unchecked result. A clause with no accepted ascription is reported `unknown`.

The [diagnostic fallback](STABILIZATION.md#how-to-read-a-result) can
recover audited value-clause results if a board or sequence proof fails.
In that case the command fails and the JSON marks the reduced scope.

Requirements: Python 3.10+ (standard library only), `cargo`, `elan`/`lake` (toolchain
pinned in `lean/lean-toolchain`: Lean **4.37.1**, core only — **no Mathlib**), `git`.
`cohdl install` needs the registry the first time; it is cached in `~/.cohdl`
afterwards.

## Layout

```
formal/
  check.sh                         the pipeline above
  extract/extract.py               extractor (3 design front ends + `clauses` + `checks`)
  board_model.py                   physical components, netlist parsing and pad queries
  selected_parts.py                feature manifest and selection checks
  clauses.py                       clause translation and proof ascription
  automatic.py                     bounded search for interval and witness certificates
  proof_evidence.py                domain checks, admission and composed proofs
  evidence_report.py               machine-readable proof and counterexample records
  lean_emit.py                     shared Lean identifier handling and sequence translation
  extract/gate.py                  token gate, audit commands, log and whitelist checks
  lean_audit.py                    Lean module inventory and theorem dependency checks
  extract/report.py                results/report.md from the axioms log
  lean/CohdlVerify/Sym.lean        identifier encoding
  lean/CohdlVerify/Design.lean     stable import for the shared Netlist module
  lean/Netlist.lean                data model, logical pins and physical network queries
  lean/CohdlVerify/Contracts/*.lean  device contracts (datasheet), Cell/Speaker (off-board),
                                   Power.lean = Power subdesign contract + design queries
  lean/CohdlVerify/PowerSeq.lean   T7 transition system and its generic proofs (round 1)
  lean/ContractModel.lean          shared Obs, selected-spec and netlist queries
  lean/ResistancePaths.lean        ordered terminal paths and resistance sums
  lean/SequenceCore.lean           shared sequence semantics and certificate/trace proofs
  lean/SequenceTests.lean          sparse-state and assumption regressions
  lean/NetPaths.lean               fitted part, pin and nonpolar connection checks
  lean/SequenceWiring.lean         model-to-netlist checks against reviewed pin roles
  lean/WiringTests.lean            swaps, missing pads, DNP and polarity regressions
  lean/CohdlVerify/SeqSem.lean     board-specific netlist bridges
  lean/Generated/{RevA,RevB,RevBPcb,FwHwA,FwHwB}.lean   extractor output (committed)
  lean/Generated/ClausesRevB.lean  clause statements + obligations, generated from contracts.json
  lean/Theorems.lean               round-1 proofs and witnesses, independent of the source clauses
  lean/ClauseProofs.lean           proof that the selected point is consistent
  lean/ClauseCheck.lean            local proofs, manual ascriptions and their composition
  lean/SequenceProofs.lean         sequence certificates and counterexample traces
  lean/SequenceCheck.lean          generated ascriptions for all three designs
  lean/Feedback.lean               independent divider equivalence and corner witnesses
  lean/ContractBounds.lean         shared rational interval rules
  poc/rev-b/                       the clause-carrying rev B copy (see poc/README.md)
  results/report.md                results and public theorem dependencies
  results/evidence.json            local JSON with links to source and kernel evidence
```

## Architecture

```
 rev-b/source/main ──cohdl 0.9.0 build──► .net + BOM ─┐
                   └─cohdl docs ─────────► pin tables ─┤
 rev-a r6 main-45deg.kicad_pcb + bom.csv ──────────────┼─► extract.py ─► Generated/*.lean ─┐
 rev-b main-revb.kicad_pcb + bom.csv (cross-check) ────┤                                   │
 openwalkietalkie src/board.rs (cfg hw-a / hw-a+hw-b) ─┘                                   ▼
                                Contracts/*.lean (datasheets, hand-written) ─► Theorems.lean ─► kernel

 formal/poc/rev-b ──this repo's cohdl build──► contracts.json ─► extract.py clauses ─► ClausesRevB.lean
        (clauses in source)          └──────► .net (gate: = RevB) ┘          (statements)      │
                                              ClauseProofs.lean ─► ClauseCheck.lean ───► kernel
                                            SequenceProofs.lean ─► SequenceCheck.lean ─► kernel
```

* **`Design`** (`Design.lean`) is the flat, post-expansion netlist that `cohdl build`
  emits: parts (ref, value string, the value parsed to an exact `Rat` with its unit, MPN,
  device, fitted/DNP, device pin table) and nets (name, (ref, pad) nodes).
  The selected specification table adds information absent from the netlist,
  such as resistance tolerances and voltage ratings.
* **Device contracts** (`Contracts/`) say how a part *behaves*. Each one is a `Model` plus
  a `Datasheet : Model → Prop` envelope, with every constant cited (TI SLUS810N for the
  BQ24073, Richtek DS6150A/B-06, TI TPS22918, SiFli DS5201 V2.5, the H0216F002AMT003A
  module spec, the Nsiway NS4150B V1.1). `BQ24073.typical_ok` and `worstHigh_ok` prove
  that a typical part and a part at the top of every tolerance band both satisfy the
  contract. That is what lets T1-robust quantify over all admissible parts.
* **Subdesign contract** — `PowerContract d` is the interface the parent design relies on:
  exactly one BQ24073, R_ISET inside the datasheet's range, EN1/EN2 strapped to USB500,
  an RT6150B making IO_3V3 through a divider, and that regulator enabled by
  SYSTEM_SUPPLY. It is checked on the flattened netlist, so it also applies to the
  released PCBs, which have no hierarchy.
* **Requirements** are `Prop`s over a `Design` (and, where needed, a contract model). For
  each board, either the requirement or its **negation** is proved. A failing row is
  therefore a kernel-checked counterexample, and `*_witness` theorems pin the exact
  numbers the report quotes.

### Identifiers: why numbers instead of strings

In Lean 4.37, `String` is backed by a byte array, and the kernel compares strings by
decoding them. That made `decide` about 6× slower than comparing natural numbers. Each
identifier is therefore a `Sym`: the big-endian UTF-8 bytes of the string, read as a
base-256 number after a leading `1` sentinel. The encoding is injective. Generated files
print the string as a comment beside each number. Each generated file also carries a
`…Symbols : List (String × Nat)` table, which `Theorems.symbols_*` re-checks in the
kernel, and `sym! "X"` in theorem statements expands to the literal (`sym_macro_ok`).

### Proof methods

* `decide +kernel` evaluates the computable queries in the kernel. The
  arithmetic proofs avoid native code evaluation and use only the standard axioms.
  They enter through the decidability instances of core `Rat`. Plain `decide` gets
  stuck on `Rat` arithmetic, and `norm_num`/`linarith` would need Mathlib, which was
  deliberately left out (see Decisions).
* Ordinary tactic proofs handle the contract-quantified statements (T1-robust, T5) and
  the transition-system induction (T7).

## Source clauses → Lean (round 3)

### What is translated

`contracts.json` (schema 2) carries each clause's expression tree. Every reference in it
is already resolved by the compiler's own checker, and per scope node it carries
`bindings`: local instance → designator / pin → net, port → IR net, local net → IR net.
`extract.py clauses` turns each clause **instance** into a Lean `def`:

* a device clause once per instance of the device, named by designator (`«U6».«iset_range»`);
* a part clause once per selected instance of that part, added to the underlying
  device scope after checking the fitted MPN (`«U7».«reference»`);
* a subdesign clause once per use-site node (`«power».«charge_rate»`);
* design clauses once (`«design».«…»`).

The shared [contract model](lean/ContractModel.lean) supplies the following terms.

| source | Lean |
|---|---|
| `PIN.resistance` | netlist term: the single fitted resistor between the pin's net and GND. Emitted as a constant `t.«U6.ISET.resistance»` **plus** a lemma `….eq : revB.pinResistance? … = some t…` checked by `decide +kernel` against `Generated.revB` |
| `INST.resistance` (spec field) | netlist term: the part's own value (`partOhms?`), same `_eq` pattern |
| `resistance_between(A, B)` and `series_resistance(A, M, B)` | `pathResistance?` verifies the ordered nets, unique fitted segments, reference designators and nominal sum. Extra fitted loads on a midpoint invalidate the path. |
| Other selected `INST` spec fields | exact IR value, with `specValue?` checking the fitted MPN, field and unit. The compiler's spec table is trusted. 1% is encoded as 1. |
| `NET/PORT/PIN.voltage` | observable `o.v "NET"`, keyed by the IR net, so port `power.VBUS` and net `USB_VBUS` are the same observable |
| `PIN.current` | observable `o.i "U6" "BAT"`, summed over the logical pin's pads and positive into the device |
| `quantity Q(k: Voltage): … = e` | `def «U6».«Q» (arg0 : Rat) : Rat := e`. A quantity reading an observation also takes `o : Obs` before its parameters. |
| `forall k in lo .. hi: P` / `exists …` | `∀ k : Rat, lo ≤ k → k ≤ hi → P` / `∃ k, lo ≤ k ∧ k ≤ hi ∧ P` |
| `a in lo .. hi`, `=>`, `&&`, `\|\|`, `!` | `lo ≤ a ∧ a ≤ hi`, `→`, `∧`, `∨`, `¬` |
| citing a clause (`power.charge_rate`) | that clause's `def` applied to the same `o`, i.e. flat inlining |

Numbers are exact rationals in CoHDL base units. For example, `250mA` = `1/4`
and `797V` = `797`. K_ISET has dimension `A·Ω = V`. A device generic can
read a selected field that records its origin. An unavailable path in a
proof obligation yields `unknown` with a reason. An unavailable trusted
input, a missing specification or an unsupported feature stops extraction.

### Obligations and verdicts

* **trusted**: a device or part `ensures` (must carry `#[source]`, the datasheet) and a design
  `requires` (the environment). These form `Flat o`. `Consistent : ∃ o, Flat o` is proved,
  so the trusted set is not vacuous.
* Every translated division and quantifier needs a kernel check for a
  nonzero denominator or ordered endpoints. Scoped checks use the enclosing
  binders and eligible local premises. Even an existential must have defined
  arithmetic over its entire range. Unproved guards stop the gate.
* `Hreq(S)` contains S's own requirements. The backend filters these by
  overlapping observables, retaining closed requirements. Subdesign requirements are
  discharged under the parent's `Hreq` and may use sibling guarantees
  on the same voltage net. A device can use matching guarantees of the
  enclosing subdesign and its direct children. The reporter tracks
  providers as prerequisites and withholds circular credit.
* For subdesign guarantees and design theorems, `Hyp` includes `Hreq(S)`,
  cited child guarantees, and local device guarantees cited directly or
  sharing an observable with the inlined goal.
* A local refutation witnesses `∃ o, Flat o ∧ ¬ c o`. Before earning credit
  it must also satisfy the applicable ancestor requirements at that same
  observation. Generated `composed.*` theorems check every premise
  application against `Flat`. A pin-dependent counterexample additionally
  checks the candidate's readings and `Flat` at the same point. A blocked
  observation can supply a local diagnostic while its verdict stays
  unknown. See [evidence rules](STABILIZATION.md#how-to-read-a-result).

The report's verdict:

| verdict | rule |
|---|---|
| **proved** | `Proved` (or `Defined`) is kernel-checked, and every clause in its `Hyp` / `Hreq` is itself proved or trusted (propagated to a fixpoint) |
| **refuted** | A kernel-checked `Flat` witness, with all of its trusted inputs admitted and every goal observable mentioned by a trusted input. This occurrence check alone cannot establish physical realizability. |
| **trusted** | An environment assumption or a cited device guarantee whose device requirements have been discharged. |
| **unknown** | none of the above |

### `sequence` semantics (`SequenceCore.lean`)

The generated file turns the block into a `Seq.Model` value (pure data). The
interpreter is written once:

* **State**: one bit per `input` / `rail` / `controller`, and a 2-bit drive per driven net
  (released, low, high). Released nets take their level from the **netlist** pull
  (`pullsOf d` = `Design.pullOf` per net). That is how rev A and rev B differ.
* **`settle`**: one pass, top to bottom.
  * `rail N = E` is up iff E.
  * A soft rail `rail N: supply S, enable E` stays up iff it was up, S holds and E holds.
  * A controller keeps running iff it ran and its supply holds; when it is not
    running, every net it drives is released.
* **Events**: an input on/off, a soft rail rising, a controller boot/halt, a controller
  driving a net low/high/release. Each event is followed by `settle`.
* **`assume`**: a drive to a listed value is allowed only where the condition holds.
  Each invariant names the assumptions it relies on (`under`).
  Assumptions and invariants read the whole settled state, even when they
  appear before the referenced items. Rail and controller guards retain their
  source-order restriction.
* **Proof**: one certificate per (design pulls, `under` set). The kernel computes the
  reachable set with a worklist (`Seq.reach`). The checker visits only the entries
  in the explicit certificate. A bounded bitmap indexes small state codes
  and a sparse tree indexes the rest. It requires the initial state, checks each encoding
  against the bit width, tests every invariant and verifies closure under all
  allowed events. By induction, `Seq.closed_sound` gives `∀ reachable s, inv s` for
  any passing candidate, independently of the search procedure.
* **Refutation**: an explicit trace of allowed events (`Seq.refute_of_trace`).
* **Wiring** checks the generated model against the reviewed power path in
  [SeqSem.lean](lean/CohdlVerify/SeqSem.lean). It checks U6 IN/BAT/OUT, U7 and
  U8 VIN/EN/VOUT, U10 pads 1/3/6 and U5 VCC/PA10/PA11/PA44 on every board.
  U10 uses numbered pads because its imported symbol lacks a pin table.
  The MCU binding must agree with the source instance path, designator and MPN.
  For a named pin, every expected pad must agree with the pin table and net.

The board report requires the eight reviewed invariants and their firmware
assumption sets. Every design column needs a wiring proof and either a proof
or a trace refutation for each invariant. Missing evidence fails the gate.
See [sequence certificate checks](STABILIZATION.md#sequence-certificates).

Semantic boundary: this is a discrete, untimed, Boolean model with interleaving events.
* No voltages, thresholds, soft-start durations or brown-out hysteresis.
* "Up" means up.
* A guard may only read items above it (E1508), so `settle` is a function, not a
  fixpoint. There is no feedback between rails.
* Every assumption is a firmware contract on drive events only.
* `wiring` checks connectivity and guard shape. The mapping of manufacturer
  pads to functions is reviewed input. Device behavior and the time required
  to reach a stable level remain assumptions, as in A1–A5 of round 1.

## Trust boundary

The kernel checks the step from *(generated design + contracts)* to *theorem*. The rest
is trusted, and listed here so it can be reviewed:

| Trusted | Why / mitigation |
|---|---|
| Lean kernel | The project pins 4.37.1. Check the actual kernel version and build mode in the report. |
| `cohdl` 0.9.0 (`build`, `docs`) | produces the rev B netlist and pin tables. Rev B's own parity check shows source = released PCB, and `RevBPcb` independently re-proves every rev B result from the released KiCad board |
| `extract.py` | small, stdlib-only, deterministic (gated). Symbol tables are kernel-checked; `S_*` sanity theorems catch structural extraction errors |
| Datasheet transcription in `Contracts/` | every constant cites its page/table; the PDFs were read with `pdftotext` (local copies in the OWT repo, TI/Richtek/Nsiway downloads) |
| `bindings` table in `Theorems.lean` (firmware role → net) | human glue; derived from `src/board.rs` constructor signatures and its doc table |
| `controlNets`, `rails` lists | the requirement's scope, stated explicitly |
| Off-board facts (`Cell.lean`) | pack capacity and NTC, speaker impedance — cited to the READMEs/source |
| this repo's `cohdl` (contracts.json) | resolves every clause reference; the copy's netlist is gated equal to the 0.9.0 original's |
| `extract.py clauses` | proposes statements and constants; constants are re-derived by the kernel (`_eq`), and statements are printed in `ClausesRevB.lean` with the source text beside each |
| trusted clauses in source | device `ensures` (datasheet, `#[source]`) and design `requires` (environment); the `sequence` item lines |

## Inputs actually used, and why

* **Rev B**: `hardware/rev-b/source/main` (design `OpenMicroDialRevB`), built with
  **cohdl 0.9.0** after `cohdl install`. The source is copied to `formal/tmp/work*/`
  first, because `cohdl build` writes `out/` and `design.lock` into the project. The
  regenerated `design.lock` was byte-identical to the checked-in one. DNP flags come
  from the project's `assembly.json` (C52, C53, C58, L6, R44).
* **Rev A**: the **released r6 PCB** (`main-45deg.kicad_pcb` + `main/assembly/bom.csv`),
  **not** the r6 CoHDL source:
  * The r6 source passes `cohdl check` under 0.7.1 but does not `build` under 0.7.1,
    0.9.0 or 0.10.0. Each blocker was patched in a scratch copy only, and each patch
    exposed the next:
    * E010: a `#[doc("https://…")]` URL, in `display_parts.cohdl:25`.
    * E1006: an unclosed outline DXF polyline.
    * E807: footprint `FP_DIANWEI_8_03A5_031250` has pads `MP1`/`MP2` that device
      `H0216F002AM` does not declare.

    At that point I stopped patching.
  * More importantly, the r6 source is **stale**: it still has the SGM41562 charger, the
    fixed-output IO regulator, no R37/R42/R43, and the 100k NTC harness. The board that
    was actually built (and that has the bugs) has the BQ24073, R37 = 2.55 kΩ and
    R42/R43 = 1M/180k. Rev B's README confirms this ("r6's previously missing
    microphone, charger and adjustable IO-regulator changes").

  The KiCad front end reads pad nets and `dnp` attributes. MPNs come from the BOM.
  Device pin tables are reused from rev B's `cohdl docs`, matched by MPN (same
  BQ24073RGTR, SF32LB525UC6 and RT6150BGQW parts).
* **Firmware**: `src/board.rs`. The extractor evaluates `#[cfg(...)]` for `{hw-a}` and
  `{hw-a, hw-b}` and walks `init()`, collecting `p.PAnn` per field or statement. The two
  maps differ in exactly the three roles the rev B README lists (speaker
  PA20→PA01, CAL park on PA00, CHG_STATUS on PA33).

## Results (from `results/report.md`)

| # | Requirement | rev A | rev B | Method | Counterexample / numbers |
|---|---|---|---|---|---|
| T1 | charge ≤ 0.5 C, I = 890/R_ISET, 500 mAh | ✗ | ✓ | `decide +kernel` ℚ | A: R37 2.55 kΩ → **349.02 mA** > 250. B: 3.6 kΩ → 247.22 mA |
| T1-robust | same, ∀ datasheet-admissible part (K_ISET ≤ 975) | ✗ | **✗** | contract-quantified | B: 975/3600 = **270.8 mA**. The bound requires actual R_ISET ≥ 3.9 kΩ including tolerance. |
| T2 | 7 control nets each have a pull | ✗ | ✓ | `decide +kernel` | A: TOUCH_RESET = {U3.3 TP_RST, U5.56 PA44}, no resistor. B: R45 100 k → GND |
| T3 | worst-case IO_3V3 ≤ abs-max of every IC pad it reaches | ✓ | ✓ | `decide +kernel` ℚ | typ 3.278 V, worst 3.367 V ≤ 3.6 V (SF32 GPIO, tightest) |
| T4 | battery connector carries 10 k NTC → TS | ✗ | ✓ | structure + ℚ | A: TS → J4 wire pads (J3.2 = GND), 100 k NTC → V_TS ≥ **7.2 V** > V_COLD 2.0 V |
| T5 | no undervoltage, 3 sources × 2 speaker states | ✗ | ✗ | contract-quantified refutation | both: USB only + max volume, demand ≥ **775.8 mA** > 500 mA |
| T6 | board pin map = firmware pin map | ✓ (hw-a) / ✗ (hw-b) | ✓ (hw-b) / ✗ (hw-a) | `decide +kernel` | hw-b on A: AMP_ENABLE is PA20 there, CAL sits on PA01 |
| T7 | power/reset invariant on all reachable states | ✗ | ✓ | induction | A: [cell in, IO reg up] → MCU off, TOUCH_RESET **floats** |
| S, P | sanity; Power subdesign contract | ✓ | ✓ | `decide +kernel` | |

Every rev B row is also proved on the released rev B PCB (`*_revBPcb`).

**Source clauses (rev-b copy).** The 26 declarations yield 27 instances.
16 are proved, 5 refuted and 6 trusted.
* `power.charge_rate_robust` and `design.charge_rate_robust` are refuted: T1r, now stated
  in source as `forall k in 797V .. 975V: charger.I_CHG(k) <= 250mA`.
* `power.charge_corner` and `power.charge_hw006` include the selected ±1%
  grade. At 3564 Ω, the 273.57 mA programmed ceiling exceeds 250 mA and
  225 mA. The model still proves a 275 mA pin-current bound under the
  charge-mode assumption. [The R37 substitution test](STABILIZATION.md#changing-a-part-without-rewriting-a-proof)
  rechecks both capacity cases with three 1% replacements. A fourth build
  keeps 3.6 kΩ and changes the grade to 5%, admitting both a generated
  65/228 A observation and an independently checked 280 mA point.
* `design.io_3v3_abs_max` follows from the ideal DC divider relation and
  U7's feedback range in regulation. The local adjustable part contributes
  guarantees for U7 and U8. The IO proof uses only U7. [Feedback.lean](lean/Feedback.lean)
  checks the R42/R43 connections and the assumptions.
* `design.io_3v3_recommended` is refuted. With 500 mV feedback the
  generated point reaches 5941/1782 V (about 3.334 V). It satisfies the
  absolute limit and exceeds the display's recommended 3.3 V upper limit.
  An independent 505 mV point reaches 3.36 V.

**Sequence `power_up`.** 8 invariants. Rev B (source and released PCB) proves 7 and
refutes `panel4v_after_logic_hw`, which is T7-seq hardware-only. Rev A refutes
`touch_reset_low` / `touch_reset_determined`, matching T7.

The full table, the dependency list and the round-1 ↔ clause alignment are in
`results/report.md`.

### Findings beyond the brief

1. **T1 holds only for a typical part.** The BQ24073 datasheet guarantees K_ISET
   between 797 and 975 A·Ω. At the top of that range, the nominal resistor permits 270.8 mA,
   which is 0.54 C, 8 % over the 0.5 C limit. If 0.5 C is a hard cell limit, R37 needs to be ≥ 3.9 kΩ
   (`T1robust_of_bound`) at minimum resistance. With ±1% tolerance the nominal
   value must be at least 3900/0.99 Ω, about 3939.4 Ω. A nominal 3900 Ω
   permits 3861 Ω and about 252.5 mA in this model.
   Also, `docs/hardware-design-constraints.md` HW-006 records the
   cell as **450 mAh**, not 500. At 450 mAh even the typical 247 mA exceeds
   0.5 C = 225 mA (`T1_revB_hw006_fails`).
2. **IO_3V3 vs the display's recommended IOVDD.** Abs max holds (T3). However, the module
   spec's *recommended* IOVDD maximum is 3.3 V, and the worst-case rail is 3.367 V
   (V_FB 0.505 V, 1 % resistors). The typical rail, 3.278 V, is fine (`T3op_*`).
3. **T8 (rev B): display pin 6 is a power *output*.** It is tied to IO_3V3 through
   R48 0 Ω. The module spec §4 lists pin 6 as "TP 3.3 — Touch panel Power output", and
   rev A's README called it the module's own touch-supply output. Rev B's change #7
   intends the touch IC to run from IO_3V3. The spec does not say whether the module
   tolerates back-driving that output. This is a flag for the vendor, not a proven
   defect.
4. **T7-seq.** Rev B's hardware does not order PANEL_4V after IO_3V3: the MCU can boot
   and raise PANEL_ENABLE before the IO regulator finishes soft-start. The order holds
   under the firmware contract (PANEL_ENABLE high only while PANEL_LOGIC is up, and
   PANEL_VCI_ENABLE not dropped meanwhile), which `src/board.rs` follows
   ("PA11 logic, then PA10 4V"). The spec's power-sequence figure (§9.2) is an image
   and was not transcribed, so this order is design intent, not a cited requirement.

## Model assumptions (each is visible in the Lean source)

**Charger / T1, T4**
* A typical part is K_ISET = 890. The robust form uses the datasheet's 797…975.
* Round 1 uses nominal resistance. The fitted-corner clauses also use
  the initial R37 tolerance from the selected part. The model omits
  ageing, temperature drift and other unmodeled changes in resistance.
* Pack capacity is 500 mAh (rev B README #8). Sensitivity is checked at 450 mAh
  (HW-006).
* NTC R25: rev B uses 10 kΩ 103AT (README #6). Rev A uses Murata NXFT15WF104, 100 kΩ
  (r6 source `ntc_harness`; Murata datasheet).
* T4 is checked at 25 °C, for every I_NTC in 72…78 µA. With 100 kΩ the TS pin cannot
  actually reach 7.2 V. Above V_IN − 200 mV the BQ24073 *disables* TS monitoring, so
  rev A either faults cold or charges with no temperature protection. Both outcomes
  violate T4.

**IO rail / T3**
* V_OUT = V_FB(1 + R1/R2), with V_FB 0.495/0.5/0.505 V.
* Resistors are ±1 %, tied to the RC0402**F**R MPNs (`T3_divider_parts`).
* The SF32 GPIO-bank VIO is 3.3 V. The datasheet gives V_IN ≤ VIO + 0.3 V without
  stating VIO for the PA bank, so this is an **assumption**.
* "Exposed pads" are IC pads on IO_3V3, or one fitted resistor away from it. Two-hop
  paths, such as the button pull-ups through a 100 k + 1 k series pair, are not
  followed; those reach the MCU at lower stress. Every exposed IC pad must have a
  contract rating, or T3 fails.

**Power budget / T5**
* NS4150B output power scales with VDD² from the datasheet's 2.0 W at 5 V into 4 Ω,
  1 % THD.
* Efficiency η ≤ 0.90 (the datasheet's best figure), so the derived current is a
  *lower* bound.
* Instantaneous supply power peaks at 2·P_O (sine output, constant η).
* SYSTEM_SUPPLY is taken at V_O(REG),min = 4.3 V. The bound grows with V, so this keeps
  it a valid lower bound.
* The speaker is 4 Ω, from rev B's `audio.cohdl` placement hint; it is off-board.
* The MCU counts at 7.36 mA (CoreMark at 192 MHz, Table 4-4). Display, flash and radio
  count as 0, since none has a datasheet figure here.
* **SYSTEM_SUPPLY bulk-capacitor buffering is ignored.** The refutation is against
  *instantaneous* demand. `T5_average_not_refuted` proves the average lower bound
  (393.6 mA) is below even I_INmax,min = 450 mA. The kernel-checked counterexample
  therefore depends on the peak model. It agrees with the bench (rev A reset, rev B
  known limitation 8), but it is not a transient simulation.
* With the cell present, supply capacity is left abstract (`Env.supply`). The cell's
  discharge rating is not documented (HW-006 is open). T5 is refuted by the USB-only
  mode alone, so the result does not depend on it.

**Sequencing / T7** (`PowerSeq.lean`)
* A1: SYSTEM_SUPPLY = USB ∨ cell (power path).
* A2: rails collapse in the same step their supply or enable goes away, and rise only by
  an explicit soft-start event when supply and enable hold.
* A3: a non-running MCU (off, browned out, or in PMU shutdown) leaves its pads at high-Z
  (rev B README: "the HPSYS pads power down with the core").
* A4: an undriven net sits at its pull. No pull, or pulls in both directions, means
  `float`.
* A5: running firmware may drive any control pin at any time, unless the explicit
  firmware contract is assumed (T7-seq only).
* The model is parameterised by `factsOf d`: regulator straps, load-switch wiring and
  the three pulls, all computed from the netlist. The only difference between rev A and
  rev B in T7 is `touchRstPull = .none` vs `.down`.

**Firmware / T6**
* The role→net `bindings` table is trusted.
* `required = false` only for the CAL park, since firmware need not touch CAL.
* The firmware may claim no pin outside the table.

## Decisions taken without asking

* **No Mathlib.** `decide +kernel` on core `Rat` was enough for every numeric goal, and
  it keeps the build small and pinned. The cost is a ~2.5 min `Theorems` build, almost
  all of it `decide` over netlists of about 140 parts.
* **Rev A from the released PCB** (see above). I also added a third extraction, the
  released rev B PCB, as an independent cross-check of the compiler path.
* **T1-robust, T3-op, T8 and T7-seq** were added beyond the brief, because the contract
  approach surfaced them directly. The brief's T1–T7 are all present as specified.

## Not done / limitations

* **Clause proofs live in Lean.** The compiler type-checks and exports.
  [Automatic arithmetic](STABILIZATION.md#automatic-arithmetic) covers a
  restricted fragment. Unsupported goals need a manual proof or stay unknown.
* Only **rev B** has source clauses. Rev A's source does not build, and the PCBs have no
  source, so their clause verdicts exist only for the sequence, which is re-instantiated
  by net name.
* Round 1's `Theorems.lean` was **not rewritten** onto clauses. The 63 theorems still
  check as before; `results/report.md` maps each to its clause, or says why there is none.
* The translator handles `voltage` / `current` / `resistance` on pins, numeric
  instance specs and `voltage` on nets and ports. Missing or mismatched
  selected-spec evidence stops extraction.

* The rev A **CoHDL source** was not verified. It does not build (see above), and it
  describes the pre-ECO board anyway.
* **T5** is a static bound model, not a transient model (no capacitor energy, no DPPM
  loop dynamics). Display, BLE-TX and flash currents are uncounted for lack of sourced
  figures.
* The **CO5300 power-on sequence** (spec §9.2) is an image and was not transcribed; T7-seq
  states an assumed order.
* **Pin ratings** cover the ICs on the IO_3V3 path only: BQ24073, RT6150B, TPS22918,
  SF32, display, NS4150B. The mic MP34DT05 (5 V abs max, behind U2) and the off-board
  encoder are not in the T3 scope.
* The **firmware extractor** is a structural parser of `src/board.rs`: cfg attributes,
  fields and statements. It is not a Rust front end. It handles this file's patterns, and
  determinism plus the three-pin diff against the README are the evidence.
* **Datasheet trust.** Contracts transcribe datasheets; they cannot prove silicon meets
  them.
