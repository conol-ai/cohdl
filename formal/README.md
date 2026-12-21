# CoHDL × Lean 4 — formal-verification PoC

User requirements are written as theorems about a design. Devices and subdesigns are
written as contracts (`structure … : Prop`). The Lean 4 kernel checks both against facts
extracted from real compiler output.

The example is the OpenWalkieTalkie main board. Rev A (the r6 release) has known
hardware bugs and rev B fixes them, so the theorems should fail on A and pass on B. They
do, and the kernel also found three things the README tables do not say (see
[Findings beyond the brief](#findings-beyond-the-brief)).

Nothing outside `formal/` was changed. The compiler is used as a black box, and the
OpenWalkieTalkie checkout is only read.

## Run it

```sh
formal/check.sh                 # ≈ 4–8 min cold (builds cohdl v0.9.0 once, Lean ≈ 2.5 min)
OWT_REPO=/path/to/openwalkietalkie COHDL_BIN=/path/to/cohdl-0.9.0 formal/check.sh
```

`check.sh` does the following:
1. Builds CoHDL **v0.9.0** from this repository's tag, in a git worktree under
   `formal/tmp/`. That is the version rev B's README pins. The working tree is v0.10.0.
2. Runs every extractor **twice** into separate directories and `diff -r`s the results.
   Any byte difference fails the run.
3. Runs the token gate: no `sorry`, `admit`, `axiom`, `native_decide`, `implemented_by`,
   `extern`, `unsafe`, `opaque` or `debug.skipKernelTC` in Lean *code*. Comments and
   strings are stripped first.
4. Runs `lake build`, which kernel-checks every theorem.
5. Runs `#print axioms` on **every** theorem in `Theorems.lean`. Anything outside
   {`propext`, `Classical.choice`, `Quot.sound`} fails. This also rules out `sorryAx`,
   and it rules out `Lean.ofReduceBool`, which `native_decide` would introduce.
6. Writes `results/report.md`. Each verdict there comes from *which* theorem the kernel
   accepted (`T2_revB` vs `T2_revA_fails`). If a theorem is missing, the report fails;
   it cannot claim an unchecked result.

Requirements: `python3` (standard library only), `cargo`, `elan`/`lake` (toolchain
pinned in `lean/lean-toolchain`: Lean **4.37.1**, core only — **no Mathlib**), `git`.
`cohdl install` needs the registry the first time; it is cached in `~/.cohdl`
afterwards.

## Layout

```
formal/
  check.sh                         the pipeline above
  extract/extract.py               extractor (3 front ends, one deterministic emitter)
  extract/gate.py                  token gate, #print-axioms file + whitelist check
  extract/report.py                results/report.md from the axioms log
  lean/CohdlVerify/Sym.lean        identifier encoding
  lean/CohdlVerify/Design.lean     data model + computable netlist queries
  lean/CohdlVerify/Contracts/*.lean  device contracts (datasheet), Cell/Speaker (off-board),
                                   Power.lean = Power subdesign contract + design queries
  lean/CohdlVerify/PowerSeq.lean   T7 transition system and its generic proofs
  lean/Generated/{RevA,RevB,RevBPcb,FwHwA,FwHwB}.lean   extractor output (committed)
  lean/Theorems.lean               requirements, proofs, refutations, witnesses
  results/report.md                generated results table + #print axioms per theorem
```

## Architecture

```
 rev-b/source/main ──cohdl 0.9.0 build──► .net + BOM ─┐
                   └─cohdl docs ─────────► pin tables ─┤
 rev-a r6 main-45deg.kicad_pcb + bom.csv ──────────────┼─► extract.py ─► Generated/*.lean ─┐
 rev-b main-revb.kicad_pcb + bom.csv (cross-check) ────┤                                   │
 openwalkietalkie src/board.rs (cfg hw-a / hw-a+hw-b) ─┘                                   ▼
                                Contracts/*.lean (datasheets, hand-written) ─► Theorems.lean ─► kernel
```

* **`Design`** (`Design.lean`) is the flat, post-expansion netlist that `cohdl build`
  emits: parts (ref, value string, the value parsed to an exact `Rat` with its unit, MPN,
  device, fitted/DNP, device pin table) and nets (name, (ref, pad) nodes). Every fact
  about the *board* comes from here.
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

* `decide +kernel` evaluates the computable queries in the kernel. Unlike
  `native_decide`, it trusts no compiler, and its only axioms are the standard three.
  They enter through the decidability instances of core `Rat`. Plain `decide` gets
  stuck on `Rat` arithmetic, and `norm_num`/`linarith` would need Mathlib, which was
  deliberately left out (see Decisions).
* Ordinary tactic proofs handle the contract-quantified statements (T1-robust, T5) and
  the transition-system induction (T7).

## Trust boundary

The kernel checks the step from *(generated design + contracts)* to *theorem*. The rest
is trusted, and listed here so it can be reviewed:

| Trusted | Why / mitigation |
|---|---|
| Lean 4.37.1 kernel | the root of trust |
| `cohdl` 0.9.0 (`build`, `docs`) | produces the rev B netlist and pin tables. Rev B's own parity check shows source = released PCB, and `RevBPcb` independently re-proves every rev B result from the released KiCad board |
| `extract.py` | small, stdlib-only, deterministic (gated). Symbol tables are kernel-checked; `S_*` sanity theorems catch structural extraction errors |
| Datasheet transcription in `Contracts/` | every constant cites its page/table; the PDFs were read with `pdftotext` (local copies in the OWT repo, TI/Richtek/Nsiway downloads) |
| `bindings` table in `Theorems.lean` (firmware role → net) | human glue; derived from `src/board.rs` constructor signatures and its doc table |
| `controlNets`, `rails` lists | the requirement's scope, stated explicitly |
| Off-board facts (`Cell.lean`) | pack capacity and NTC, speaker impedance — cited to the READMEs/source |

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
| T1-robust | same, ∀ datasheet-admissible part (K_ISET ≤ 975) | ✗ | **✗** | contract-quantified | B: 975/3600 = **270.8 mA**; R_ISET ≥ 3.9 kΩ would pass |
| T2 | 7 control nets each have a pull | ✗ | ✓ | `decide +kernel` | A: TOUCH_RESET = {U3.3 TP_RST, U5.56 PA44}, no resistor. B: R45 100 k → GND |
| T3 | worst-case IO_3V3 ≤ abs-max of every IC pad it reaches | ✓ | ✓ | `decide +kernel` ℚ | typ 3.278 V, worst 3.367 V ≤ 3.6 V (SF32 GPIO, tightest) |
| T4 | battery connector carries 10 k NTC → TS | ✗ | ✓ | structure + ℚ | A: TS → J4 wire pads (J3.2 = GND), 100 k NTC → V_TS ≥ **7.2 V** > V_COLD 2.0 V |
| T5 | no undervoltage, 3 sources × 2 speaker states | ✗ | ✗ | contract-quantified refutation | both: USB only + max volume, demand ≥ **775.8 mA** > 500 mA |
| T6 | board pin map = firmware pin map | ✓ (hw-a) / ✗ (hw-b) | ✓ (hw-b) / ✗ (hw-a) | `decide +kernel` | hw-b on A: AMP_ENABLE is PA20 there, CAL sits on PA01 |
| T7 | power/reset invariant on all reachable states | ✗ | ✓ | induction | A: [cell in, IO reg up] → MCU off, TOUCH_RESET **floats** |
| S, P | sanity; Power subdesign contract | ✓ | ✓ | `decide +kernel` | |

Every rev B row is also proved on the released rev B PCB (`*_revBPcb`).

### Findings beyond the brief

1. **T1 holds only for a typical part.** The BQ24073 datasheet guarantees K_ISET
   between 797 and 975 A·Ω. At the top of that range, rev B charges at 270.8 mA,
   which is 0.54 C, 8 % over the 0.5 C limit. If 0.5 C is a hard cell limit, R37 needs to be ≥ 3.9 kΩ
   (`T1robust_of_bound`). Also, `docs/hardware-design-constraints.md` HW-006 records the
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
