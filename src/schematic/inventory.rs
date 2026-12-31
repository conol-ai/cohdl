//! `cohdl inventory` (docs/inventory.md): every component and physical pin of
//! a design as JSON, for whoever draws or checks a schematic of it.
//!
//! A re-projection of the model `check-schematic` compares: designators,
//! values, nets and `nc` pins are read from [`design::project`], so the two
//! commands cannot disagree. Only pin names, roles and source paths are added.

use super::{design, PinRef, RefDes, SchematicError};
use crate::emit::json::json_str;
use crate::ir::DesignIr;
use crate::resolve::{short, World};
use std::collections::BTreeMap;
use std::fmt::Write as _;

/// Bumped only when an existing field changes meaning or goes away.
pub const SCHEMA_VERSION: u32 = 1;

/// `ir` must have been through `pipeline::prepare_build`. `unlocked` lists the
/// designators that design.lock does not hold yet.
pub fn render_json(
    world: &World,
    ir: &DesignIr,
    unlocked: &[String],
) -> Result<String, SchematicError> {
    let model = design::project(world, ir)?;
    let mut net_of: BTreeMap<&PinRef, &str> = BTreeMap::new();
    for net in &model.nets {
        net_of.extend(net.pins.iter().map(|pin| (pin, net.name.as_str())));
    }
    // `project` has already required a designator on every instance.
    let instances: BTreeMap<RefDes, _> = ir
        .instances
        .values()
        .filter_map(|inst| Some((RefDes(inst.designator.clone()?), inst)))
        .collect();

    let mut components = Vec::new();
    for (refdes, component) in &model.components {
        let inst = instances[refdes];
        let mut pins: BTreeMap<PinRef, _> = BTreeMap::new();
        for pin in world.devices[&inst.device].pins_for(inst.variant.as_deref()) {
            for number in &pin.numbers {
                pins.insert(PinRef::new(&refdes.0, &number.text), pin);
            }
        }
        let nc: Vec<String> = pins
            .keys()
            .filter(|pin| model.no_connects.contains(pin))
            .map(|pin| json_str(&pin.pin))
            .collect();
        let rows: Vec<String> = pins
            .iter()
            .map(|(at, pin)| {
                format!(
                    "        {{ \"number\": {}, \"name\": {}, \"role\": {}, \"net\": {}, \"nc\": {} }}",
                    json_str(&at.pin),
                    json_str(&pin.name.name),
                    json_str(pin.role_or_default().name()),
                    opt(net_of.get(at).copied()),
                    model.no_connects.contains(at),
                )
            })
            .collect();
        let attribute = |name: &str| opt(component.attributes.get(name).map(String::as_str));
        let mut out = String::from("    {\n");
        for (key, value) in [
            ("ref", json_str(&refdes.0)),
            ("path", json_str(&inst.path)),
            ("value", json_str(&component.value)),
            ("device", json_str(&inst.device)),
            ("device_name", json_str(short(&inst.device))),
            ("variant", opt(inst.variant.as_deref())),
            ("part", opt(inst.part.as_deref())),
            ("mpn", attribute("MPN")),
            ("mfr", attribute("MFR")),
            ("footprint", attribute("Footprint")),
            ("nc", format!("[{}]", nc.join(", "))),
        ] {
            let _ = writeln!(out, "      \"{key}\": {value},");
        }
        let _ = write!(out, "      \"pins\": {}\n    }}", list(&rows, "      "));
        components.push(out);
    }

    // By name, like the `.net` file.
    let mut nets: Vec<_> = model.nets.iter().collect();
    nets.sort_by(|a, b| (&a.name, &a.pins).cmp(&(&b.name, &b.pins)));
    let nets: Vec<String> = nets
        .iter()
        .map(|net| {
            let pins: Vec<String> = net
                .pins
                .iter()
                .map(|p| {
                    format!(
                        "{{ \"ref\": {}, \"pin\": {} }}",
                        json_str(&p.refdes.0),
                        json_str(&p.pin)
                    )
                })
                .collect();
            format!(
                "    {{ \"name\": {}, \"pins\": [{}] }}",
                json_str(&net.name),
                pins.join(", ")
            )
        })
        .collect();
    let unlocked: Vec<String> = unlocked.iter().map(|d| json_str(d)).collect();

    Ok(format!(
        "{{\n  \"schema_version\": {SCHEMA_VERSION},\n  \"design\": {},\n  \"unlocked_designators\": [{}],\n  \"components\": {},\n  \"nets\": {}\n}}\n",
        json_str(&ir.name),
        unlocked.join(", "),
        list(&components, "  "),
        list(&nets, "  "),
    ))
}

fn opt(value: Option<&str>) -> String {
    value.map_or_else(|| "null".to_string(), json_str)
}

/// A JSON array with one pre-indented row per line, closed at `indent`.
fn list(rows: &[String], indent: &str) -> String {
    if rows.is_empty() {
        return "[]".to_string();
    }
    format!("[\n{}\n{indent}]", rows.join(",\n"))
}
