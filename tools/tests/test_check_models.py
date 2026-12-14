import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models as cm
import gen_models as g

ROOT = Path(__file__).resolve().parents[2]
COHDL = ROOT / "target/debug/cohdl"
REQUIRE_BINARY = os.environ.get("COHDL_REQUIRE_BINARY") == "1"


def box_step(path, x, y, z, z0=0.0, unit="SI_UNIT(.MILLI.,.METRE.)"):
    """A minimal STEP text whose CARTESIAN_POINTs are a centred box's corners."""
    corners = [(sx * x / 2, sy * y / 2, z0 + h) for sx in (-1, 1) for sy in (-1, 1) for h in (0, z)]
    lines = ["ISO-10303-21;", "DATA;", "#1=(LENGTH_UNIT() NAMED_UNIT(*) %s);" % unit]
    lines += ["#%d=CARTESIAN_POINT('',(%r,%r,%r));" % (i + 2, *c) for i, c in enumerate(corners)]
    lines += ["ENDSEC;", "END-ISO-10303-21;"]
    Path(path).write_text("\n".join(lines) + "\n", encoding="latin-1")
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# A two-pad chip land in the shape `cohdl docs` reports: pads on x at +/-pitch/2.
PADS = {"p::P": {"shape": "rect", "size": ["0.69", "0.72"]}}


def land(pitch=0.93, court=("1.92", "1.02")):
    return {
        "pads": [{"number": "1", "pad": "p::P", "x": str(-pitch / 2), "y": "0"},
                 {"number": "2", "pad": "p::P", "x": str(pitch / 2), "y": "0"}],
        "courtyard": {"shape": "rect", "at": ["0", "0"], "size": list(court)},
    }


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def check(self, body, record_body, max_height, footprint=None, offset=(0, 0, 0), rotate=(0, 0, 0), z0=0.0,
              unit="SI_UNIT(.MILLI.,.METRE.)", sha=None, heights=None, represents=None, unknown=0,
              deviations=None, reviewed="Tony Huang — TO BE FILLED", release=False, range=None, nominal_dev=None):
        path = self.dir / "m.step"
        digest = box_step(path, *body, z0=z0, unit=unit)
        record = {"sha256": sha or digest, "body": record_body, "max_height": max_height,
                  "represents": represents if represents is not None else max(record_body[2], max_height),
                  "unknown": (unknown, len(heights or [])), "reviewed": reviewed, "deviations": deviations or [],
                  "range": range, "nominal_dev": nominal_dev}
        if heights is None:
            heights = [["P", "primary", "M", "MPN1", max_height, "test"]]
            record["unknown"] = (0, 1)
        return cm.check_footprint("F", footprint or land(), PADS, path, offset, rotate, record, heights, release)

    def test_a_body_that_matches_its_record_and_land_passes(self):
        self.assertEqual(self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70), [])

    def test_the_crystal_case_a_generic_body_lower_than_the_datasheet_fails(self):
        # KiCad's Crystal_SMD_3225-4Pin body is 0.64 mm; the ABM8 on the board is 0.80 mm.
        crystal = land(pitch=2.2, court=("4.6", "3.8"))
        problems = self.check((3.2, 2.5, 0.64), (3.2, 2.5, 0.80), 0.80, footprint=crystal)
        self.assertTrue(any("datasheet body is 3.2 x 2.5 x 0.8" in p for p in problems), problems)

    def test_a_body_inside_the_datasheet_range_passes_with_its_deviation_stated(self):
        # SOD-123: KiCad 3.8 mm against Diodes' He 3.55..3.85 (nominal 3.70).
        rec = dict(range=(3.55, 3.85, 1.40, 1.70, 1.00, 1.35), nominal_dev=(0.1, 0.05, 0.085))
        foot = land(pitch=3.15, court=("4.6", "2.2"))
        self.assertEqual(self.check((3.8, 1.6, 1.26), (3.7, 1.55, 1.175), 1.35, footprint=foot, **rec), [])
        problems = self.check((3.8, 1.6, 1.26), (3.7, 1.55, 1.175), 1.35, footprint=foot,
                              range=rec["range"], nominal_dev=None)
        self.assertTrue(any("does not state it" in p for p in problems), problems)

    def test_a_body_outside_the_datasheet_range_fails(self):
        # SOD-323: KiCad H 1.11 mm against Diodes' A2 1.00..1.10.
        foot = land(pitch=2.11, court=("3.4", "1.9"))
        problems = self.check((2.5, 1.25, 1.11), (2.5, 1.3, 1.05), 1.10, footprint=foot,
                              range=(2.3, 2.7, 1.2, 1.4, 1.0, 1.1), nominal_dev=(0.0, -0.05, 0.06))
        self.assertTrue(any("H 1.110 mm is outside" in p for p in problems), problems)

    def test_a_maximum_only_dimension_cannot_validate_a_third_party_body(self):
        # A KiCad body 0.5 mm tall against a datasheet that states only "H max 0.6"
        # would pass a "<= max" test; the guard calls it unverified instead.
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.6,
                              range=(0.9, 1.1, 0.4, 0.6, None, 0.6), nominal_dev=(0.0, 0.0, 0.0))
        self.assertTrue(any("unverified" in p and "maximum only" in p for p in problems), problems)

    def test_a_generated_body_takes_a_maximum_only_dimension_at_the_maximum(self):
        import hashlib
        path = self.dir / "g.step"

        def run(height):
            spec = {"name": "T", "solids": [{"kind": "box", "x": [-0.5, 0.5], "y": [-0.25, 0.25], "z": [0, height]}]}
            path.write_bytes(g.generate(spec))
            record = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "body": (1.0, 0.5, height),
                      "max_height": height, "represents": height, "unknown": (0, 1), "reviewed": "x",
                      "deviations": [], "range": (0.9, 1.1, 0.4, 0.6, None, 0.6), "nominal_dev": (0.0, 0.0, 0.0),
                      "text": "height: %s\n%s\n" % (cm.MAX_ENVELOPE, g.spec_line(spec))}
            return cm.check_footprint("F", land(), PADS, path, (0, 0, 0), (0, 0, 0), record,
                                      [["P", "primary", "M", "X", height, "t"]])

        self.assertEqual(run(0.6), [])
        self.assertTrue(any("must be the stated maximum" in p for p in run(0.5)))

    def test_a_record_cannot_call_a_full_range_maximum_only(self):
        import hashlib
        path = self.dir / "m2.step"
        spec = {"name": "T", "solids": [{"kind": "box", "x": [-0.5, 0.5], "y": [-0.25, 0.25], "z": [0, 0.6]}]}
        path.write_bytes(g.generate(spec))

        def run(text):
            record = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "body": (1.0, 0.5, 0.55),
                      "max_height": 0.6, "represents": 0.6, "unknown": (0, 1), "reviewed": "x",
                      "deviations": [], "range": (0.9, 1.1, 0.4, 0.6, 0.5, 0.6), "nominal_dev": (0.0, 0.0, 0.05),
                      "text": "height: %s\n%s\n" % (text, g.spec_line(spec))}
            return cm.check_footprint("F", land(), PADS, path, (0, 0, 0), (0, 0, 0), record,
                                      [["P", "primary", "M", "X", 0.6, "t"]])

        self.assertTrue(any("states a minimum" in p for p in run(cm.MAX_ENVELOPE)))
        self.assertEqual(run(cm.TOP_OF_RANGE), [])
        # Tied to its axis: a height claim checks H, a plan claim checks the axes it names.
        self.assertTrue(any("Height line" in p for p in run("x\n- Height: %s." % cm.MAX_ENVELOPE)))
        self.assertTrue(any("Plan line says D" in p for p in run("x\n- Plan (D): %s." % cm.MAX_ENVELOPE)))

    def test_a_review_reference_must_name_the_lands_own_listed_signed_batch(self):
        batches = {"p/L": "b-1"}
        log = cm.review_log("## b-1\n\n- Lands: `p/L`\n- Head reviewed: TO BE FILLED\n- Board images reviewed: TO BE FILLED\n"
                            "- Date: TO BE FILLED\n- Signed: TO BE FILLED\n")
        ref = "x Signed per batch: review log entry `b-1` (`docs/design/rfc-035-review-log.md`)"
        self.assertTrue(any("names no review log entry" in p for p in cm.review_problems("p/L", "x", False, batches, log)))
        self.assertEqual(cm.review_problems("p/L", ref, False, batches, log), [])
        self.assertTrue(any("is unsigned" in p for p in cm.review_problems("p/L", ref, True, batches, log)))
        self.assertTrue(any("does not contain" in p for p in cm.review_problems("p/L", ref, False, batches, {})))
        self.assertTrue(any("land's batch is" in p for p in cm.review_problems("p/L", ref.replace("b-1", "b-2"), False, batches, log)))
        signed = cm.review_log("## b-1\n\n- Lands: `p/L`\n- Head reviewed: abc\n- Board images reviewed: iso, top\n"
                               "- Date: 2026-12-03\n- Signed: A Person\n")
        self.assertEqual(cm.review_problems("p/L", ref, True, batches, signed), [])

    def test_the_outcome_table_must_match_the_tree(self):
        lib = self.dir / "lib"
        (lib / "p" / "models").mkdir(parents=True)
        (lib / "p" / "models" / "A.step.md").write_text("- Upstream: from kicad-packages3D\n")
        (lib / "p" / "models" / "B.step.md").write_text(
            "- Kind: generated by `tools/gen_models.py`\n- Cross-check: kicad-packages3D\n")
        totals = {"model": 2, "no-body": 1, "pending": 3}
        good = ("| Vendored from KiCad (rung 2) | 1 | x |\n| Measured from the manufacturer's model, then generated (r) | 0 | x |\n"
                "| Generated from the manufacturer's package table (r) | 1 | x |\n| `no-body` | 1 | x |\n| Pending | 3 | x |\n")
        self.assertEqual(cm.outcome_problems(lib, totals, good), [])
        stale = good.replace("| `no-body` | 1 |", "| `no-body` | 31 |")
        self.assertTrue(any("no-body 31" in p for p in cm.outcome_problems(lib, totals, stale)))

    def test_a_body_below_the_board_needs_a_window_and_a_stated_reverse_mount(self):
        windowed = dict(land(), window={"shape": "rect", "at": ["0", "0"], "size": ["0.8", "0.4"]})
        reverse = "- Mounting: reverse, through the land's window\n"

        def run(footprint, text, z0):
            path = self.dir / "r.step"
            digest = box_step(path, 1.0, 0.5, 0.5, z0=z0)
            record = {"sha256": digest, "body": (1.0, 0.5, 0.5), "max_height": 0.7, "represents": 0.7,
                      "unknown": (0, 1), "reviewed": "x", "deviations": [], "range": None, "nominal_dev": None, "text": text}
            return cm.check_footprint("F", footprint, PADS, path, (0, 0, 0), (0, 0, 0), record,
                                      [["P", "primary", "M", "X", 0.7, "t"]])

        self.assertTrue(any("has no window" in p for p in run(land(), reverse, -0.3)))
        self.assertTrue(any("does not state" in p for p in run(windowed, "", -0.3)))
        self.assertFalse(any("board" in p for p in run(windowed, reverse, -0.3)))
        self.assertTrue(any("does not reach below" in p for p in run(windowed, reverse, 0.0)))

    def test_a_reference_dimension_cannot_validate_a_third_party_body(self):
        # A REF height is the drawing's best statement of the part, not a range.
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.6,
                              range=(0.9, 1.1, 0.4, 0.6, "REF", 0.5), nominal_dev=(0.0, 0.0, 0.0))
        self.assertTrue(any("unverified" in p and "reference dimension" in p for p in problems), problems)

    def test_a_generated_body_takes_a_reference_dimension_exactly(self):
        import hashlib
        path = self.dir / "r.step"

        def run(height, text=cm.REFERENCE):
            spec = {"name": "T", "solids": [{"kind": "box", "x": [-0.5, 0.5], "y": [-0.25, 0.25], "z": [0, height]}]}
            path.write_bytes(g.generate(spec))
            record = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "body": (1.0, 0.5, height),
                      "max_height": height, "represents": height, "unknown": (0, 1), "reviewed": "x",
                      "deviations": [], "range": (0.9, 1.1, 0.4, 0.6, "REF", 0.6), "nominal_dev": (0.0, 0.0, 0.0),
                      "text": "height: %s\n%s\n" % (text, g.spec_line(spec))}
            return cm.check_footprint("F", land(), PADS, path, (0, 0, 0), (0, 0, 0), record,
                                      [["P", "primary", "M", "X", height, "t"]])

        self.assertEqual(run(0.6), [])
        self.assertTrue(any("must be the reference value" in p for p in run(0.55)))
        self.assertTrue(any("must be the reference value" in p for p in run(0.6, text="no statement")))

    def test_the_range_line_reads_reference_and_bare_nominal_axes(self):
        text = "- Datasheet range (L x W x H): 7.874..8.382 x NOM 7.4 x REF 8.509 mm\n"
        rng = cm.RANGE.search(text)
        self.assertIsNotNone(rng)
        self.assertEqual(rng.groups(), ("7.874..8.382", "NOM 7.4", "REF 8.509"))

    def test_a_bare_nominal_axis_allows_only_two_hundredths(self):
        ok = self.check((1.0, 0.5, 0.52), (1.0, 0.5, 0.5), 0.55, range=(0.9, 1.1, "NOM", 0.5, "NOM", 0.5),
                        nominal_dev=(0.0, 0.0, 0.02))
        self.assertEqual(ok, [])
        bad = self.check((1.0, 0.5, 0.53), (1.0, 0.5, 0.5), 0.55, range=(0.9, 1.1, "NOM", 0.5, "NOM", 0.5),
                         nominal_dev=(0.0, 0.0, 0.03))
        self.assertTrue(any("bare nominal" in p for p in bad), bad)

    def test_a_bare_nominal_allows_only_two_hundredths(self):
        self.assertEqual(self.check((1.0, 0.5, 0.52), (1.0, 0.5, 0.5), 0.55), [])
        problems = self.check((1.0, 0.5, 0.53), (1.0, 0.5, 0.5), 0.55)
        self.assertTrue(any("within 0.02 mm" in p for p in problems), problems)

    def test_a_body_taller_than_the_lands_max_part_height_fails(self):
        problems = self.check((1.0, 0.5, 0.8), (1.0, 0.5, 0.8), 0.70)
        self.assertTrue(any("exceeds the land's max part height 0.7" in p for p in problems), problems)

    def test_a_body_across_the_pad_axis_fails(self):
        problems = self.check((0.5, 1.0, 0.5), (0.5, 1.0, 0.5), 0.70)
        self.assertTrue(any("long axis is y" in p for p in problems), problems)

    def test_a_body_not_centred_on_its_two_pads_is_not_a_turned_two_terminal_body(self):
        # A side-entry header: two pins at one end of a housing that runs across them.
        problems = self.check((0.5, 1.0, 0.5), (0.5, 1.0, 0.5), 0.70, offset=(0, 0.4, 0))
        self.assertFalse(any("long axis" in p for p in problems), problems)

    def test_a_quarter_turn_in_the_clause_is_applied_before_the_checks(self):
        self.assertEqual(self.check((0.5, 1.0, 0.5), (1.0, 0.5, 0.5), 0.70, rotate=(0, 0, 90)), [])

    def test_a_circle_pad_reports_its_one_diameter_as_both_extents(self):
        # `cohdl docs` gives a circle pad one size value (a BGA ball land).
        rects = cm.pad_rects({"pads": [{"number": "A1", "pad": "p::B", "x": "1", "y": "-2"}]},
                             {"p::B": {"shape": "circle", "size": ["0.28"]}})
        self.assertEqual([tuple(round(v, 3) for v in r) for r in rects], [(0.86, 1.14, -2.14, -1.86)])

    def test_every_pad_shape_reports_its_true_extent(self):
        # One placed pad at (1, -2), unrotated, per RFC-018 shape as `cohdl docs` reports it.
        cases = {
            "rect": ({"shape": "rect", "size": ["0.6", "0.4"]}, (0.7, 1.3, -2.2, -1.8)),
            "oval": ({"shape": "oval", "size": ["0.6", "0.4"]}, (0.7, 1.3, -2.2, -1.8)),
            "circle": ({"shape": "circle", "size": ["0.28"]}, (0.86, 1.14, -2.14, -1.86)),
            # [outer, inner]: the copper reaches the outer diameter, never the inner one.
            "annulus": ({"shape": "annulus", "size": ["1.0", "0.4"]}, (0.5, 1.5, -2.5, -1.5)),
            # A polygon is measured from its vertices: twice its farthest vertex per axis.
            "polygon": ({"shape": "polygon", "size": ["1.0", "0.6"],
                         "vertices": [["-0.5", "-0.3"], ["0.5", "-0.3"], ["0", "0.2"]]}, (0.5, 1.5, -2.3, -1.7)),
        }
        for shape, (pad, want) in cases.items():
            with self.subTest(shape=shape):
                rects = cm.pad_rects({"pads": [{"number": "1", "pad": "p::P", "x": "1", "y": "-2"}]}, {"p::P": pad})
                self.assertEqual([tuple(round(v, 3) for v in r) for r in rects], [want])

    def test_a_rotated_oval_pad_turns_its_extent(self):
        rects = cm.pad_rects({"pads": [{"number": "1", "pad": "p::P", "x": "0", "y": "0", "rotate": "90"}]},
                             {"p::P": {"shape": "oval", "size": ["0.6", "0.4"]}})
        self.assertEqual([tuple(round(v, 3) for v in r) for r in rects], [(-0.2, 0.2, -0.3, 0.3)])

    def test_a_pad_whose_extent_is_unknown_is_an_error_not_a_guess(self):
        for pad in ({"shape": "polygon"}, {"shape": "circle", "size": ["0.3", "0.3"]}, {"shape": "rect", "size": ["0.3"]}):
            with self.subTest(pad=pad), self.assertRaises(cm.ModelError):
                cm.pad_rects({"pads": [{"number": "1", "pad": "p::P", "x": "0", "y": "0"}]}, {"p::P": pad})

    def test_courtyards_are_checked_for_every_shape(self):
        rect = {"shape": "rect", "at": ["0", "0"], "size": ["2", "2"]}
        circle = {"shape": "circle", "at": ["0", "0"], "size": ["2"]}
        self.assertEqual(cm.courtyard_problems(rect, (-0.9, 0.9, -0.9, 0.9)), [])
        self.assertEqual(cm.courtyard_problems(rect, (-1.1, 0.9, -0.9, 0.9)), ["body leaves the courtyard"])
        # A 1.2 mm square fits a 2 mm circle only if its corners do: 0.6 * sqrt(2) < 1.
        self.assertEqual(cm.courtyard_problems(circle, (-0.6, 0.6, -0.6, 0.6)), [])
        self.assertEqual(cm.courtyard_problems(circle, (-0.8, 0.8, -0.8, 0.8)), ["body leaves the courtyard"])
        self.assertEqual(len(cm.courtyard_problems({"shape": "polygon", "at": ["0", "0"], "size": []}, (0, 1, 0, 1))), 1)

    def test_an_unmodelled_land_needs_an_entry_and_blocks_release(self):
        # Keep this negative case even when the last real pending land is resolved.
        doc = {"items": [{"kind": "footprint", "name": "F", "fq": "p::F", "footprint": land()}]}
        with patch.object(cm, "docs", return_value=doc):
            def check(**kwargs):
                return cm.check_package(self.dir, COHDL, key="p", **kwargs)[1]

            self.assertEqual(check(), ["F: resolves to no model, no-body record or pending entry"])
            self.assertEqual(check(pending={"p/F"}), [])
            self.assertEqual(check(pending={"p/F"}, release=True), ["p/F: still pending"])

    def test_a_pending_entry_without_one_of_the_three_reasons_is_rejected(self):
        path = self.dir / "pending.txt"
        path.write_text("passive/X  # evidence missing: no drawing\npassive/Y  # unresolvable: frame\npassive/Z  # refused: too tall\n")
        self.assertEqual(cm.read_pending(path), frozenset({"passive/X", "passive/Y", "passive/Z"}))
        for bad in ("passive/W\n", "passive/W  # later\n"):
            path.write_text(bad)
            with self.assertRaises(cm.ModelError):
                cm.read_pending(path)

    STATUS = ("# Release status: `a` 1.0.0\n\n## This package's lands\n\n2 lands: 1 with a 3D body, 1 pending.\n\n"
              "Pending (unfinished: no body, and no established reason): `X`.\n\n"
              "## Pending lands outside this release\n\n- `b` 1.0.0: `Y`\n")

    def test_a_status_document_declares_only_its_own_pending_paragraph(self):
        # The registry's reading (models.ts `pendingLands`): the release-wide list naming
        # another package's land is not this package's declaration.
        self.assertEqual(cm.declared_pending(self.STATUS), {"X"})
        self.assertEqual(cm.declared_pending("Pending (x): `X`\n"), set())

    def test_the_pending_count_names_its_scope_and_reconciles_with_the_registry(self):
        # This line said "pending 60" while the registry audit said "pending 51": 9 pending
        # lands sit in packages that ship no docs/RELEASE-STATUS.md, which a published version
        # can only report as `none`. The line must say so, not just count.
        lib = self.dir / "lib"
        (lib / "a/docs").mkdir(parents=True)
        (lib / "a/docs/RELEASE-STATUS.md").write_text(self.STATUS)
        (lib / "b").mkdir()
        line = cm.lands_summary({"model": 1, "pending": 2}, frozenset({"a/X", "b/Y"}), lib, self.dir / "p.txt")
        self.assertTrue(line.startswith("lands in this source tree (pending = "), line)
        self.assertIn("model 1, pending 2; of the 2 pending, 1 are declared in their package's "
                      "docs/RELEASE-STATUS.md and 1 are not, so a published version reports only the 1 as "
                      "pending and the other 1 as `none`", line)
        self.assertNotIn("of the", cm.lands_summary({"model": 1}, frozenset(), lib, self.dir / "p.txt"))

    def test_a_clause_offset_moves_the_body_in_the_land_frame(self):
        # `at (0mm, 2mm, 0mm)` is +2 mm along the pads' y (down); the emitter
        # negates it for KiCad, and the guard must agree with the land frame.
        box = (-0.5, 0.5, -0.25, 0.25, 0.0, 0.5)  # model frame
        self.assertEqual(cm.transform(box, (0, 2, 0), (0, 0, 0)), (-0.5, 0.5, 1.75, 2.25, 0.0, 0.5))
        self.assertEqual(cm.transform(box, (1, 0, 0.1), (0, 0, 0)), (0.5, 1.5, -0.25, 0.25, 0.1, 0.6))

    def test_a_half_turn_maps_the_model_frame_to_the_opposite_end(self):
        box = (-1.0, 1.0, 1.0, 3.0, 0.0, 1.0)  # model frame: +y up, so land y -3..-1
        self.assertEqual(cm.transform(box, (0, 0, 0), (0, 0, 0))[2:4], (-3.0, -1.0))
        self.assertEqual(cm.transform(box, (0, 0, 0), (0, 0, 180))[2:4], (1.0, 3.0))

    def test_a_transform_the_guard_cannot_evaluate_exactly_is_refused(self):
        with self.assertRaises(cm.ModelError):
            self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, rotate=(0, 0, 45))

    def test_an_entry_taller_than_the_body_represents_needs_a_named_deviation(self):
        rows = [["A", "primary", "Yageo", "CA1", 0.55, "CA"], ["B", "primary", "Yageo", "CD1", 0.70, "CD"]]
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, heights=rows, represents=0.55)
        self.assertTrue(any("CD1" in p and "0.20 mm" in p for p in problems), problems)
        line = "B `CD1` allows 0.7 mm, 0.20 mm above the 0.5 mm body (CD). No taller body exists."
        self.assertEqual(self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, heights=rows, represents=0.55,
                                    deviations=[line]), [])

    def test_entries_without_evidence_are_counted_not_passed_or_failed(self):
        rows = [["A", "primary", "Yageo", "CA1", 0.55, "CA"], ["A", "alt", "Samsung", "S1", None, "undefined code"]]
        self.assertEqual(self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.55, heights=rows, represents=0.55,
                                    unknown=1), [])
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.55, heights=rows, represents=0.55, unknown=0)
        self.assertTrue(any("without height evidence" in p for p in problems), problems)

    def test_the_record_maximum_must_be_the_evidences_tallest_known_entry(self):
        rows = [["A", "primary", "Yageo", "CA1", 0.55, "CA"]]
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, heights=rows, represents=0.55)
        self.assertTrue(any("tallest known entry is 0.55" in p for p in problems), problems)

    def test_release_mode_fails_an_unsigned_review(self):
        # The signature is per batch (docs/design/rfc-035-review-log.md): a record's line names its
        # entry, and --release fails while that entry's four reviewer lines are unfilled.
        self.assertEqual(self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.50), [])
        key, batches = "p/L", {"p/L": "b-1"}
        reviewed = cm.REVIEW_LINE % "b-1"
        entry = "## b-1\n\n- Lands: `p/L`\n- Head reviewed: %s\n- Board images reviewed: %s\n- Date: %s\n- Signed: %s\n"
        unsigned = cm.review_log(entry % ((cm.UNSIGNED,) * 4))
        problems = cm.review_problems(key, reviewed, True, batches, unsigned)
        self.assertTrue(any("is unsigned" in p for p in problems), problems)
        self.assertEqual(cm.review_problems(key, reviewed, False, batches, unsigned), [])
        half = cm.review_log(entry % ("abc1234", "iso, top", "2026-12-05", cm.UNSIGNED))
        self.assertTrue(any("is unsigned (Signed)" in p for p in cm.review_problems(key, reviewed, True, batches, half)))
        signed = cm.review_log(entry % ("abc1234", "iso, top", "2026-12-05", "A Person"))
        self.assertEqual(cm.review_problems(key, reviewed, True, batches, signed), [])

    def test_a_body_that_misses_a_pad_fails(self):
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, offset=(0.9, 0, 0))
        self.assertTrue(any("does not reach pad 1" in p for p in problems), problems)
        self.assertTrue(any("leaves the courtyard" in p for p in problems), problems)

    def test_a_floating_body_fails(self):
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, z0=0.1)
        self.assertTrue(any("not on the board" in p for p in problems), problems)

    def test_a_file_that_is_not_the_recorded_one_fails(self):
        problems = self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, sha="0" * 64)
        self.assertTrue(any("the record says" in p for p in problems), problems)

    def test_a_model_file_over_the_size_policy_fails_naming_it(self):
        path = self.dir / "big.step"
        box_step(path, 1.0, 0.5, 0.5)
        with open(path, "a", encoding="latin-1") as f:
            f.write("/* padding */\n" * 80_000)  # over 1 MB
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        record = {"sha256": digest, "body": (1.0, 0.5, 0.5), "max_height": 0.5, "represents": 0.5,
                  "unknown": (0, 1), "reviewed": "x", "deviations": []}
        problems = cm.check_footprint("F", land(), PADS, path, (0, 0, 0), (0, 0, 0), record,
                                      [["P", "primary", "M", "MPN1", 0.5, "t"]])
        self.assertTrue(any("package size policy" in p for p in problems), problems)

    def test_a_step_not_in_millimetres_is_refused(self):
        with self.assertRaises(cm.ModelError):
            self.check((1.0, 0.5, 0.5), (1.0, 0.5, 0.5), 0.70, unit="SI_UNIT($,.METRE.)")

    def test_the_clause_parser_reads_offset_and_rotation(self):
        package = self.dir / "pkg"
        (package / "src").mkdir(parents=True)
        (package / "src/f.cohdl").write_text(
            "pub footprint A {\n    model \"models/a.step\"\n}\n\n"
            "pub footprint B {\n    model \"models/b.step\" at (0mm, 0.5mm, -0.1mm) rotate (0, 0, 270)\n}\n\n"
            "pub footprint C {\n}\n")
        self.assertEqual(cm.declared_models(package), {
            "A": ("models/a.step", (0.0, 0.0, 0.0), (0, 0, 0)),
            "B": ("models/b.step", (0.0, 0.5, -0.1), (0, 0, 270)),
        })

    def test_a_record_missing_a_checked_line_is_refused(self):
        record = self.dir / "m.step.md"
        record.write_text("- sha256: %s\n- Max part height on the land: 0.7 mm\n" % ("a" * 64))
        with self.assertRaises(cm.ModelError):
            cm.read_record(record)


@unittest.skipUnless(COHDL.exists() or REQUIRE_BINARY, "needs target/debug/cohdl")
class ShippedModelsTests(unittest.TestCase):
    def test_every_land_in_lib_resolves_and_every_vendored_model_fits(self):
        checked, pending = {}, cm.read_pending()
        keys = set()
        for package in cm.packages(ROOT / "lib"):
            key = cm.package_key(package, ROOT / "lib")
            keys.add(key)
            names, problems = cm.check_package(package, COHDL, pending=pending, key=key)
            self.assertEqual(problems, [], key)
            if names:
                checked[key] = names
            # Only this package's own status paragraph travels to the registry.
            # Older packages without any models can still predate the document.
            status = package / cm.STATUS_DOCUMENT
            if names or status.is_file():
                listed = cm.declared_pending(status.read_text(encoding="utf-8")) if status.is_file() else set()
                expected = {p.rsplit("/", 1)[1] for p in pending if p.rsplit("/", 1)[0] == key}
                self.assertEqual(listed, expected, key)
        self.assertEqual({p for p in pending if p.rsplit("/", 1)[0] not in keys}, set())
        # The first tranche (RFC-035, passive 1.1.0); any later model is checked by the loop above.
        # The first tranche stays modelled; later batches only add (and shrink tools/models_pending.txt).
        self.assertLessEqual({"CAPC_0201", "CAPC_0402", "CAPC_0805", "RESC_0402"}, set(checked.get("passive", [])))

    def test_every_body_generator_reproduces_the_shipped_library(self):
        # A body, its record, its height evidence and its `model` clause are generator
        # output; a hand edit to any of them fails here (LIBRARY.md section 4).
        for generator in ("vendor_kicad_models.py", "gen_esp32_models.py", "gen_qfp_models.py", "gen_ball_models.py", "gen_qfn_models.py", "gen_module_models.py", "gen_header_models.py", "gen_connector_models.py", "gen_chip_ball_models.py", "review_batches.py",
                          "gen_leaded_models.py"):
            with self.subTest(generator=generator):
                argv = [sys.executable, "-I", str(ROOT / "tools" / generator), "--check"]
                if generator != "review_batches.py":  # it reads the records, not the compiler
                    argv += ["--cohdl", str(COHDL)]
                run = __import__("subprocess").run(argv, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_a_land_resolves_to_exactly_one_of_model_no_body_or_pending(self):
        passive = ROOT / "lib/passive"
        mine = {p for p in cm.read_pending() if p.startswith("passive/")}

        def problems(pending):
            return cm.check_package(passive, COHDL, pending=frozenset(pending), key="passive")[1]

        self.assertEqual(problems(mine), [])
        self.assertIn("CAPC_0402: resolves to more than one of model, pending",
                      problems(mine | {"passive/CAPC_0402"}))
        self.assertIn("pending entry passive/NOT_A_LAND names no footprint in the package",
                      problems(mine | {"passive/NOT_A_LAND"}))

    def test_height_evidence_is_current_and_release_waits_for_the_owners_signature(self):
        run = __import__("subprocess").run(
            [sys.executable, "-I", str(ROOT / "tools/gen_model_heights.py"), "--check", "--cohdl", str(COHDL)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        all_pending = cm.read_pending()
        models, problems = cm.check_package(ROOT / "lib/passive", COHDL, release=True,
                                            pending=all_pending, key="passive")
        unsigned = [p for p in problems if "review log entry" in p and "is unsigned" in p]
        self.assertGreater(len(models), 0)
        self.assertEqual(len(unsigned), len(models), problems)  # every passive body waits for its batch's signature
        unfinished = [p + ": still pending" for p in all_pending if p.startswith("passive/")]
        self.assertCountEqual(problems, unsigned + unfinished)

    def test_each_record_names_the_pinned_upstream_and_leaves_the_review_unsigned(self):
        records = sorted((ROOT / "lib/passive/models").glob("*.step.md"))
        self.assertTrue(any(cm.kicad_upstream(r.read_text(encoding="utf-8")) for r in records))
        for record in records:
            text = record.read_text(encoding="utf-8")
            if cm.kicad_upstream(text):
                self.assertIn("706ebf838bc436fbfd8ff19ad9da44e89574bc11", text, record)
                self.assertIn("CC-BY-SA-4.0 with the KiCad library exception", text, record)
            key = "passive/" + record.name[:-len(".step.md")]
            line = next(l for l in text.splitlines() if l.startswith("- Reviewed:"))
            self.assertEqual(line, cm.stamp_review_line(key, "- Reviewed: x").strip(), record)
            self.assertIn(cm.UNSIGNED, line, record)
            self.assertEqual(cm.review_problems(key, line, False), [], record)
        self.assertEqual((ROOT / "lib/passive/LICENSE.kicad.md").read_bytes(),
                         (ROOT / "lib/soic/LICENSE.kicad.md").read_bytes())
        self.assertIn('license = "MIT AND CC-BY-SA-4.0"', (ROOT / "lib/passive/cohdl.toml").read_text())
