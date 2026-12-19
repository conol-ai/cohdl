//! Codegen: KiCad `.net` netlist + BOM CSV + layout.json + IPC-2581 (Layer 3).
//!
//! Emitters are byte-stable: same IR → same bytes. Every ordering is an
//! explicit sort; nothing iterates a hash map.

pub mod bom;
pub mod cpl;
pub mod docsjson;
pub mod easyeda;
pub mod geom;
pub mod ipc2581;
pub mod json;
pub(crate) mod keepout;
pub mod kicad;
pub mod kicad_mod;
pub mod kicad_pcb;
pub mod layout;
pub mod models;
pub mod quilter;
pub mod silk;
pub mod supplier_bom;
pub mod supplier_map;

use crate::diag::{Diagnostic, Diagnostics};
use crate::ir::DesignIr;
use crate::resolve::World;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PhysicalExportError(String);

impl std::fmt::Display for PhysicalExportError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for PhysicalExportError {}

/// Includes alternates, since the footprint library otherwise exposes
/// them separately from the board's selected parts.
pub fn has_plated_elbows(world: &World, ir: &DesignIr) -> bool {
    kicad_mod::used_footprints(world, ir).iter().any(|name| {
        world
            .footprints
            .get(*name)
            .is_some_and(|f| !f.plated_elbows.is_empty())
    })
}

pub fn validate_kicad_routes(world: &World, ir: &DesignIr) -> Result<(), PhysicalExportError> {
    if has_plated_elbows(world, ir) {
        return Err(PhysicalExportError("KiCad cannot represent a single plated_elbow drill path. Use `--emit ipc2581` for continuous cavity outlines, `--emit kicad_review` for inspection only, or `--logical-only`".into()));
    }
    Ok(())
}

pub fn validate_physical_export(world: &World, ir: &DesignIr) -> Result<(), PhysicalExportError> {
    for inst in ir.instances.values() {
        let Some(part) = inst.part.as_ref().and_then(|p| world.parts.get(p)) else {
            continue;
        };
        for entry in std::iter::once(&part.primary).chain(part.alts.iter()) {
            let Some(fp) = entry
                .footprint
                .as_ref()
                .and_then(|f| world.footprints.get(&f.name))
            else {
                continue;
            };
            crate::board_fit::validate_instance(fp, inst, &ir.layout)
                .map_err(PhysicalExportError)?;
            if let Some(hole) = fp
                .mount_holes
                .iter()
                .find(|h| h.plating == crate::ast::MountHolePlating::SourceUnspecified)
            {
                return Err(PhysicalExportError(format!("cannot physically export footprint `{}`: mount_hole `{}` has source-unspecified hole plating; use `build --logical-only` and retain the unknown source fact", fp.name.name, hole.number.text)));
            }
            for k in &fp.keepouts {
                keepout::validate(&k.region).map_err(|cause| {
                    PhysicalExportError(format!(
                        "cannot export {} in footprint `{}`: {cause}",
                        k.kind.keyword(),
                        fp.name.name
                    ))
                })?;
            }
            for place in &fp.pads {
                let Some(pad) = world.pads.get(&place.pad.name) else {
                    continue;
                };
                crate::polygon::validate(pad).map_err(|cause| {
                    PhysicalExportError(format!(
                        "cannot export pad `{}` in footprint `{}`: {}",
                        pad.name.name, fp.name.name, cause
                    ))
                })?;
            }
        }
    }
    Ok(())
}

/// Bind every instance to a part (provisional-syntax.md §2). Instances typed
/// by a part name are already bound; the rest bind by exact match on
/// (device, resolved spec values). No match → E801 (the BOM must not lie).
/// Ambiguous matches pick the lexicographically-smallest part name and push a
/// note (surfaced in the build output, per provisional §2).
pub fn bind_parts(
    world: &World,
    ir: &mut DesignIr,
    diags: &mut Diagnostics,
    notes: &mut Vec<String>,
) {
    // (device, variant, sorted spec values) → part names, smallest first.
    let matches_for_instance =
        |device: &str,
         variant: Option<&str>,
         specs: &std::collections::BTreeMap<String, crate::units::UnitValue>|
         -> Vec<String> {
            let mut found = Vec::new();
            for (name, part) in &world.parts {
                if part.device.name.name != device {
                    continue;
                }
                let Some(dev) = world.devices.get(device) else {
                    continue;
                };
                let part_args = crate::check::generics::resolve_generic_args(
                    world,
                    "part",
                    &dev.generics,
                    &part.device.generic_args,
                    &Default::default(),
                    part.device.span,
                    &mut Diagnostics::new(),
                );
                // The exact match includes the RFC-008 variant.
                let part_variant = part.device.variant.as_ref().map(|v| v.name.as_str());
                if part_variant != variant {
                    continue;
                }
                // Compute the part's resolved spec values the same way
                // instances do (variant-merged, RFC-008).
                let mut part_specs = std::collections::BTreeMap::new();
                for field in dev.spec_fields_for(part_variant) {
                    match &field.value {
                        crate::ast::SpecValue::Lit(v, _) => {
                            part_specs.insert(field.name.name.clone(), v.femto);
                        }
                        crate::ast::SpecValue::GenericRef(r) => {
                            if let Some(crate::check::generics::GenericValue::Unit(v)) =
                                part_args.get(&r.name)
                            {
                                part_specs.insert(field.name.name.clone(), v.femto);
                            }
                        }
                    }
                }
                let inst_specs: std::collections::BTreeMap<String, i128> =
                    specs.iter().map(|(k, v)| (k.clone(), v.femto)).collect();
                if part_specs == inst_specs {
                    found.push(name.clone());
                }
            }
            // "Lexicographically-smallest part name" compares the SHORT
            // name (pre-RFC-016 order — a part moved between modules must
            // not change which MPN is bought), fq path as tiebreaker.
            found.sort_by(|a, b| {
                (crate::resolve::short(a), a.as_str()).cmp(&(crate::resolve::short(b), b.as_str()))
            });
            found
        };

    let paths: Vec<String> = ir.instances.keys().cloned().collect();
    for path in paths {
        let inst = &ir.instances[&path];
        if inst.part.is_some() {
            continue;
        }
        let candidates = matches_for_instance(&inst.device, inst.variant.as_deref(), &inst.specs);
        let inst = ir.instances.get_mut(&path).unwrap();
        match candidates.first() {
            Some(part) => {
                if candidates.len() > 1 {
                    notes.push(format!(
                        "`{}` matches {} parts ({}); bound to the lexicographically-smallest, `{}`",
                        path,
                        candidates.len(),
                        candidates
                            .iter()
                            .map(|c| crate::resolve::short(c))
                            .collect::<Vec<_>>()
                            .join(", "),
                        crate::resolve::short(part)
                    ));
                }
                inst.part = Some(part.clone());
            }
            None => {
                diags.push(
                    Diagnostic::error(
                        "E801",
                        inst.span,
                        format!(
                            "`{}` (device `{}`) has no part binding — the netlist/BOM would lie about what to buy",
                            path, inst.device
                        ),
                    )
                    .with_help(format!(
                        "declare a `part SomeName: {}<…>` whose spec values match this instance exactly, or instantiate an existing part by name",
                        inst.device
                    )),
                );
            }
        }
    }
}

/// Natural designator sort key: `C2` before `C10`, `C9` before `U1`.
pub(crate) fn designator_sort_key(d: &str) -> (String, u64) {
    let prefix_len = d.chars().take_while(|c| c.is_ascii_uppercase()).count();
    let num = d[prefix_len..].parse().unwrap_or(0);
    (d[..prefix_len].to_string(), num)
}
