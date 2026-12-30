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
            // Unconnected pins may be missing here, so claim no pin list.
            pins: BTreeSet::new(),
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
    let mut netlist = SchematicNetlist::assemble(components, nets, no_connects, Vec::new())?;
    netlist.unconnectable = unconnectable;
    Ok(netlist)
}

#[cfg(test)]
mod tests {
    use super::*;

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
