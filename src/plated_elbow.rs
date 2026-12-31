//! A plated right-angle route is opt-in. Repeated land numbers alone
//! never combine holes. The two lands keep their own copper and mask.
use crate::ast::{FootprintDef, PadDrill, PadPlace, PadPlating, PadShape};
use crate::resolve::World;
use crate::span::Span;
use crate::units::UnitType;
use std::collections::BTreeMap;

#[derive(Debug)]
pub(crate) struct Elbow {
    pub horizontal: usize,
    pub vertical: usize,
    // Footprint-local coordinates and lengths in doubled femto-mm.
    pub corner: (i128, i128),
    pub run: i128,
    pub rise: i128,
    pub radius: i128,
}

struct Leg {
    x: i128,
    y: i128,
    w: i128,
    h: i128,
    annulus: i128,
}

fn leg(world: &World, p: &PadPlace) -> Result<Leg, &'static str> {
    let pad = world
        .pads
        .get(&p.pad.name)
        .ok_or("references an unknown pad")?;
    let (
        Some((PadPlating::PlatedThroughHole, _)),
        Some((PadShape::Oval, _)),
        [pw, ph],
        Some((PadDrill::Slot(w, h), _)),
    ) = (&pad.plating, &pad.shape, pad.size.as_slice(), &pad.drill)
    else {
        return Err("needs two oval plated-through lands with slot drills");
    };
    // This runs alongside the ordinary shape and unit checks. Never do
    // arithmetic on unbounded literals, even on an already invalid source.
    if [&p.x, &p.y, pw, ph, w, h]
        .iter()
        .any(|v| v.unit != UnitType::Length || !v.length_in_geom_range())
        || w.femto <= 0
        || h.femto <= 0
        || w.femto == h.femto
    {
        return Err("requires bounded coordinates and non-circular, positive slots");
    }
    let annulus = pw.femto - w.femto;
    if annulus <= 0 || ph.femto - h.femto != annulus {
        return Err("requires a positive, uniform annular ring");
    }
    let (w, h) = match p.rotate {
        0 | 180 => (w.femto, h.femto),
        90 | 270 => (h.femto, w.femto),
        _ => return Err("requires axis-aligned legs"),
    };
    Ok(Leg {
        x: 2 * p.x.femto,
        y: 2 * p.y.femto,
        w,
        h,
        annulus,
    })
}

fn pair(world: &World, fp: &FootprintDef, indices: &[usize]) -> Result<Elbow, &'static str> {
    let &[i, j] = indices else {
        return Err("must name exactly two placements of the same electrical pin");
    };
    let a = leg(world, &fp.pads[i])?;
    let b = leg(world, &fp.pads[j])?;
    let (horizontal, vertical, x, y) = if a.w > a.h {
        (i, j, a, b)
    } else {
        (j, i, b, a)
    };
    if x.w <= x.h || y.h <= y.w || x.h != y.w || x.annulus != y.annulus {
        return Err("needs perpendicular slots of equal width and annulus");
    }
    let radius = x.h;
    let run = 2 * (x.x - y.x);
    let rise = 2 * (y.y - x.y);
    // The horizontal line and the vertical line must share precisely
    // one centreline endpoint. Overlapping bounding boxes do not suffice.
    if run.abs() != 2 * (x.w - radius) || rise.abs() != 2 * (y.h - radius) {
        return Err("needs coincident centreline endpoints");
    }
    if run.abs() <= radius || rise.abs() <= radius {
        return Err("needs each straight run longer than the cutter radius");
    }
    Ok(Elbow {
        horizontal,
        vertical,
        corner: (y.x, x.y),
        run,
        rise,
        radius,
    })
}

pub(crate) fn resolve(world: &World, fp: &FootprintDef) -> Result<Vec<Elbow>, (Span, String)> {
    if fp.plated_elbows.is_empty() {
        return Ok(Vec::new());
    }
    let mut groups = BTreeMap::<&str, Vec<usize>>::new();
    for (i, p) in fp.pads.iter().enumerate() {
        groups.entry(&p.number.text).or_default().push(i);
    }
    let mut result = Vec::new();
    for n in &fp.plated_elbows {
        let err = |why: &str| {
            (
                n.span,
                format!(
                    "`plated_elbow {}` in footprint `{}` {why}",
                    n.text, fp.name.name
                ),
            )
        };
        let ids = groups
            .remove(n.text.as_str())
            .ok_or_else(|| err("is repeated or names no electrical land"))?;
        result.push(pair(world, fp, &ids).map_err(err)?);
    }
    Ok(result)
}
