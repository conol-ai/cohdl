//! Nominal fit at physical export. A constraint never edits the design's stack,
//! the lock or its outline. All constraints belong to a particular footprint.
use crate::ast::{BoardFit, BoardFitKind, FootprintDef, PlacementSide};
use crate::diag::{Diagnostic, Diagnostics};
use crate::dxf::{self, Outline, Seg};
use crate::ir::{BoardThickness, IrInstance, LayoutIr, LayoutPlacement};
use crate::units::UnitType;

const NM: i128 = 1_000_000_000; // femto-mm per nm
const LIMIT: i128 = i32::MAX as i128 * NM;

pub(crate) fn validate_declaration(fp: &FootprintDef, diags: &mut Diagnostics) {
    let mut thickness = false;
    for rule in &fp.board_fit {
        if let Err(reason) = validate_rule(rule, &mut thickness) {
            diags.push(Diagnostic::error(
                "E806",
                rule.span,
                format!(
                    "`board_fit {}` of footprint `{}` {reason}",
                    rule.kind.name(),
                    fp.name.name
                ),
            ));
        }
    }
}

fn validate_rule(rule: &BoardFit, thickness: &mut bool) -> Result<(), &'static str> {
    let values = &rule.dimensions;
    match rule.kind {
        BoardFitKind::Thickness | BoardFitKind::ThicknessRange => {
            if std::mem::replace(thickness, true) {
                return Err("duplicates a thickness constraint");
            }
            if values.is_empty() || (rule.kind == BoardFitKind::ThicknessRange && values.len() != 2)
            {
                return Err("needs a nonempty choice list or exactly two range endpoints");
            }
            for v in values {
                BoardThickness::checked(v)?;
            }
            if !values.windows(2).all(|p| p[0].femto < p[1].femto) {
                return Err("requires strictly increasing thicknesses");
            }
        }
        BoardFitKind::Inside | BoardFitKind::Outside => {
            let [x0, y0, x1, y1] = values.as_slice() else {
                return Err("requires (x_min, y_min, x_max, y_max)");
            };
            if !values
                .iter()
                .all(|v| v.unit == UnitType::Length && v.femto % NM == 0 && in_range(v.femto))
            {
                return Err(
                    "requires Length coordinates in whole nanometres within ±2147.483647mm",
                );
            }
            if x0.femto >= x1.femto || y0.femto >= y1.femto {
                return Err("requires x_min < x_max and y_min < y_max");
            }
        }
    }
    Ok(())
}

fn in_range(v: i128) -> bool {
    (-LIMIT..=LIMIT).contains(&v)
}

pub(crate) fn validate_instance(
    fp: &FootprintDef,
    inst: &IrInstance,
    layout: &LayoutIr,
) -> Result<(), String> {
    for rule in &fp.board_fit {
        if let Err(reason) = check(rule, inst, layout) {
            let name = inst.designator.as_deref().unwrap_or(&inst.path);
            let dims = rule
                .dimensions
                .iter()
                .map(|v| v.text.as_str())
                .collect::<Vec<_>>()
                .join(", ");
            return Err(format!("cannot physically export {name} ({}), footprint `{}`: board_fit {}: ({dims}) {reason}",inst.path,fp.name.name,rule.kind.name()));
        }
    }
    Ok(())
}

fn check(rule: &BoardFit, inst: &IrInstance, layout: &LayoutIr) -> Result<(), String> {
    let dims = &rule.dimensions;
    match rule.kind {
        BoardFitKind::Thickness | BoardFitKind::ThicknessRange => {
            let t = layout
                .board_thickness
                .ok_or("requires explicit `board_thickness` in the project layout")?
                .femto();
            let valid = match (rule.kind, dims.as_slice()) {
                (BoardFitKind::ThicknessRange, [lo, hi]) => (lo.femto..=hi.femto).contains(&t),
                (BoardFitKind::Thickness, _) => dims.iter().any(|v| v.femto == t),
                _ => false,
            };
            if !valid {
                return Err(format!(
                    "does not accept the project's {}mm stack",
                    crate::emit::geom::mm_femto(t)
                ));
            }
        }
        BoardFitKind::Inside | BoardFitKind::Outside => {
            let pos = layout
                .placements
                .iter()
                .find(|p| p.path == inst.path)
                .ok_or("requires a locked `place` in the project layout")?;
            let outline = layout
                .board_outline
                .as_ref()
                .and_then(|o| o.geom.as_ref())
                .ok_or("requires a resolved `board_outline` DXF")?;
            if outline.multiple_closed {
                return Err(
                    "requires one closed board outline on Edge.Cuts, found several".to_string(),
                );
            }
            let [x0, y0, x1, y1] = dims.as_slice() else {
                return Err("has invalid rectangle dimensions".to_string());
            };
            let rect = Rect {
                lo: (x0.femto / PM, y0.femto / PM),
                hi: (x1.femto / PM, y1.femto / PM),
            };
            if rect.inside(outline, pos)? != (rule.kind == BoardFitKind::Inside) {
                return Err("is on the wrong side of the board outline".to_string());
            }
        }
    }
    Ok(())
}

// Picometre local coordinates leave ample room for exact i128 products. Round
// *after* undoing placement. A 7-decimal DXF vertex may be off by 50 pm
// per axis. Allow 100 pm per face for file rounding, including rotation and
// conversion to integer radii. Rules resolve whole nm, ten times larger.
const PM: i128 = 1_000_000;
const ROUNDING_PM: i128 = 100;

type Point = (i128, i128);
fn local(p: Point, pos: &LayoutPlacement) -> Result<Point, &'static str> {
    let (x, y) = (pos.at.0.femto, pos.at.1.femto);
    if ![x, y, p.0, p.1].into_iter().all(in_range) {
        return Err(
            "cannot verify a placement, outline endpoint or arc centre beyond ±2147.483647mm",
        );
    }
    let (dx, dy) = crate::trig::rotate(p.0 - x, p.1 - y, pos.rotate);
    let pm = |v: i128| (v + v.signum() * PM / 2) / PM;
    Ok((
        if pos.side == PlacementSide::Bottom {
            -pm(dx)
        } else {
            pm(dx)
        },
        pm(dy),
    ))
}

fn sub(a: Point, b: Point) -> Point {
    (a.0 - b.0, a.1 - b.1)
}
fn cross(a: Point, b: Point) -> i128 {
    a.0 * b.1 - a.1 * b.0
}
fn norm2(a: Point) -> i128 {
    a.0 * a.0 + a.1 * a.1
}

#[derive(Clone, Copy)]
struct Rect {
    lo: Point,
    hi: Point,
}

impl Rect {
    /// A connected open rectangle stays on one side iff no profile enters
    /// its interior. Only after proving that may we classify a single point.
    fn inside(self, outline: &Outline, pos: &LayoutPlacement) -> Result<bool, String> {
        let rect = Rect {
            lo: (self.lo.0 + ROUNDING_PM, self.lo.1 + ROUNDING_PM),
            hi: (self.hi.0 - ROUNDING_PM, self.hi.1 - ROUNDING_PM),
        };
        let mut odd = false;
        let first = local(outline.start, pos)?;
        let mut a = first;
        for (i, seg) in outline.segs.iter().enumerate() {
            let b = local(
                match *seg {
                    Seg::Line { to } | Seg::Arc { to, .. } => to,
                },
                pos,
            )?;
            let parity = match *seg {
                Seg::Line { .. } => rect.line(a, b),
                Seg::Arc {
                    center, clockwise, ..
                } => {
                    let c = local(center, pos)?;
                    if clockwise ^ (pos.side == PlacementSide::Bottom) {
                        rect.arc(b, a, c)
                    } else {
                        rect.arc(a, b, c)
                    }
                }
            };
            odd ^= parity.map_err(|reason| format!("{reason} at outline segment {}", i + 1))?;
            a = b;
        }
        if a != first || outline.segs.len() < 3 {
            return Err("requires a closed board outline".to_string());
        }
        Ok(odd)
    }

    fn mid(self) -> Point {
        ((self.lo.0 + self.hi.0) / 2, (self.lo.1 + self.hi.1) / 2)
    }
    fn has(self, p: Point) -> bool {
        self.lo.0 < p.0 && p.0 < self.hi.0 && self.lo.1 < p.1 && p.1 < self.hi.1
    }

    /// Separating axes are x, y and the segment normal. Touching the
    /// boundary is legal. For parity use the usual half-open horizontal ray.
    fn line(self, a: Point, b: Point) -> Result<bool, &'static str> {
        let d = sub(b, a);
        let m = self.mid();
        let side = cross(d, sub(m, a));
        let span = d.0.abs() * (self.hi.1 - m.1) + d.1.abs() * (self.hi.0 - m.0);
        if self.has(a)
            || (a.0.min(b.0) < self.hi.0
                && a.0.max(b.0) > self.lo.0
                && a.1.min(b.1) < self.hi.1
                && a.1.max(b.1) > self.lo.1
                && side.abs() < span)
        {
            return Err("is crossed by the board edge");
        }
        Ok((a.1 > m.1) != (b.1 > m.1) && (side > 0) == (d.1 > 0))
    }

    /// A CCW bulge can be a major arc. Split at each traversed cardinal
    /// point so every piece is monotone in both x and y.
    fn arc(self, a: Point, b: Point, c: Point) -> Result<bool, &'static str> {
        let (u, v) = (sub(a, c), sub(b, c));
        let r2 = norm2(u);
        let r = dxf::integer_sqrt(r2 as u128) as i128;
        if a == b || r == 0 || (norm2(v) - r2).abs() > 6 * r + 4 {
            return Err("cannot resolve the circular board edge");
        }
        let (x, y) = u;
        let start = match (x > 0, y > 0) {
            (true, true) => 0,
            (false, true) => 1,
            (false, false) if x < 0 => 2,
            (false, false) => 3,
            (true, false) if y < 0 => 3,
            _ => 0,
        };
        let axes = [(r, 0), (0, r), (-r, 0), (0, -r)];
        let mut prev = a;
        let mut odd = false;
        for i in 1..=4 {
            let q = axes[(start + i) % 4];
            if q != u && q != v && dxf::arc_reaches(u, v, q, false) {
                let p = (c.0 + q.0, c.1 + q.1);
                odd ^= self.quadrant(prev, p, c, r2)?;
                prev = p;
            }
        }
        Ok(odd ^ self.quadrant(prev, b, c, r2)?)
    }

    fn quadrant(self, a: Point, b: Point, c: Point, r2: i128) -> Result<bool, &'static str> {
        let (min_x, max_x) = (a.0.min(b.0), a.0.max(b.0));
        let (min_y, max_y) = (a.1.min(b.1), a.1.max(b.1));
        let x0 = self.lo.0.max(min_x);
        let x1 = self.hi.0.min(max_x);
        let y0 = self.lo.1.max(min_y);
        let y1 = self.hi.1.min(max_y);
        // Within a quadrant the circle in the piece's bounding box IS the
        // entire piece. The intersection rectangle spans a radius interval.
        if self.has(a) || self.has(b) {
            return Err("is crossed by a board-edge arc");
        }
        if x0 < x1 && y0 < y1 {
            let near = (c.0.clamp(x0, x1), c.1.clamp(y0, y1));
            let far = (
                (x0 - c.0).abs().max((x1 - c.0).abs()),
                (y0 - c.1).abs().max((y1 - c.1).abs()),
            );
            if norm2(sub(near, c)) < r2 && norm2(far) > r2 {
                return Err("is crossed by a board-edge arc");
            }
        }
        let m = self.mid();
        if (a.1 > m.1) == (b.1 > m.1) || max_x <= m.0 {
            return Ok(false);
        }
        if min_x > m.0 {
            return Ok(true);
        }
        // On the right half the circle lies to the right of points inside
        // the disk. On the left half it lies to the right of exterior points.
        Ok((max_x > c.0) == (norm2(sub(m, c)) < r2))
    }
}
