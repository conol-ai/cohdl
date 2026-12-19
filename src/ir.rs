//! Post-expansion design IR — the "connects" rung of the verdict ladder.
//!
//! Everything downstream (designators, residual DRC, emitters) consumes this.
//! All collections are ordered (BTree/sorted Vec) so output is byte-stable.

use crate::span::Span;
use crate::units::UnitValue;
use std::collections::{BTreeMap, BTreeSet};

/// A fully-expanded, monomorphized design.
#[derive(Debug)]
pub struct DesignIr {
    pub name: String,
    /// Keyed by hierarchical path (`Board::__fn0_power_rail::c`).
    pub instances: BTreeMap<String, IrInstance>,
    /// RFC-032 logical hierarchy, separate from manufacturing instances/nets.
    /// Tooling consumes these boundaries; emitters still consume real parts.
    pub subdesigns: BTreeMap<String, IrSubdesign>,
    /// Merged electrical nets, sorted by emitted name.
    pub nets: Vec<IrNet>,
    /// Pins explicitly marked not-connected: (instance path, logical pin).
    pub nc_pins: BTreeSet<(String, String)>,
    /// RFC-013 layout constraints, resolved to IR net names. Rides into the
    /// separate `layout.json` artifact — never the `.net`/BOM connectivity data.
    pub layout: LayoutIr,
}

#[derive(Debug)]
pub struct IrSubdesign {
    pub definition: String,
    /// Parent subdesign path, or None for a design-level use site.
    pub parent: Option<String>,
    pub span: Span,
    pub ports: BTreeMap<String, IrSubdesignPort>,
    /// Authored defaults in this use site's own coordinate frame, including
    /// reachable nested layouts. Tooling only: never board placements, and
    /// unaffected by placements/overrides outside this subdesign.
    pub local_placements: Vec<LayoutPlacement>,
}

#[derive(Debug)]
pub struct IrSubdesignPort {
    pub obligation: crate::ast::Obligation,
    /// Final merged net identity, including classes containing only ports.
    /// Such classes have no manufacturing net in `DesignIr::nets`.
    pub net: Option<String>,
    /// The same outside-the-boundary predicate used for E1302. An internal
    /// connection alone does not satisfy a required use-site port.
    pub connected: bool,
}

/// Resolved layout constraints (RFC-013). Net references are IR net names.
/// Emission order is source/collection order — deterministic per source.
#[derive(Debug, Default)]
pub struct LayoutIr {
    pub net_classes: Vec<LayoutNetClass>,
    pub diff_pairs: Vec<LayoutDiffPair>,
    pub length_matches: Vec<LayoutLengthMatch>,
    /// The rectangular board perimeter (pragmatic extension beyond RFC-013 —
    /// see `ast::BoardOutline`). Projects into the IPC-2581 `Step/Profile`
    /// (RFC-015, the Quilter handoff) and into `layout.json`.
    pub board_outline: Option<BoardOutlineIr>,
    /// No entry preserves the legacy 1.6 mm stack and the old layout JSON.
    pub board_thickness: Option<BoardThickness>,
    /// Locked component placements (`place <inst> at (x, y)`), resolved to IR
    /// instance paths. A placement tool treats these as pre-placed.
    pub placements: Vec<LayoutPlacement>,
    /// RFC-027 Quilter physics-constraint facts, validated at expansion.
    pub grounds: Vec<QuilterGround>,
    pub high_currents: Vec<QuilterHighCurrent>,
    pub impedances: Vec<QuilterImpedance>,
    pub bypasses: Vec<QuilterBypass>,
    pub crystals: Vec<QuilterCrystal>,
    pub converters: Vec<QuilterConverter>,
    /// Instance paths of `#[bga_fanout]` components.
    pub bga_fanouts: Vec<String>,
}

/// RFC-027 `#[ground(...)]` — one net's ground classification.
#[derive(Debug, Clone)]
pub struct QuilterGround {
    pub net: String,
    pub primary: bool,
    pub region_pour: bool,
}

/// RFC-027 `#[high_current(...)]`.
#[derive(Debug, Clone)]
pub struct QuilterHighCurrent {
    pub net: String,
    pub current: UnitValue,
    pub power_pour: bool,
}

/// RFC-027 `#[impedance(...)]`.
#[derive(Debug, Clone)]
pub struct QuilterImpedance {
    pub net: String,
    pub impedance: UnitValue,
    pub frequency: UnitValue,
}

/// RFC-027 `#[bypass(...)]` — the capacitor's path, its target, and the
/// target pin's PAD numbers (a multi-pad pin flattens to one CSV row per pad).
#[derive(Debug, Clone)]
pub struct QuilterBypass {
    pub cap_path: String,
    pub target_path: String,
    pub pads: Vec<String>,
    pub capacitance: UnitValue,
}

/// RFC-027 `#[crystal_oscillator(...)]` — pad numbers of the two parent pins.
#[derive(Debug, Clone)]
pub struct QuilterCrystal {
    pub crystal_path: String,
    pub parent_path: String,
    pub pad1: String,
    pub pad2: String,
}

/// RFC-027 `#[switching_converter(...)]`.
#[derive(Debug, Clone)]
pub struct QuilterConverter {
    pub conv_path: String,
    pub inductor_path: String,
    pub input_cap_path: Option<String>,
    pub output_cap_path: Option<String>,
}

impl LayoutIr {
    pub fn is_empty(&self) -> bool {
        self.net_classes.is_empty()
            && self.diff_pairs.is_empty()
            && self.length_matches.is_empty()
            && self.board_outline.is_none()
            && self.board_thickness.is_none()
            && self.placements.is_empty()
    }
}

/// Finished thickness in femto-mm. The two copper and mask layers are
/// fixed in the existing two-layer handoff. Only the core changes.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BoardThickness(i128);

impl BoardThickness {
    pub(crate) const MASK: i128 = 10_000_000_000_000;
    pub(crate) const COPPER: i128 = 35_000_000_000_000;
    const FIXED: i128 = 2 * (Self::MASK + Self::COPPER);

    pub(crate) fn checked(v: &UnitValue) -> Result<Self, &'static str> {
        const NM: i128 = 1_000_000_000;
        if v.unit != crate::units::UnitType::Length {
            return Err("expected a Length in mm");
        }
        if v.femto <= Self::FIXED {
            return Err("must exceed 0.09mm to leave a positive core between the copper and solder mask layers");
        }
        if v.femto > i128::from(i32::MAX) * NM || v.femto % NM != 0 {
            return Err(
                "must be representable in whole nanometres in KiCad (at most 2147.483647mm)",
            );
        }
        Ok(Self(v.femto))
    }

    pub fn femto(self) -> i128 {
        self.0
    }

    pub fn core_femto(self) -> i128 {
        self.0 - Self::FIXED
    }
}

impl Default for BoardThickness {
    fn default() -> Self {
        Self(1_600_000_000_000_000)
    }
}

/// A board outline (RFC-020): the referenced DXF `path` (validated as a
/// project-relative string at assembly, E1006) and the geometry extracted from
/// it at `cohdl build`. `geom` is `None` until the build step resolves the file
/// (`cohdl check` never reads the DXF); the emitters use it when present.
#[derive(Debug)]
pub struct BoardOutlineIr {
    pub path: String,
    pub span: crate::span::Span,
    pub geom: Option<crate::dxf::Outline>,
}

/// A locked placement: the IR instance path, its fixed origin (`Length` values
/// in geometry range), and a closed-set rotation {0,90,180,270} — all checked
/// at assembly (E1007).
#[derive(Debug)]
pub struct LayoutPlacement {
    pub path: String,
    pub at: (UnitValue, UnitValue),
    pub rotate: u16,
    /// RFC-026: which outer face the component sits on.
    pub side: crate::ast::PlacementSide,
}

#[derive(Debug)]
pub struct LayoutNetClass {
    pub name: String,
    pub nets: Vec<String>,
}

#[derive(Debug)]
pub struct LayoutDiffPair {
    /// (positive, negative) — pair order is significant, preserved as written.
    pub p: String,
    pub n: String,
    /// RFC-027: the optional physics bracket's fields (None = unannotated,
    /// RFC-013's original form).
    pub differential_impedance: Option<UnitValue>,
    pub single_ended_impedance: Option<UnitValue>,
    pub frequency: Option<UnitValue>,
}

#[derive(Debug)]
pub struct LayoutLengthMatch {
    pub nets: Vec<String>,
    /// Opaque pass-through tolerance (never enforced by CoHDL).
    pub tolerance: Option<String>,
}

#[derive(Debug)]
pub struct IrInstance {
    /// `Board::__fn0_power_rail::c` — RFC-006 call-chain naming.
    pub path: String,
    pub device: String,
    /// RFC-008: the selected package/footprint variant (None for devices
    /// without `variants {}`). Determines the instance's pin layout and
    /// merged spec set.
    pub variant: Option<String>,
    /// Fully-concrete spec values after substitution.
    pub specs: BTreeMap<String, UnitValue>,
    /// Part binding (by-name at expansion; by-exact-match filled at build).
    pub part: Option<String>,
    pub designator_override: Option<(String, Span)>,
    /// Assigned by the allocator (RFC-005) during `build`.
    pub designator: Option<String>,
    /// RFC-013 opaque `#[placement_hint("...")]` — layout metadata for the
    /// separate `layout.json`; never influences designators or the netlist.
    pub placement_hint: Option<String>,
    /// Traits the device implements (checked impls) — used by DRC D002 and
    /// the designator-prefix rule.
    pub impl_traits: BTreeSet<String>,
    /// The source span of the `inst` statement that produced this instance
    /// (survives fn expansion — diagnostics stay precise).
    pub span: Span,
}

#[derive(Debug)]
pub struct IrNet {
    /// Emitted name (provisional §5's deterministic naming rule).
    pub name: String,
    pub voltage: Option<UnitValue>,
    pub is_gnd: bool,
    /// (instance path, logical pin name), deduplicated and sorted.
    pub members: BTreeSet<(String, String)>,
    /// Span of the first (in source order) contributing declaration.
    pub span: Span,
}
