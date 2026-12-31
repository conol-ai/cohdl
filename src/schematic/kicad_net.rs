//! KiCad netlist S-expressions (`.net`, export version D or E): the output of
//! `kicad-cli sch export netlist` and of `cohdl build`.

use super::sexpr;
use super::{Component, Net, PinRef, RefDes, SchematicError, SchematicFormat, SchematicNetlist};
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

pub struct KicadNet;

impl SchematicFormat for KicadNet {
    fn id(&self) -> &'static str {
        "kicad-net"
    }

    fn description(&self) -> &'static str {
        "KiCad netlist, S-expression version D or E"
    }

    fn extensions(&self) -> &'static [&'static str] {
        &["net"]
    }

    fn read(&self, path: &Path) -> Result<SchematicNetlist, SchematicError> {
        parse(&super::read_text(path)?)
    }
}

pub fn parse(text: &str) -> Result<SchematicNetlist, SchematicError> {
    let root = sexpr::parse(text)?;
    if root.head() != "export" {
        return Err(root.error("not a KiCad netlist: expected `(export …)`"));
    }
    let version = root.need("version")?;
    if !matches!(version, "D" | "E") {
        return Err(root.error(format!(
            "unsupported netlist version `{version}` (supported: D, E)"
        )));
    }
    let section = |head: &'static str| {
        root.child(head)
            .ok_or_else(|| root.error(format!("the netlist has no `({head} …)` section")))
    };

    let library = library_pins(&root)?;
    let mut components = BTreeMap::new();
    for comp in section("components")?.children("comp") {
        let refdes = comp.need("ref")?;
        super::kicad_sch::check_annotated(refdes).map_err(|e| comp.error(e))?;
        let mut attributes = BTreeMap::new();
        for field in comp.children("fields").flat_map(|f| f.children("field")) {
            if let (Some(name), Some(value)) = (field.text("name"), field.arg(1)) {
                attributes.insert(name.to_string(), value.to_string());
            }
        }
        if let Some(footprint) = comp.text("footprint") {
            attributes.insert("Footprint".to_string(), footprint.to_string());
        }
        attributes.retain(|_, value| !value.is_empty());
        let component = Component {
            value: comp.text("value").unwrap_or("").to_string(),
            attributes,
            mpn_as_value: None,
            pins: comp
                .child("libsource")
                .and_then(|source| library.get(&library_key(source)))
                .cloned()
                .unwrap_or_default(),
        };
        if components
            .insert(RefDes(refdes.to_string()), component)
            .is_some()
        {
            return Err(comp.error(format!("reference `{refdes}` is listed twice")));
        }
    }

    let mut nets = Vec::new();
    let mut no_connects = BTreeSet::new();
    let mut unconnectable = BTreeSet::new();
    for net in section("nets")?.children("net") {
        let mut pins = BTreeSet::new();
        for node in net.children("node") {
            let pin = PinRef::new(node.need("ref")?, node.need("pin")?);
            if !components.contains_key(&pin.refdes) {
                return Err(node.error(format!(
                    "net node {pin} names a component that is not in `(components …)`"
                )));
            }
            // `<type>+no_connect` is a marker; a bare `no_connect` is the
            // pin's own type, which KiCad writes the same with or without one.
            let mut kind = node.text("pintype").unwrap_or("").split('+');
            if kind.next() == Some("no_connect") {
                unconnectable.insert(pin.clone());
            }
            if kind.any(|part| part == "no_connect") {
                no_connects.insert(pin.clone());
            }
            pins.insert(pin);
        }
        nets.push(Net {
            name: net.need("name")?.to_string(),
            pins,
        });
    }
    // A pin on a net but not in the symbol's list means that the list belongs
    // to some other symbol: then claim no pin list rather than a wrong one.
    for pin in nets.iter().flat_map(|net| &net.pins) {
        if let Some(component) = components.get_mut(&pin.refdes) {
            if !component.pins.contains(&pin.pin) {
                component.pins.clear();
            }
        }
    }
    let mut netlist = SchematicNetlist::assemble(components, nets, no_connects, Vec::new())?;
    netlist.unconnectable = unconnectable;
    Ok(netlist)
}

/// A symbol's `(lib, part)`, the key KiCad joins components to `libparts` on.
fn library_key(node: &sexpr::Node) -> (String, String) {
    let text = |head| node.text(head).unwrap_or("").to_string();
    (text("lib"), text("part"))
}

/// The pin numbers of each symbol in `(libparts …)`. KiCad lists every pin of
/// every unit there; `cohdl build` writes no such section. A key listed twice
/// with different pins identifies no symbol and is left out.
fn library_pins(
    root: &sexpr::Node,
) -> Result<BTreeMap<(String, String), BTreeSet<String>>, SchematicError> {
    let mut library: BTreeMap<_, BTreeSet<String>> = BTreeMap::new();
    let mut ambiguous = BTreeSet::new();
    for part in root
        .children("libparts")
        .flat_map(|l| l.children("libpart"))
    {
        let mut pins = BTreeSet::new();
        for pin in part.children("pins").flat_map(|p| p.children("pin")) {
            pins.extend(super::kicad_sch::expand_stacked(pin.need("num")?));
        }
        let key = library_key(part);
        match library.get(&key) {
            Some(first) if *first != pins => {
                ambiguous.insert(key);
            }
            _ => {
                library.insert(key, pins);
            }
        }
    }
    library.retain(|key, _| !ambiguous.contains(key));
    Ok(library)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn libparts_give_each_component_its_pin_list() {
        let read = |r2_part: &str, u1_node: &str, extra: &str| {
            let text = format!(
                r#"(export (version "E")
  (components
    (comp (ref "R1") (value "10k") (libsource (lib "Device") (part "R") (description "")))
    (comp (ref "R2") (value "10k") (libsource (lib "") (part "{r2_part}")))
    (comp (ref "U1") (value "X") (libsource (lib "My") (part "X"))))
  (libparts
    (libpart (lib "") (part "R_1") (pins (pin (num "1") (name "") (type "passive"))
      (pin (num "7") (name "") (type "passive"))))
    (libpart (lib "Device") (part "R") (pins (pin (num "1") (name "") (type "passive"))
      (pin (num "2") (name "") (type "passive"))))
    {extra}
    (libpart (lib "My") (part "X") (pins (pin (num "[1,3-5]") (name "GND") (type "power_in"))
      (pin (num "A1") (name "IO") (type "bidirectional")))))
  (nets (net (code "1") (name "A") (node (ref "U1") (pin "{u1_node}")) (node (ref "R1") (pin "1")))))"#
            );
            let m = parse(&text).unwrap();
            ["R1", "R2", "U1"].map(|r| {
                let pins = &m.components[&RefDes(r.into())].pins;
                pins.iter().cloned().collect::<Vec<_>>().join(" ")
            })
        };
        // A stacked number is several pins, and an edited copy of a library
        // symbol (KiCad writes an empty `lib`) has its own list.
        assert_eq!(read("R_1", "4", ""), ["1 2", "1 7", "1 3 4 5 A1"]);
        // Unknown rather than wrong: no libpart, a list without a pin that a
        // net uses, and two different lists under one name.
        assert_eq!(read("R_9", "4", ""), ["1 2", "", "1 3 4 5 A1"]);
        assert_eq!(read("R_1", "6", ""), ["1 2", "1 7", ""]);
        let twice = r#"(libpart (lib "My") (part "X") (pins (pin (num "1"))))"#;
        assert_eq!(read("R_1", "4", twice), ["1 2", "1 7", ""]);
    }

    #[test]
    fn reads_components_nets_and_no_connects() {
        let m = parse(
            r#"(export (version "E")
  (components
    (comp (ref "R1") (value "10k") (footprint "Resistor_SMD:R_0402")
      (fields (field (name "MPN") "RC0402") (field (name "Datasheet"))))
    (comp (ref "U1") (value "X")))
  (nets
    (net (code "1") (name "/A") (class "Default")
      (node (ref "R1") (pin "1") (pintype "passive"))
      (node (ref "U1") (pin "3") (pinfunction "IO") (pintype "bidirectional")))
    (net (code "2") (name "unconnected-(U1-NC-Pad4)")
      (node (ref "U1") (pin "4") (pintype "passive+no_connect")))
    (net (code "3") (name "unconnected-(U1-X-Pad5)")
      (node (ref "U1") (pin "5") (pintype "no_connect")))))"#,
        )
        .unwrap();
        assert_eq!(m.components.len(), 2);
        let r1 = &m.components[&RefDes("R1".into())];
        assert_eq!(r1.value, "10k");
        assert_eq!(r1.attributes["MPN"], "RC0402");
        assert_eq!(m.nets.len(), 3);
        assert_eq!(m.nets[0].name, "/A");
        assert_eq!(super::super::join_pins(&m.no_connects), "U1.4");
        assert_eq!(super::super::join_pins(&m.unconnectable), "U1.5");
    }

    #[test]
    fn rejects_other_files_and_dangling_nodes() {
        for (src, what) in [
            ("(kicad_sch)", "expected `(export"),
            ("(export (version \"F\"))", "version `F`"),
            ("(export (version D) (components))", "(nets"),
            (
                "(export (version D) (components) (nets (net (name \"A\") (node (ref \"R1\") (pin \"1\")))))",
                "R1.1",
            ),
            (
                "(export (version D) (components (comp (ref \"R?\"))) (nets))",
                "annotate",
            ),
        ] {
            let e = parse(src).unwrap_err().to_string();
            assert!(e.contains(what), "{src}: {e}");
        }
    }
}
