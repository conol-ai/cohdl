//! RFC-004: the residual DRC engine — exactly four rules, never more.
//!
//! Every rule here is genuinely emergent from the whole connectivity graph.
//! A fifth "structural" rule request is a signal to re-run the type-system-
//! first test (RFC-004, Tooling & operations), not to add it here.
//!
//! | Code | Rule               | Severity |
//! |------|--------------------|----------|
//! | D001 | voltage-exceed     | error    |
//! | D002 | polarity-mismatch  | error    |
//! | D003 | single-driver      | warning  |
//! | D004 | multi-driver       | error    |

use crate::ast::PinRole;
use crate::diag::{Diagnostic, Diagnostics};
use crate::ir::{DesignIr, IrInstance};
use crate::resolve::{short, World};
use crate::units::UnitType;

pub fn run_drc(world: &World, ir: &DesignIr, diags: &mut Diagnostics) {
    for net in &ir.nets {
        // ---- D001 voltage-exceed: an instance's `voltage_rating` spec is
        // less than the voltage annotated on the net it's connected to.
        // RFC-001 comparison discipline: compare only Voltage against Voltage
        // (the annotation is grammar-guaranteed Voltage; the spec field is
        // checked here so a non-Voltage `voltage_rating` is never compared
        // across unit types).
        if let Some(net_v) = &net.voltage {
            for (path, _pin) in &net.members {
                let inst = &ir.instances[path];
                if let Some(rating) = inst.specs.get("voltage_rating") {
                    if rating.unit == UnitType::Voltage
                        && net_v.unit == UnitType::Voltage
                        && rating.femto < net_v.femto
                    {
                        diags.push(
                            Diagnostic::error(
                                "D001",
                                inst.span,
                                format!(
                                    "voltage-exceed: `{}` is rated `{}`, but net `{}` is annotated `{}`",
                                    path, rating.text, net.name, net_v.text
                                ),
                            )
                            .with_help(format!(
                                "use a part rated for at least {}, or correct the net annotation",
                                net_v.text
                            )),
                        );
                    }
                }
            }
        }

        // ---- D002 polarity-mismatch: only an explicit [gnd] counts.
        if net.is_gnd {
            for (path, pin) in &net.members {
                if let Some(diag) = polarity_mismatch(world, &ir.instances[path], pin, &net.name) {
                    diags.push(diag);
                }
            }
        }

        // ---- D003 single-driver: a net whose only connected pin is a
        // driver-role pin (`output`/`power_out`) — the driver drives nothing,
        // likely unfinished wiring. Role-aware per RFC-004 (W003: "a net has
        // exactly one output-type (driver) pin connected") and RFC-008
        // ("D003/D004 … classify output/power_out as driver roles"); a lone
        // passive/input pin is not flagged (pin obligations are RFC-002's job).
        if net.members.len() == 1 {
            let (path, pin) = net.members.iter().next().unwrap();
            let role = pin_role(world, ir, path, pin);
            if role.is_driver() {
                diags.push(Diagnostic::warning(
                    "D003",
                    net.span,
                    format!(
                        "single-driver: net `{}` has only one connected pin (`{}.{}`, role `{}`) — the driver drives nothing; likely unfinished wiring",
                        net.name,
                        path,
                        pin,
                        role.name()
                    ),
                ));
            }
        }

        // ---- D004 multi-driver: two or more driver-type pins on one net.
        let drivers: Vec<String> = net
            .members
            .iter()
            .filter(|(path, pin)| pin_role(world, ir, path, pin).is_driver())
            .map(|(path, pin)| format!("`{}.{}`", path, pin))
            .collect();
        if drivers.len() >= 2 {
            diags.push(
                Diagnostic::error(
                    "D004",
                    net.span,
                    format!(
                        "multi-driver: net `{}` has {} driver-type pins: {}",
                        net.name,
                        drivers.len(),
                        drivers.join(", ")
                    ),
                )
                .with_help(
                    "driver-type pins are `output`/`power_out` — at most one may drive a net",
                ),
            );
        }
    }
}

// Keep one diagnostic per grounded pin. A same-named project trait must
// never hide a different Polarized impl, even when one is reverse-biased.
fn polarity_mismatch(world: &World, inst: &IrInstance, pin: &str, net: &str) -> Option<Diagnostic> {
    let path = &inst.path;
    let mut first = None;
    let mut mappings = 0;
    for polarized in inst.impl_traits.iter().filter(|t| short(t) == "Polarized") {
        let Some(roles) = world
            .resolved_impls
            .get(&(polarized.clone(), inst.device.clone()))
        else {
            continue;
        };
        let Some(anode) = roles.pin_map.get("Anode") else {
            continue;
        };
        mappings += 1;
        let cathode = roles.pin_map.get("Cathode");
        // Both bias directions reject this grounded pin, but neither can
        // suggest a wiring change until the two roles are distinguished.
        if pin == anode && cathode == Some(anode) {
            return Some(
                Diagnostic::error(
                    "D002",
                    inst.span,
                    format!(
                        "polarity-mismatch: in `impl {polarized} for {}`, Anode and Cathode both map to pin `{path}.{pin}` on GND-annotated net `{net}`",
                        inst.device
                    ),
                )
                .with_help("check the role mapping against the device pin table"),
            );
        }
        // Defer ordinary mismatches so a later shared pin takes priority.
        if first.is_none() {
            let marker = match cathode.zip(reverse_marker(world, inst, polarized)) {
                Some((cathode, marker)) if pin == cathode => Some(marker),
                // A partial namesake without Cathode keeps its Anode check.
                None if pin == anode => None,
                _ => continue,
            };
            first = Some((polarized, anode, cathode, marker));
        }
    }

    let (polarized, anode, cathode, marker) = first?;
    let message = if let Some(marker) = marker {
        format!(
            "polarity-mismatch: cathode pin `{path}.{pin}` (device `{}` implements `{marker}: {polarized}`) is connected to GND-annotated net `{net}`",
            inst.device
        )
    } else {
        let (device, name) = if mappings > 1 {
            (inst.device.as_str(), polarized.as_str())
        } else {
            (short(&inst.device), "Polarized")
        };
        format!(
            "polarity-mismatch: anode pin `{path}.{pin}` (device `{device}` implements `{name}`) is connected to GND-annotated net `{net}`"
        )
    };
    // Even a passing impl may reject the pin another impl would suggest.
    let help = if mappings > 1 {
        "check the role mappings and bias of each Polarized impl against the device pin table"
            .into()
    } else if marker.is_some() {
        format!(
            "for a reverse-biased positive-rail shunt, connect anode `{path}.{anode}` to ground and cathode `{path}.{pin}` to the positive rail"
        )
    } else if let Some(cathode) = cathode {
        format!("for forward bias under `{polarized}`, connect cathode `{path}.{cathode}` toward ground")
    } else {
        format!("for forward bias under `{polarized}`, keep anode `{path}.{anode}` off ground")
    };
    Some(Diagnostic::error("D002", inst.span, message).with_help(help))
}

// The marker may be imported. Only an explicit impl in the device's own
// package can change D002 for its sole, fully qualified direct parent.
fn reverse_marker<'a>(world: &World, inst: &'a IrInstance, polarized: &str) -> Option<&'a str> {
    inst.impl_traits.iter().find_map(|name| {
        if short(name) != "ReverseBiased" {
            return None;
        }
        let marker = world.traits.get(name)?;
        let [parent] = marker.super_traits.as_slice() else {
            return None;
        };
        let key = (name.clone(), inst.device.clone());
        let implementation = world.impls.get(*world.impl_index.get(&key)?)?;
        let device = world.devices.get(&inst.device)?;
        let owner = world.source_package(device.name.span.file)?;
        (marker.pins.is_empty()
            && marker.specs.is_empty()
            && marker.designator_prefix.is_none()
            && parent.name == polarized
            && world.resolved_impls.contains_key(&key)
            && world.source_package(implementation.span.file) == Some(owner))
        .then_some(name.as_str())
    })
}

fn pin_role(world: &World, ir: &DesignIr, path: &str, pin: &str) -> PinRole {
    let inst = &ir.instances[path];
    world.devices[&inst.device]
        .pins_for(inst.variant.as_deref())
        .iter()
        .find(|p| p.name.name == pin)
        .map(|p| p.role_or_default())
        .unwrap_or(PinRole::Passive)
}
