"""Check copper and cutouts with the real compiler as well as the model ledger."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models as cm  # noqa: E402
import gen_connector_models as gen  # noqa: E402
import surface_packages as surface  # noqa: E402

COHDL = cm.ROOT / "target/debug/cohdl"


def layout(land):
    row = json.loads(gen.DRAWN.read_text())["lands"][land]
    doc = cm.docs(cm.ROOT / "lib" / row["package"], COHDL)
    items = doc["items"] + [i for i in doc.get("foreign", []) if isinstance(i, dict)]
    pads = deepcopy({i["fq"]: i["pad"] for i in items if i["kind"] == "pad"})
    fp = deepcopy(
        next(
            i["footprint"]
            for i in items
            if i["kind"] == "footprint" and i["name"] == land
        )
    )
    gen.check_pads(land, row, fp)
    return row, fp, pads


def centres(fp):
    return {str(p["number"]): (float(p["x"]), float(p["y"])) for p in fp["pads"]}


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class BottomPortTests(unittest.TestCase):
    def test_ics40300_left_and_right_columns_have_different_pitches(self):
        row, fp, pads = layout("FP_TDK_ICS40300")
        c = centres(fp)
        self.assertEqual(
            c,
            {
                "1": (-1.68, 1.2),
                "2": (1.73, 1.27),
                "3": (0.94, 0),
                "4": (1.73, -1.27),
                "5": (-1.68, -1.2),
                "6": (-1.68, 0),
            },
        )
        self.assertAlmostEqual(c["3"][0] - c["6"][0], 2.62)
        self.assertAlmostEqual(c["2"][0] - c["6"][0], 3.41)
        parts = surface.pad_table(fp, pads)
        self.assertEqual(parts["3"]["shape"], "annulus")
        self.assertEqual(
            [float(x) for x in parts["3"]["paste"]["segmented_annulus"]],
            [1.68, 1.2, 0.232],
        )
        self.assertEqual(float(parts["2"]["paste"]["circle"]), 0.649)
        self.assertEqual(float(parts["6"]["paste"]["circle"]), 0.85)
        self.assertTrue(surface.microphone(row, fp, pads))

    def test_no_central_drill_or_solid_thermal_pad_in_either_microphone(self):
        for key in ("FP_TDK_ICS40300", "FP_TDK_T3902"):
            with self.subTest(land=key):
                row, fp, pads = layout(key)
                self.assertEqual(float(fp["mount_holes"][0]["diameter"]), 0.5)
                old = deepcopy(fp)
                old["mount_holes"][0].update(x=0, y=0)
                with self.assertRaisesRegex(ValueError, "acoustic path"):
                    surface.microphone(row, old, pads)
                annulus = surface.pad_table(fp, pads)["3"]
                annulus.pop("paste")
                with self.assertRaisesRegex(ValueError, "stencil"):
                    surface.microphone(row, fp, pads)
                annulus["shape"] = "circle"
                with self.assertRaisesRegex(ValueError, "unexpected annulus"):
                    surface.microphone(row, fp, pads)

    def test_t3902_courtyard_contains_even_the_maximum_outline(self):
        row, fp, pads = layout("FP_TDK_T3902")
        worst = (-1.4, 1.4, -1.825, 1.825)
        self.assertFalse(cm.courtyard_problems(fp["courtyard"], worst))
        old = dict(fp["courtyard"], at=[0, 0.327])
        self.assertTrue(cm.courtyard_problems(old, (-1.325, 1.325, -1.75, 1.75)))
        self.assertEqual(centres(fp)["3"], (0, -0.71))
        self.assertTrue(surface.microphone(row, fp, pads))


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class TISon(unittest.TestCase):
    def test_dmy_column_pitch_and_plan(self):
        row, fp, pads = layout("FP_X2SON_DMY_3")
        self.assertEqual(
            centres(fp), {"1": (-0.125, 0), "2": (0.125, 0.5), "3": (0.125, -0.5)}
        )
        for pad in surface.pad_table(fp, pads).values():
            self.assertEqual([float(v) for v in pad["size"]], [0.2, 0.2])
            self.assertEqual(
                (float(pad["corner_radius"]), float(pad["mask_expansion"])),
                (0.05, 0.05),
            )
            self.assertNotIn("paste", pad)
        model = surface.ti_son(row, fp, pads)
        terminals = [s for s in model if s["z"][0] == 0]
        self.assertEqual(len(terminals), 3)
        for s in terminals:
            self.assertAlmostEqual(0.3 - max(map(abs, s["x"])), 0.075)
        # Even if someone moves both the ledger and the land back together.
        for p in row["pads"]:
            p[1] *= 2
        with self.assertRaisesRegex(ValueError, "column spacing"):
            surface.ti_son(row, fp, pads)

    def test_dlh_toes_and_paste(self):
        row, fp, pads = layout("FP_TI_DLH0010A")
        pos = centres(fp)
        self.assertEqual(pos["11"], (0, 0))
        self.assertEqual(pos["1"], (-1.05, -0.8))
        self.assertEqual(pos["6"], (1.05, 0.8))
        model = surface.ti_son(row, fp, pads)
        toes = [s for s in model if s["z"][0] == 0 and s["kind"] == "box"]
        self.assertEqual(len(toes), 10)
        for t in toes:
            self.assertAlmostEqual(abs(sum(t["x"]) / 2), 0.95)
            self.assertAlmostEqual(t["z"][1], 0.1)
        self.assertEqual(min(s["z"][0] for s in model if s["color"] == "body"), 0.025)
        # A full-size exposed-pad stencil would silently undo the reduction.
        ep = surface.pad_table(fp, pads)["11"]
        ep.pop("paste")
        with self.assertRaisesRegex(ValueError, "stencil"):
            surface.ti_son(row, fp, pads)


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class ETA5060Tests(unittest.TestCase):
    def test_90_degree_turn_maps_the_three_pin_edge_to_positive_y(self):
        row, fp, pads = layout("FP_ETA_SOT89_5")
        # ETA5060 p. 2. Broad tab to the right, in page coordinates.
        pinout = {
            "1": (-1.75, -1.5),
            "3": (-1.75, 1.5),
            "4": (1.75, 1.5),
            "5": (1.75, -1.5),
        }
        expected = {k: (y, -x) for k, (x, y) in pinout.items()}
        self.assertEqual(centres(fp), expected | {"2": (0, 0.125)})
        self.assertFalse(
            cm.courtyard_problems(fp["courtyard"], (-2.30, 2.30, -2.45, 2.45))
        )
        model = surface.eta(row, fp, pads)
        self.assertEqual(sum(item["z"][0] == 0 for item in model), 5)
        tab = surface.pad_table(fp, pads)["2"]
        x, y = centres(fp)["2"]
        poly = [(x + float(a), y + float(b)) for a, b in tab["vertices"]]
        self.assertEqual(
            poly,
            [
                (-0.95, -2.20),
                (0.95, -2.20),
                (0.95, 1.05),
                (0.40, 1.05),
                (0.40, 2.45),
                (-0.40, 2.45),
                (-0.40, 1.05),
                (-0.95, 1.05),
            ],
        )
        tab["vertices"][2][1] = "1.05"
        with self.assertRaisesRegex(ValueError, "stepped"):
            surface.eta(row, fp, pads)


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class MiniaturePackages(unittest.TestCase):
    def test_unmounted_height_and_view(self):
        row, fp, pads = layout("WLP4C40P2X2_82X82X40N")
        parts = surface.wlp(row, fp, pads)
        balls = [s for s in parts if s["z"][0] == 0]
        self.assertEqual(len(balls), 4)
        self.assertEqual(
            centres(fp),
            {
                "A1": (-0.2, -0.2),
                "A2": (0.2, -0.2),
                "B1": (-0.2, 0.2),
                "B2": (0.2, 0.2),
            },
        )
        self.assertEqual(max(s["z"][1] for s in balls), 0.17)
        self.assertAlmostEqual(max(s["z"][1] for s in parts) - 0.17, 0.43)
        row["height_evidence"]["maximum"] = 0.43
        with self.assertRaisesRegex(ValueError, "unmounted"):
            surface.wlp(row, fp, pads)

    def test_ferrite_span_and_inner_edges(self):
        row, fp, pads = layout("FP_Murata_BLM15PD_1005Metric")
        self.assertTrue(surface.bead(row, fp, pads))
        cu = surface.pad_table(fp, pads)
        bounds = []
        for pin, (x, y) in sorted(centres(fp).items()):
            length, width = map(float, cu[pin]["size"])
            bounds.append((x - length / 2, x + length / 2))
            self.assertEqual((y, width), (0, 0.5))
        self.assertAlmostEqual(bounds[1][1] - bounds[0][0], 1.30)
        self.assertAlmostEqual(bounds[1][0] - bounds[0][1], 0.40)
        cu["1"]["size"] = [".5", ".5"]
        with self.assertRaisesRegex(ValueError, "unexpected rect"):
            surface.bead(row, fp, pads)


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class CellularPackages(unittest.TestCase):
    def test_air780e_overlaid_terminals_by_number(self):
        from luat_decal import registered

        row, fp, pads = layout("FP_Luat_AIR780E_LGA109_177x158mm")
        edge, terms = registered()
        self.assertEqual((edge[-2], edge[-1]), ((-7.2, -8.85), (-7.9, -8.15)))
        self.assertEqual(len(terms), 109)
        self.assertEqual(centres(fp), {str(num): (x, y) for num, x, y, w, h in terms})
        parts = surface.air780(row, fp, pads)
        self.assertEqual(sum(s["z"][0] == 0 for s in parts), 109)
        self.assertEqual(max(s["z"][1] for s in parts), 2.3)
        self.assertNotIn("height_evidence", row)
        # Same total and centre but wrong orientation on a perimeter pad.
        surface.pad_table(fp, pads)["1"]["size"].reverse()
        with self.assertRaisesRegex(ValueError, "unexpected rect"):
            surface.air780(row, fp, pads)

    def test_t520_case_d_reflow_and_unverified_mpn(self):
        key = "FP_T520_D"
        row, fp, pads = layout(key)
        table = surface.pad_table(fp, pads)
        length, width = map(float, table["1"]["size"])
        self.assertEqual((length, width), (2.37, 2.43))
        c = centres(fp)
        self.assertAlmostEqual(c["2"][0] - c["1"][0] - length, 3.87)
        self.assertLess(c["1"][0], 0)
        body = surface.t520(row, fp, pads)
        self.assertEqual(max(s["z"][1] for s in body), 3.1)
        self.assertTrue(all(s["x"][1] < 0 for s in body if s["color"] == "pin1"))
        self.assertIsNone(
            gen.heights(key, row, [["p", "primary", "KEMET", "T520D107M010ATE070"]])[0][
                -2
            ]
        )
        row["pads"] = [[1, -2, 0], [2, 2, 0]]
        with self.assertRaisesRegex(ValueError, "case D"):
            surface.t520(row, fp, pads)


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class Mff2Tests(unittest.TestCase):
    def test_eight_contacts_on_short_edges_and_an_isolated_stencil(self):
        row, fp, pads = layout("FP_ESIM_MFF2_5x6mm")
        self.assertNotIn("height_evidence", row)
        self.assertEqual(list(map(float, fp["courtyard"]["size"])), [7.2, 5.6])
        metals = surface.mff2(row, fp, pads)[-9:]
        self.assertEqual(metals[0]["x"], [-1.7, 1.7])
        self.assertEqual(metals[0]["y"], [-2.1, 2.1])
        by_pad = centres(fp)
        for n, metal in enumerate(metals[1:], 1):
            x, y = by_pad[str(n)]
            self.assertEqual(x, -2.85 if n < 5 else 2.85)
            self.assertAlmostEqual(y, 1.27 * ((n if n < 5 else 9 - n) - 2.5))
            self.assertTrue(
                all(
                    abs(px - x) <= 0.450001 and abs(py - y) <= 0.250001
                    for px, py in metal["polygon"]
                )
            )
            self.assertTrue(all(abs(px) >= 2.4 for px, _ in metal["polygon"]))
        helper = [pads[p["pad"]] for p in fp["pads"] if str(p["number"]) == "9"]
        self.assertEqual(len(helper), 10)
        self.assertEqual(sum(p.get("paste") == "none" for p in helper), 1)
        self.assertAlmostEqual(
            sum(
                float(p["size"][0]) * float(p["size"][1])
                for p in helper
                if "paste" not in p
            ),
            10.08,
        )

    def test_inherited_columns_wrong_order_or_extra_paste_are_rejected(self):
        row, fp, pads = layout("FP_ESIM_MFF2_5x6mm")
        bad = deepcopy(fp)
        bad["pads"][0]["x"] = -1.6
        with self.assertRaisesRegex(ValueError, "face or pitch"):
            surface.mff2(row, bad, pads)
        bad = deepcopy(fp)
        a, b = bad["pads"][0], bad["pads"][7]
        a["number"], b["number"] = b["number"], a["number"]
        with self.assertRaisesRegex(ValueError, "face or pitch"):
            surface.mff2(row, bad, pads)
        bad = deepcopy(fp)
        bad["pads"].pop()
        with self.assertRaisesRegex(ValueError, "continuous EP"):
            surface.mff2(row, bad, pads)
        copper = next(
            p
            for p in pads.values()
            if p.get("paste") == "none" and p["size"] == ["3.4", "4.2"]
        )
        copper.pop("paste")
        with self.assertRaises(ValueError):
            surface.mff2(row, fp, pads)


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class WindowAndContactTests(unittest.TestCase):
    def test_reverse_mount_depth_and_each_lead_intersection(self):
        row, fp, pads = layout("FP_LED_SK6812MINI_E")
        solids = surface.opsco(row, fp, pads)
        self.assertAlmostEqual(min(s["z"][0] for s in solids), -0.84)
        self.assertAlmostEqual(max(s["z"][1] for s in solids), 1.04)
        leads = [s for s in solids if s["z"][0] == 0]
        self.assertEqual(len(leads), 4)
        for n, lead in enumerate(leads, 1):
            xs = lead.get("x") or [x for x, y in lead["polygon"]]
            ys = lead.get("y") or [y for x, y in lead["polygon"]]
            x, y = centres(fp)[str(n)]
            self.assertAlmostEqual(
                min(max(xs), x + 0.675) - max(min(xs), x - 0.675), 0.89
            )
            self.assertAlmostEqual(
                min(max(ys), y + 0.41) - max(min(ys), y - 0.41), 0.68
            )
        self.assertAlmostEqual(abs(centres(fp)["1"][0]) - 0.675 - 1.70, 0.35)
        self.assertEqual(leads[0]["kind"], "prism")
        self.assertIn([2.94, -0.86], leads[0]["polygon"])

    def test_reverse_requires_window_and_bottom_view(self):
        row, fp, pads = layout("FP_LED_SK6812MINI_E")
        for window in (
            None,
            dict(fp["window"], size=[3.1, 3]),
            dict(fp["window"], at=[0.11, 0]),
        ):
            with (
                self.subTest(window=window),
                self.assertRaisesRegex(ValueError, "aperture"),
            ):
                surface.opsco(row, dict(fp, window=window), pads)
        for p in fp["pads"]:
            p["y"] = -float(p["y"])
        with self.assertRaisesRegex(ValueError, "die-down"):
            surface.opsco(row, fp, pads)

    def test_abm8_family_footprint_does_not_define_the_terminal_offsets(self):
        row, fp, pads = layout("FP_Crystal_SMD_3225_4Pin_3_2x2_5mm")
        solids = surface.abm8_scd(row, fp, pads)
        self.assertEqual(max(s["z"][1] for s in solids), 0.80)
        for n, s in enumerate(solids[-4:], 1):
            x, y = centres(fp)[str(n)]
            self.assertTrue(all(abs(t - x) < 0.65 for t in s["x"]))
            self.assertTrue(all(abs(t - y) <= 0.525001 for t in s["y"]))
            self.assertAlmostEqual(abs(sum(s["x"]) / 2 - x), 0.10)
            self.assertAlmostEqual(abs(sum(s["y"]) / 2 - y), 0.125)
        row["height_evidence"]["maximum"] = 0.64
        with self.assertRaisesRegex(ValueError, "0.80"):
            surface.abm8_scd(row, fp, pads)

    def test_vsmy14940_court_protects_both_possible_emission_sides(self):
        # Vishay 84209 p.5. The land view omits the optical-axis datum and
        # polarity. Bound travel without assuming that the emitter self-centres.
        items = cm.docs(cm.ROOT / "lib/@contrib/ir-emitter", COHDL)["items"]
        fp = next(i["footprint"] for i in items if i["name"] == "FP_VSMY14940_3P0X2P51mm")
        pads = {i["fq"]: i["pad"] for i in items if i["kind"] == "pad"}
        self.assertEqual(centres(fp), {"1": (-1.35, 0), "2": (1.35, 0)})
        for p in fp["pads"]:
            self.assertEqual(pads[p["pad"]]["size"], ["0.9", "1.4"])
        self.assertEqual(fp["markers"][0]["pad"], "1")
        court = fp["courtyard"]
        self.assertEqual(court["shape"], "rect")
        cx, cy = map(float, court["at"])
        w, h = map(float, court["size"])
        self.assertGreaterEqual(w / 2 - abs(cx), 1.80 + 0.25)
        # Full depth of each soldering terminal on the 1.40 mm land.
        for depth in (1.00, 1.10, 1.20):
            for back in (depth - 0.70, 0.70):
                for sign in (-1, 1):
                    y = sign * (2.61 - back)
                    self.assertGreaterEqual(h / 2 - abs(cy - y), 0.25 - 1e-9)
