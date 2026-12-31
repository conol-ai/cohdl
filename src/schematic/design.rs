//! The CoHDL side: project a prepared design onto the neutral model.

use super::{Component, Net, PinRef, RefDes, SchematicError, SchematicNetlist};
use crate::emit::kicad;
use crate::ir::DesignIr;
use crate::resolve::World;
use std::collections::{BTreeMap, BTreeSet};

/// `ir` must have been through `pipeline::prepare_build`, so designators and
/// parts are the ones a build would emit. Physical pins come from the `.net`
/// emitter's own projection, so the two cannot disagree.
pub fn project(world: &World, ir: &DesignIr) -> Result<SchematicNetlist, SchematicError> {
    let mut components = BTreeMap::new();
    for inst in ir.instances.values() {
        let refdes = inst.designator.as_deref().ok_or_else(|| {
            SchematicError::new(format!("instance `{}` has no designator", inst.path))
        })?;
        let mut attributes = BTreeMap::new();
        attributes.insert(
            "Device".to_string(),
            crate::resolve::short(&inst.device).to_string(),
        );
        if let Some(part) = inst.part.as_ref().and_then(|p| world.parts.get(p)) {
            for (key, name) in [("mpn", "MPN"), ("mfr", "MFR")] {
                if let Some(field) = part.primary.field(key) {
                    attributes.insert(name.to_string(), field.value.clone());
                }
            }
            if let Some(footprint) = &part.primary.footprint {
                attributes.insert("Footprint".to_string(), footprint.name.clone());
            }
        }
        attributes.retain(|_, value| !value.is_empty());
        let value = kicad::principal_value(world, inst);
        let mpn_as_value = attributes
            .get("MPN")
            .filter(|_| value == crate::resolve::short(&inst.device))
            .cloned();
        let pins = world.devices[&inst.device]
            .pins_for(inst.variant.as_deref())
            .iter()
            .flat_map(|p| p.numbers.iter().map(|n| n.text.clone()))
            .collect();
        components.insert(
            RefDes(refdes.to_string()),
            Component {
                value,
                mpn_as_value,
                attributes,
                pins,
            },
        );
    }

    let endpoints = |members: &BTreeSet<(String, String)>| -> BTreeSet<PinRef> {
        kicad::physical_pins(world, ir, members)
            .iter()
            .map(|(refdes, pin)| PinRef::new(refdes, pin))
            .collect()
    };
    let nets = ir
        .nets
        .iter()
        .map(|net| Net {
            name: net.name.clone(),
            pins: endpoints(&net.members),
        })
        .collect();
    SchematicNetlist::assemble(components, nets, endpoints(&ir.nc_pins), Vec::new())
}
