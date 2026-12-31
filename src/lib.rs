//! CoHDL v2 compiler library.
//!
//! Pipeline (the verdict ladder): parses ⊂ resolves ⊂ type-checks ⊂ connects
//! ⊂ passes residual DRC ⊂ emits netlist.

pub mod ast;
mod board_fit;
pub mod check;
pub mod deps;
pub mod diag;
pub mod drc;
pub mod dxf;
pub mod emit;
pub mod fmt;
pub mod hash;
pub mod ir;
pub mod lex;
pub mod lock;
pub mod lsp;
pub mod parse;
pub mod pipeline;
pub mod placement;
mod plated_elbow;
mod polygon;
pub mod project;
pub mod registry;
pub mod resolve;
pub mod schematic;
pub mod selfupdate;
pub mod span;
pub mod supplier;
pub mod supplier_audit;
pub mod trig;
pub mod units;
