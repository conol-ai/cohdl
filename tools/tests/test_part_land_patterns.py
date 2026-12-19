"""Manufacturer drawing checks on the public parts as resolved by the compiler."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models


COHDL = check_models.ROOT / "target/debug/cohdl"


@unittest.skipUnless(COHDL.is_file() or os.environ.get("COHDL_REQUIRE_BINARY") == "1", "needs cohdl")
class PartLandPatterns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = {}
        for name in ("usb", "connectors", "logic", "op-amp", "ldo", "temperature-sensor"):
            package = check_models.ROOT / "lib" / name
            for item in check_models.docs(package, COHDL)["items"]:
                cls.items[item["fq"]] = item

    def test_12402076_registered_posts_and_24_contacts(self):
        self.read("usb::connectors::amphenol_12402076e512a::USB_C_AMPHENOL_12402076E512A",
                  "12402076E512A", "20V")
        roles = ("GND TX1_P TX1_N VBUS CC1 DP DN SBU1 VBUS RX2_N RX2_P GND",
                 "GND RX1_P RX1_N VBUS SBU2 DN DP CC2 VBUS TX2_N TX2_P GND")
        for i, (a, b) in enumerate(zip(*(s.split() for s in roles))):
            self.pad(f"A{i + 1}", a, -2.625 + .5 * i, -2.70, .27, .90)
            self.pad(f"B{12 - i}", b, -2.875 + .5 * i, -1.10, .27, .80)
        for i, x in enumerate((-4.32, 4.32), 1):
            self.pad(f"SH{i}", "SHIELD", x, -2, 1.30, 2.50, (.70, 1.90))
            self.pad(f"SH{i + 2}", "SHIELD", x, 3.05, 1.30, 2.60, (.70, 2.00))
        left, right = sorted(self.holes, key=lambda hole: float(hole["x"]))
        self.assertEqual((left["shape"], float(left["diameter"])), ("circle", .67))
        self.assertEqual((right["shape"], tuple(map(float, right["size"]))), ("oval", (.85, .60)))
        for h, x in ((left, -3.60), (right, 3.60)):
            self.assertEqual((float(h["x"]), float(h["y"]), h["plating"]), (x, 0, "non_plated"))
        # A zero-stagger pair of Ø0.50 posts interferes at either signed
        # interpretation of the isolated 0.065 callout if the shell is fixed.
        slack = float(right["size"][1]) / 2 - .25
        self.assertAlmostEqual(slack, .05)
        self.assertLess(slack - .065, 0)
        zone, = self.footprint["keepouts"]
        self.assertEqual(zone["layers"], "mounting_side")
        self.assertEqual(set(zone["prohibits"]), {"tracks", "vias", "copper_pours"})
        self.assertEqual(list(map(float, zone["region"]["size"])), [7.8, 5.25])
        self.assertEqual(list(map(float, zone["region"]["at"])), [0, 2.225])
        rear, clear = self.footprint["board_fit"]
        self.assertEqual((rear["kind"], clear["kind"]), ("inside", "outside"))
        self.assertEqual(float(rear["dimensions"][3]), 4.85)
        self.assertEqual(float(clear["dimensions"][1]), 4.85)

    def test_lemo_ecp_2s_p24_from_the_component_side(self):
        self.read("connectors::panels::lemo_ecp_2s_306::CON_LEMO_ECP_2S_306_CLV_H15",
                  "ECP.2S.306.CLV", None)
        self.assertEqual((len(self.lands), self.holes), (6, []))
        for left, right, y in (("1", "6", -2.4), ("2", "5", 0), ("3", "4", 2.4)):
            for n, x in ((left, -1.27), (right, 1.27)):
                pad = self.lands[n]
                self.assertEqual(self.pins[n], "P" + n)
                self.assertEqual((float(pad["x"]), float(pad["y"])), (x, y))
                typ = self.items[pad["pad"]]["pad"]
                self.assertEqual((typ["shape"], typ["plating"]), ("circle", "plated_through_hole"))
                self.assertEqual(tuple(map(float, typ["size"])), (1.6,))
                self.assertEqual(float(typ["drill"]["round"]), .9)
        file = check_models.ROOT / "lib/connectors/models/FP_LEMO_ECP_2S_306_CLV_H15.step.md"
        model = check_models.read_record(file)
        self.assertIsNone(model["max_height"])
        self.assertEqual(model["panel"], (15, 20))
        self.assertEqual(model["body"], (1.27 + 2 + 20 + 2.07, 20, 15 + 20 / 2))

    def test_te_2345986_shield_returns_and_contact_stagger(self):
        part = self.items["usb::connectors::te_2345986_1::USB_C_TE_2345986_1"]["part"]
        fields = {f["name"]: f["value"] for f in part["primary"]["fields"]}
        self.assertEqual(fields["mpn"], "2345986-1")
        device = self.items[part["device"]]["device"]
        self.assertEqual([f["value"] for g in device["specs"] for f in g["fields"]
                          if f["name"] == "voltage_rating"], ["30V"])
        pins = {n: p["name"] for g in device["pins"] for p in g["pins"] for n in p["numbers"]}
        fp = self.items[part["primary"]["footprint"]]["footprint"]
        self.assertCountEqual(fp["plated_elbows"], ["SH1", "SH2"])
        self.assertEqual([(r["kind"], float(r["dimensions"][i])) for r, i in zip(fp["board_fit"], (3, 1))],
                         [("inside", 2.7), ("outside", 2.7)])
        self.assertEqual(len(fp["board_fit"]), 2)
        self.assertCountEqual([(float(h["x"]), float(h["y"]), float(h["diameter"]), h["plating"])
                               for h in fp["mount_holes"]],
                              [(-3.4, -3.2, .5, "non_plated"), (3.4, -3.2, .5, "non_plated")])
        # Two copper primitives per rear shield pin. Indexing solely by
        # pad number would silently lose the short inward returns.
        actual = []
        for pad in fp["pads"]:
            typ = self.items[pad["pad"]]["pad"]
            drill = tuple(map(float, typ["drill"]["slot"])) if "drill" in typ else ()
            self.assertEqual(int(pad.get("rotate", 0)) % 180, 0)
            self.assertEqual((typ["shape"], typ["plating"]),
                             ("oval", "plated_through_hole") if drill else ("rect", "smd"))
            actual.append((pad["number"], pins[pad["number"]], float(pad["x"]), float(pad["y"]),
                           tuple(map(float, typ["size"])), drill))
        rows = ("GND TX1_P TX1_N VBUS CC1 DP DN SBU1 VBUS RX2_N RX2_P GND",
                "GND RX1_P RX1_N VBUS SBU2 DN DP CC2 VBUS TX2_N TX2_P GND")
        expected = []
        for i, (a, b) in enumerate(zip(*(s.split() for s in rows))):
            expected.extend([(f"A{i + 1}", a, round(.5 * i - 2.62, 3), -5.175, (.25, .95), ()),
                             (f"B{12 - i}", b, round(.5 * i - 2.87, 3), -3.875, (.25, .95), ())])
        for i, s in enumerate((-1, 1), 1):
            expected.extend([(f"SH{i}", "SHIELD", s * 4.32, -4.55, (1.1, 2.1), (.6, 1.6)),
                             (f"SH{i}", "SHIELD", s * 4.02, -4.05, (1.7, 1.1), (1.2, .6)),
                             (f"SH{i+2}", "SHIELD", s * 4.32, 0, (1.3, 2.6), (.6, 1.9))])
        self.assertCountEqual(actual, expected)
        self.assertEqual(set(pins), {v[0] for v in expected})

    def test_clearance_models_include_seating_and_latch_tolerances(self):
        # SD-105450-001 A7, sheet 1 and 1445091 B4, sheet 1.
        for package, land, mpn, maximum in (
            ("usb", "FP_USB_C_MOLEX_1054500101", "1054500101", 3.24 + 0.20),
            ("connectors", "FP_TE_2_1445091_3", "2-1445091-3", 0.51 + 3.86 + 1.30 + 3 * 0.13),
        ):
            with self.subTest(mpn=mpn):
                model = check_models.ROOT / "lib" / package / "models" / (land + ".step")
                heights = json.loads(model.with_suffix(".step.heights.json").read_text())
                zmin, zmax = check_models.step_bbox(model)[-2:]
                self.assertAlmostEqual(zmin, 0.0)
                self.assertAlmostEqual(zmax, maximum)
                primary = [r[4] for r in heights["rows"] if r[1] == "primary" and r[3] == mpn]
                self.assertEqual(primary, [round(maximum, 2)])

    def read(self, path, mpn, rating):
        part = self.items[path]["part"]
        entry = part["primary"]
        self.assertEqual({f["name"]: f["value"] for f in entry["fields"]}["mpn"], mpn)
        device = self.items[part["device"]]["device"]
        ratings = [f["value"] for group in device["specs"] for f in group["fields"]
                   if f["name"] == "voltage_rating"]
        self.assertEqual(ratings, [] if rating is None else [rating])
        pins = [p for group in device["pins"] for p in group["pins"]]
        self.pins = {number: p["name"] for p in pins for number in p["numbers"]}
        self.roles = {p["name"]: (p["obligation"], p["role"]) for p in pins}
        self.assertEqual(len(self.pins), sum(len(p["numbers"]) for p in pins))
        self.assertEqual(len(self.roles), len(pins))
        land = self.items[entry["footprint"]]["footprint"]
        self.footprint = land
        self.holes = land.get("mount_holes", [])
        self.lands = {p["number"]: p for p in land["pads"]}
        self.assertEqual(len(self.lands), len(land["pads"]))
        self.assertEqual(set(self.lands), set(self.pins))

    def pad(self, number, name, x, y, w, h, slot=None):
        pad = self.lands[number]
        definition = self.items[pad["pad"]]["pad"]
        self.assertEqual(self.pins[number], name)
        self.assertEqual(int(pad.get("rotate", 0)) % 180, 0)
        self.assertAlmostEqual(float(pad["x"]), x)
        self.assertAlmostEqual(float(pad["y"]), y)
        self.assertEqual(tuple(map(float, definition["size"])), (w, h))
        if slot:
            self.assertEqual(definition["plating"], "plated_through_hole")
            self.assertEqual(definition["shape"], "oval")
            self.assertEqual(tuple(map(float, definition["drill"]["slot"])), slot)
        else:
            self.assertEqual(definition["plating"], "smd")
            self.assertEqual(definition["shape"], "rect")
            self.assertNotIn("drill", definition)
        return definition

    def stencil(self, number, x, y, width, height):
        """Check the foil drawing's coordinates independently of the copper centre."""
        land = self.lands[number]
        self.assertEqual(int(land.get("rotate", 0)), 0)
        pad = self.items[land["pad"]]["pad"]
        cx, cy = float(land["x"]), float(land["y"])
        paste = pad["paste"]
        if "inset" in paste:
            left, top, right, bottom = map(float, paste["inset"])
            w, h = map(float, pad["size"])
            x0, y0 = cx - w / 2 + left, cy - h / 2 + top
            x1, y1 = cx + w / 2 - right, cy + h / 2 - bottom
        else:
            w, h = map(float, paste["rect"])
            x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        expected = (x - width / 2, y - height / 2, x + width / 2, y + height / 2)
        for actual, limit in zip((x0, y0, x1, y1), expected):
            self.assertAlmostEqual(actual, limit, msg=f"stencil edge at pad {number}")

    def test_ssw_single_row_finished_holes_and_pin_one(self):
        # SSW-S A. Pin 4 is the origin of this unkeyed row.
        self.read("connectors::headers::samtec_ssw_107::CON_SAMTEC_SSW_107_01_L_S", "SSW-107-01-L-S", "655V")
        self.assertEqual((len(self.lands), self.holes), (7, []))
        for i in range(1, 8):
            point = self.lands[str(i)]
            pad = self.items[point["pad"]]["pad"]
            self.assertEqual(self.pins[str(i)], f"P{i}")
            self.assertAlmostEqual(float(point["x"]), (i - 4) * 2.54)
            self.assertEqual(float(point["y"]), 0)
            self.assertEqual((pad["layer"], pad["plating"]), ("through_all", "plated_through_hole"))
            self.assertEqual(float(pad["drill"]["round"]), 1.04)
            self.assertEqual(pad["shape"], "rect" if i == 1 else "circle")
            self.assertEqual(tuple(map(float, pad["size"])), (1.7, 1.7) if i == 1 else (1.7,))

    def test_milli_grid_unpegged_pin_labels_and_gate_orientation(self):
        # SDA-79109-XXXX sheets 1-2, top view with the gate on the right.
        for suffix, count in (("1006", 7), ("1009", 10)):
            symbol = f"connectors::headers::molex_79109_{suffix}::CON_MOLEX_79109_{suffix}"
            self.read(symbol, f"79109-{suffix}", None)
            self.assertEqual((len(self.lands), self.holes), (2 * count, []))
            for i in range(1, count + 1):
                for letter, y in (("A", -2.325), ("B", 2.325)):
                    key = f"{letter}{i}"
                    self.pad(key, key, 2 * i - count - 1, y, 1.12, 1.83)

    def test_pegged_milli_grid_uses_the_peg_line_as_its_datum(self):
        # SD-78788-001 sheet 2. A is 2.16 from the peg datum. The rows
        # are 4.31 apart. The unpegged 79109 has a different array.
        self.read("connectors::headers::molex_78788_2014::CON_MOLEX_78788_2014", "78788-2014", None)
        self.assertEqual((len(self.lands), len(self.holes)), (20, 2))
        for h, x in zip(sorted(self.holes, key=lambda h: float(h["x"])), (-8, 8)):
            self.assertEqual((h["shape"], h["plating"]), ("circle", "non_plated"))
            self.assertEqual((float(h["x"]), float(h["y"]), float(h["diameter"])), (x, 0, .89))
        for i in range(1, 11):
            for letter, y in (("A", -2.16), ("B", 2.15)):
                key = f"{letter}{i}"
                self.pad(key, key, 2 * i - 11, y, 1.12, 1.83)

    def test_mini_sas_26_board_side_and_stagger(self):
        self.read("connectors::wire_to_board::te_1761987_7::CON_TE_1761987_7", "1761987-7", None)
        self.assertEqual(len(self.pins), 26)
        self.assertEqual(sorted((float(h["x"]), float(h["y"]), float(h["diameter"]))
                                for h in self.holes), [(-6, 0, 1.55), (6, 0, 1.55)])
        for label, inset, row in (("A", 1, 5.18), ("B", 1.4, 5.18 + 2.51)):
            for i in range(13, 0, -1):
                n = f"{label}{i}"
                p = self.lands[n]
                self.assertEqual(self.pins[n], n)
                self.assertAlmostEqual(float(p["x"]), 6 - inset - (13 - i) * .8)
                self.assertAlmostEqual(float(p["y"]), -row)
                pad = self.items[p["pad"]]["pad"]
                self.assertEqual((pad["plating"], pad["shape"]), ("smd", "oval"))
                self.assertEqual(tuple(map(float, pad["size"])), (.35, 1.8))

    def test_mill_max_different_drills_and_contact_counts(self):
        for code, count, drill in (("816-22-012-10-004101", 12, .58), ("821-22-008-10-002101", 8, .56)):
            label = "MILL_MAX_" + code.replace("-", "_")
            self.read(f"connectors::headers::{label.lower()}::CON_{label}", code, "100V")
            self.assertEqual(len(self.lands), count)
            for i in range(count):
                p = self.lands[str(i + 1)]
                self.assertEqual(self.pins[str(i + 1)], f"P{i+1}")
                self.assertAlmostEqual(float(p["x"]), (i - (count - 1) / 2) * 2.54)
                self.assertEqual(float(p["y"]), 0)
                pad = self.items[p["pad"]]["pad"]
                self.assertEqual((pad["plating"], float(pad["drill"]["round"])),
                                 ("plated_through_hole", drill))
                self.assertEqual(tuple(map(float, pad["size"])), (1.98,))

    def test_jack_slots_and_center_contact(self):
        self.read("connectors::power::gct_dcj200_10::CON_GCT_DCJ200_10_A_K1_K",
                  "DCJ200-10-A-K1-K", "20V")
        self.assertEqual((len(self.pins), self.holes), (3, []))
        self.pad("1", "CENTER", 0, -2.9, 4.5, 1.9, (3.6, 1.0))
        self.pad("2", "SPRING", 0, 3.4, 4.1, 1.9, (3.2, 1.0))
        self.pad("3", "SHUNT", 4.8, 0, 1.9, 4.1, (1.0, 3.2))

    def test_threaded_jack_hand_pattern(self):
        self.read("connectors::power::switchcraft_l712ras::CON_SWITCHCRAFT_L712RAS",
                  "L712RAS", None)
        for k, name, xy in [("C", "CENTER", (-3.3, -5.59)), ("S", "SLEEVE", (0, 0)),
                            ("SN", "SHUNT", (3.3, -5.59))]:
            point = self.lands[k]
            self.assertEqual(self.pins[k], name)
            self.assertEqual((float(point["x"]), float(point["y"])), xy)
            pad = self.items[point["pad"]]["pad"]
            self.assertEqual(float(pad["drill"]["round"]), 1.70)
            self.assertEqual(tuple(map(float, pad["size"])), (2.85,))

    def test_ph_top_entry_component_view_and_independent_tabs(self):
        # JST PH pp. 2 and 4, rotated 180 degrees to bring circuit 1 to the left.
        self.read("connectors::wire_to_board::jst_b3b_ph_sm4::CON_JST_B3B_PH_SM4_TB", "B3B-PH-SM4-TB", "100V")
        self.assertEqual((len(self.lands), self.holes), (5, []))
        for i, x in enumerate((-2, 0, 2), 1):
            self.pad(str(i), f"P{i}", x, 2.25, 1, 5.5)
        for number, name, x in (("MP1", "TAB_L", -4.4), ("MP2", "TAB_R", 4.4)):
            self.pad(number, name, x, 0, 1.6, 3)
            self.assertEqual(self.roles[name], ("optional", "passive"))

    def test_df40_opposing_rows_stack_variants_and_stencils(self):
        # DF40 catalogue pp. 8-11, 14. Odd pins face each other after the
        # socket board flips about X. Stack variants need distinct models
        # even where the exposed land geometry is identical.
        stacks = {
            40: ("DF40C", "DF40C(2.0)", "DF40HC(4.0)"),
            60: ("DF40HC(4.0)",),
            70: ("DF40C(2.0)", "DF40HC(3.0)"),
            80: ("DF40HC(3.0)",),
        }
        for count, edge in ((40, 3.8), (60, 5.8), (70, 6.8), (80, 7.8)):
            variants = [(prefix, "DS") for prefix in stacks[count]]
            if count != 80:
                variants.append(("DF40C", "DP"))
            for prefix, side in variants:
                mpn = f"{prefix}-{count}{side}-0.4V(51)"
                with self.subTest(mpn=mpn):
                    series = prefix.replace("(", "_").replace(".", "P").rstrip(")")
                    stem = f"connectors::board_to_board::hirose_df40_{count}{side.lower()}::"
                    name = f"HIROSE_{series}_{count}{side}_0P4V"
                    self.read(stem + "CON_" + name, mpn, "30V")
                    primary = self.items[stem + "CON_" + name]["part"]["primary"]
                    self.assertEqual(primary["footprint"], stem + "FP_" + name)
                    plug = side == "DP"
                    self.assertEqual((len(self.lands), self.holes), (count + (4 if plug else 0), []))
                    y1, w, h = (-1.355, .23, .66) if plug else (1.54, .20, .70)
                    for i in range(1, count + 1):
                        x = -edge + .4 * ((i - 1) // 2)
                        pin = self.pad(str(i), f"P{i}", x, y1 if i % 2 else -y1, w, h)
                        opening = tuple(map(float, pin["paste"]["rect"]))
                        self.assertEqual(opening, (.21, .48) if plug else (.20, .56))
                    if plug:
                        # Four distinct fittings, 0.475 mm beyond the outer columns.
                        for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)), 1):
                            tab = self.pad(f"MP{i}", f"NC_MP{i}", sx * (edge + .475), sy * 1.355, .35, .66)
                            self.assertEqual(self.roles[f"NC_MP{i}"], ("optional", "passive"))
                            self.assertEqual(tuple(map(float, tab["paste"]["rect"])), (.30, .616))

    def test_bm28_power_feet_and_opposing_rows(self):
        # BM28 pp. 2, 4–6. Each end has one power contact with two tails.
        for side, y1, height, xpow, ypow, wpow, hpow, paste_h in (
            ("DP", .5925, .615, 3.915, .325, .52, .4, .32),
            ("DS", -.785, .33, 4.03, -.745, .53, .31, .31),
        ):
            stem = f"connectors::board_to_board::hirose_bm28_40{side.lower()}::"
            self.read(stem + f"CON_HIROSE_BM28B0P6_40{side}_2_0P35V",
                      f"BM28B0.6-40{side}/2-0.35V(51)", "30V")
            self.assertEqual((len(self.lands), self.holes), (44, []))
            for i in range(1, 41):
                x = -3.325 + .35 * ((i - 1) // 2)
                signal = self.pad(str(i), f"P{i}", x, y1 if i % 2 else -y1, .18, height)
                self.assertEqual(tuple(map(float, signal["paste"]["rect"])), (.18, height))
            for number, name, x in ((41, "PWR_L", -xpow), (43, "PWR_R", xpow)):
                self.assertEqual(self.roles[name], ("optional", "passive"))
                for j, y in enumerate((ypow, -ypow)):
                    power = self.pad(str(number + j), name, x, y, wpow, hpow)
                    self.assertEqual(tuple(map(float, power["paste"]["rect"])), (wpow, paste_h))

    def test_smc_legacy_bracket_gaps_and_reversed_plug_row(self):
        # ERNI E 074473, editions 2, 7 and 8. Blank holes are locating holes.
        for mpn, count, span, tab_h in (
            ("064317", 26, 19.66, 2.5), ("064318", 12, 10.77, 2.5),
            ("064321", 12, 10.77, 2.5), ("124044", 26, 19.66, 2.5),
            ("154805", 12, 10.77, 2.5), ("204763", 26, 19.66, 2.7),
            ("354071", 20, 15.85, 2.7),
            ("244836", 12, 10.77, 2.5),  # individual drawing, index e
            ("254415", 20, 15.85, 2.7), ("254587", 16, 13.31, 2.5),
            ("254588", 20, 15.85, 2.5),
        ):
            self.read(f"connectors::board_to_board::erni_smc_{mpn}::CON_ERNI_SMC_{mpn}", mpn, None)
            self.assertEqual((len(self.lands), len(self.holes)), (count + 4, 2))
            for hole, x in zip(sorted(self.holes, key=lambda h: float(h["x"])), (-span / 2, span / 2)):
                self.assertEqual((hole["shape"], hole["plating"]), ("circle", "non_plated"))
                self.assertEqual((float(hole["x"]), float(hole["y"]), float(hole["diameter"])), (x, 0, 1.6))
            ay = 2.75 if mpn in ("064321", "244836", "254415", "254587", "254588") else -2.75
            for row, y in (("A", ay), ("B", -ay)):
                for j in range(count // 2):
                    number = f"{row}{j + 1}"
                    self.pad(number, number, span / 2 - 2.21 - 1.27 * j, y, .8, 1.1)
            for i, (dx, dy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)), 1):
                self.pad(f"MP{i}", f"NC_MP{i}", dx * (span / 2 + .3), dy * (3.8 - tab_h / 2), 1.2, tab_h)

    def test_vertical_molex_flex_uses_six_staggered_plated_holes(self):
        # 520301000 sheet 2, mounting side. The stagger is twice the signal pitch.
        self.read("connectors::fpc::molex_52030_0629::CON_MOLEX_52030_0629", "52030-0629", None)
        self.assertEqual((len(self.lands), self.holes), (6, []))
        for i in range(1, 7):
            entry = self.lands[str(i)]
            pad = self.items[entry["pad"]]["pad"]
            self.assertEqual(self.pins[str(i)], f"P{i}")
            self.assertEqual((float(entry["x"]), float(entry["y"])), (i - 3.5, 1 if i % 2 else -1))
            self.assertEqual((pad["shape"], pad["plating"]), ("circle", "plated_through_hole"))
            self.assertEqual(tuple(map(float, pad["size"])), (1.4,))
            self.assertEqual(float(pad["drill"]["round"]), .70)

    def test_fpc_nine_lead_non_zif_and_dual_foot_zif(self):
        # MX01 G-35. The odd row has one more pin.
        self.read("connectors::fpc::molex_52806_0910::CON_MOLEX_52806_0910", "52806-0910", None)
        self.assertEqual(len(self.lands), 9)
        for i in range(1, 10):
            p = self.lands[str(i)]
            self.assertEqual(self.pins[str(i)], f"P{i}")
            self.assertEqual((float(p["x"]), float(p["y"])), (i - 5, 1 if i % 2 else -1))
            self.assertEqual(float(self.items[p["pad"]]["pad"]["drill"]["round"]), .70)
        # SD-52610-041, section E-E. One stamped terminal spans both rows.
        self.read("connectors::fpc::molex_52610_0871::CON_MOLEX_52610_0871", "52610-0871", None)
        self.assertEqual((len(self.lands), len(self.roles)), (16, 8))
        for i in range(1, 9):
            self.pad(f"A{i}", f"P{i}", i - 4.5, -1.825, .60, 1.85)
            self.pad(f"B{i}", f"P{i}", i - 4.5, 1.925, .60, 1.65)

    def test_te_top_contact_uses_the_84953_board_view(self):
        # Tyco 1-1773440-6 p. 10. Tab edges are 1.65 and 4.33 beyond the last centre.
        self.read("connectors::fpc::te_2_84953_0::CON_TE_2_84953_0", "2-84953-0", None)
        self.assertEqual(len(self.lands), 22)
        for i in range(1, 21):
            self.pad(str(i), f"P{i}", i - 10.5, -1., .61, 2.)
        self.pad("MP1", "TAB_R", 12.49, 1.8, 2.68, 3.6)
        self.pad("MP2", "TAB_L", -12.49, 1.8, 2.68, 3.6)

    def test_la75_odd_layout_and_fd19_nails(self):
        # 5047541000 sheet 2 and 5051101000-SD sheet 4.
        self.read("connectors::fpc::molex_5047540700::CON_MOLEX_5047540700", "5047540700", None)
        self.assertEqual(len(self.lands), 9)
        for i in range(1, 8):
            y, h, paste = (1.305, .54, .432) if i % 2 else (-1.310, .53, .424)
            p = self.pad(str(i), f"P{i}", (i - 4) * .30, y, .22, h)
            self.assertEqual(tuple(map(float, p["paste"]["rect"])), (.22, paste))
        self.pad("MP1", "TAB_L", -1.30, 1.305, .22, .54)
        self.pad("MP2", "TAB_R", 1.30, 1.305, .22, .54)
        self.read("connectors::fpc::molex_505110_4091::CON_MOLEX_505110_4091", "505110-4091", None)
        self.assertEqual(len(self.lands), 42)
        for i in range(1, 41):
            self.pad(str(i), f"P{i}", .5 * i - 10.25, 0, .30, 1.00)
        self.pad("MP1", "TAB_L", -12.05, 2.70, 2, 1.30)
        self.pad("MP2", "TAB_R", 12.05, 2.70, 2, 1.30)

    def test_fd4p_signal_order_nails_and_screen_area(self):
        # Molex 2203631000-SD A, sheets 1 and 3. Viewed from above with
        # the cable at +Y, this family numbers from the right by convention.
        for mpn, count, span in (("2203630800", 80, 31.6), ("2203631200", 120, 47.6)):
            with self.subTest(mpn=mpn):
                self.read(f"connectors::fpc::molex_{mpn}::CON_MOLEX_{mpn}", mpn, "50V")
                self.assertEqual((len(self.lands), self.holes), (count + 2, []))
                for i in range(count):
                    label = f"P{i + 1}"
                    self.assertEqual(self.roles[label], ("optional", "bidirectional"))
                    p = self.pad(str(i + 1), label, span / 2 - .40 * i, 0, .25, 1.10)
                    self.assertEqual(tuple(map(float, p["paste"]["rect"])), (.20, 1.10))
                for key, label, sign in (("MP1", "TAB_R", 1), ("MP2", "TAB_L", -1)):
                    self.assertEqual(self.roles[label], ("optional", "passive"))
                    x = sign * (span / 2 + (1.65 + 3.65) / 2)
                    y = 1.10 / 2 + 1.55 + 1.30 / 2
                    p = self.pad(key, label, x, y, 2.00, 1.30)
                    self.assertEqual(tuple(map(float, p["paste"]["rect"])), (1.60, 1.30))

    def test_fd4p_envelope_includes_feet_and_closed_height_tolerance(self):
        # The signal toe is 0.40 behind the shoulder. The model coordinate
        # system has Y opposite to the library's positive-down board view.
        for mpn, housing in (("2203630800", 37.5), ("2203631200", 53.5)):
            with self.subTest(mpn=mpn):
                model = check_models.ROOT / "lib/connectors/models" / f"FP_MOLEX_{mpn}.step"
                x = housing / 2 + .40
                toe = 1.10 / 2 - .30 - .40
                expected = (-x, x, -(toe + 5.30), -toe, 0, 2.00 + .20)
                for got, wanted in zip(check_models.step_bbox(model), expected, strict=True):
                    self.assertAlmostEqual(got, wanted)

    def test_one_touch_order_code_selects_orientation_shield_and_stencil(self):
        # 2004851400 C, 1600 F and 1700 C. Only the last uses split nails.
        for group, count in ((4, 10), (4, 30), (4, 40), (4, 50), (6, 80), (7, 10), (7, 80)):
            code = f"2004850{group}{count}"
            self.read(f"connectors::fpc::molex_{code}::CON_MOLEX_{code}", code, None)
            self.assertEqual(len(self.lands), count + {4: 2, 6: 4, 7: 6}[group])
            x = (count - 1) * .25
            y, h, aperture = (-1.46, 1.60, 1.28) if group == 7 else (-1.825, 1.20, .96)
            for i in range(1, count + 1):
                p = self.pad(str(i), f"P{i}", x - .5 * (i - 1), y, .30, h)
                self.assertEqual(tuple(map(float, p["paste"]["rect"])), (.30, aperture))
            for j, flank, sign in ((1, "TAB_R", 1), (2, "TAB_L", -1)):
                if group != 4:
                    self.pad(f"G{j}", "SHIELD", sign * (x + .5), y, .30, h)
                if group == 7:
                    for suffix, cy in (("A", -.90), ("B", .90)):
                        self.pad(f"MP{j}{suffix}", flank, sign * (x + 4.525), cy, 1.55, 1.50)
                else:
                    self.pad(f"MP{j}", flank, sign * (x + 4.65), 1.825, 1.50, 2.)

    def test_staggered_fpc_odd_and_even_rows(self):
        # Component-side drawings. Each row lists first X, X increment per
        # contact, then independent odd and even Y, depth and aperture size.
        for model, mpn, count, x1, dx, width, odd, even, tab in (
            ("hirose_fh26w_31", "FH26W-31S-0.3SHW(60)", 31, -4.5, .30, .30,
             (1.40, .8, .23, .65), (-1.475, .65, .23, .55), (5.2, 1.125, .4, .95)),
            ("hirose_fh43b_71", "FH43B-71S-0.2SHW(10)", 71, -7, .20, .20,
             (1.15, .87, .18, .68), (-1.26, .65, .18, .55), (7.685, 1.115, .4, .90)),
            ("hirose_fh58m_7", "FH58M-7S-0.25SHW", 7, .75, -.25, .25,
             (1.25, .65, .23, .52), (-1.25, .65, .23, .56), (1.26, 1.25, .27, .65)),
            ("panasonic_ayf333335", "AYF333335", 33, -4.8, .30, .23,
             (1.355, .44, .22, .44), (-1.405, .34, .22, .34), None),
        ):
            symbol = mpn.split("(")[0].replace("-", "_").replace(".", "P")
            vendor = model.split("_")[0].upper()
            self.read(f"connectors::fpc::{model}::CON_{vendor}_{symbol}", mpn, "30V" if tab else "50V")
            self.assertEqual((len(self.lands), self.holes), (count + (2 if tab else 0), []))
            for i in range(1, count + 1):
                y, h, pw, ph = odd if i % 2 else even
                x = x1 + (i - 1) * dx
                self.pad(str(i), f"P{i}", x, y, width, h)
                foil_y = y
                if model == "hirose_fh43b_71":
                    foil_y = 1.245 if i % 2 else -1.310
                self.stencil(str(i), x, foil_y, pw, ph)
            if tab:
                tx, y, w, h = tab
                for i, x in enumerate((-tx, tx), 1):
                    self.pad(f"MP{i}", f"NC_MP{i}", x, y, w, h)
                    if model == "hirose_fh43b_71":
                        self.stencil(f"MP{i}", -7.735 if i == 1 else 7.735, 1.225, .30, .68)

    def test_40_way_flex_shield_and_tab_variants(self):
        self.read("connectors::fpc::hirose_fh48_40::CON_HIROSE_FH48_40S_0P5SV", "FH48-40S-0.5SV", "50V")
        self.assertEqual(len(self.lands), 48)
        for i in range(40):
            self.pad(str(i + 1), f"P{i + 1}", 9.75 - i * .5, 1.785, .30, 1.63)
        for i in range(8):
            self.pad(f"G{i + 1}", "SHIELD", 8.75 - 2.5 * i, -2, .30, 1.20)
        for suffix, mpn, x1, opening, foil_y in (
            ("hirose_fh34srj_40::CON_HIROSE_FH34SRJ_40S_0P5SH", "FH34SRJ-40S-0.5SH(50)", -10.75, .65, -1.325),
            ("panasonic_ayf534035::CON_PANASONIC_AYF534035", "AYF534035", 10.75, .31, -1.295),
        ):
            self.read("connectors::fpc::" + suffix, mpn, "50V")
            self.assertEqual(len(self.lands), 42)
            for i in range(40):
                x = 9.75 - i * .5
                self.pad(str(i + 1), f"P{i + 1}", x, -1.25, .30, .8)
                self.stencil(str(i + 1), x, foil_y, .25, opening)
            for j, x in enumerate((x1, -x1), 1):
                self.pad(f"MP{j}", f"NC_MP{j}", x, 1.25, .4, .8)
                self.stencil(f"MP{j}", x, 1.25, .4, .8)

    def test_a4s_60_mate_and_corner_cuts(self):
        # ACCTB7E pp. 4, 7. Reflect X on the second board. Socket Y/Z
        # solder feet are the two ends of the same stamped fitting.
        for socket, mpn in ((True, "AXE560127"), (False, "AXE660124")):
            self.read(f"connectors::board_to_board::panasonic_{mpn.lower()}::CON_PANASONIC_{mpn}", mpn, "60V")
            self.assertEqual(len(self.lands), 64)
            sign = 1 if socket else -1
            for i in range(60):
                x = sign * (-5.8 + .4 * (i // 2))
                y = (1.20 if socket else .875) * (-1 if i % 2 else 1)
                self.pad(str(i + 1), f"P{i + 1}", x, y, .23, .5 if socket else .65)
                foil_y = (1.20 if socket else .890) * (-1 if i % 2 else 1)
                self.stencil(str(i + 1), x, foil_y, .20, .40 if socket else .52)
            for i, (dx, dy) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1)), 1):
                if socket:
                    name = "NC_BRACKET_L" if dx < 0 else "NC_BRACKET_R"
                    # 1.45 to the *outer edge* from the last contact.
                    # C/2 = 6.70 on p. 4 locates metal only.
                    x_land = 11.60 / 2 + 1.45 - .90 / 2
                    p = self.pad(f"MP{i}", name, dx * x_land, dy * .99, .9, .92)
                    corner = ("bottom" if dy > 0 else "top") + ("_right" if dx > 0 else "_left")
                    self.assertEqual(p["chamfer"], {"corner": corner, "cut": "0.3"})
                    self.stencil(f"MP{i}", dx * x_land, dy * 1.125, .9, .65)
                else:
                    self.pad(f"MP{i}", f"NC_MP{i}", -dx * 6.6, dy * .565, .45, .53)
                    self.stencil(f"MP{i}", -dx * 6.6, dy * .565, .45, .53)

    def test_vertical_component_side_and_asymmetric_pegs(self):
        # USB4120 B sheet 2. The underside view on sheet 1 reverses the rows.
        self.read("usb::connectors::gct_usb4120::USB_C_GCT_USB4120_03_C", "USB4120-03-C", "48V")
        for row, sign, cc, sbu in (("A", 1, "CC1", "SBU1"), ("B", -1, "CC2", "SBU2")):
            for pin, name, x in [(1, "GND", -2.75), (4, "VBUS", -1.25), (5, cc, -.75), (6, "DP", -.25),
                                 (7, "DN", .25), (8, sbu, .75), (9, "VBUS", 1.25), (12, "GND", 2.75)]:
                self.pad(row + str(pin), name, sign * x, -sign * .865, .30, .87)
        self.assertEqual(len(self.lands), 20)
        for name in ("DP", "DN"):
            self.assertEqual(self.roles[name], ("required", "bidirectional"))
        for name in ("CC1", "CC2"):
            self.assertEqual(self.roles[name], ("required", "passive"))
        for name in ("SBU1", "SBU2"):
            self.assertEqual(self.roles[name], ("optional", "passive"))
        for i in range(4):
            self.pad(f"SH{i + 1}", "SHIELD", (-2.4, 2.4)[i % 2], (-2.15, 2.15)[i // 2],
                     1.35, 1.10, (.85, .60))
        left, right = sorted(self.holes, key=lambda h: float(h["x"]))
        for hole, x in ((left, -3.75), (right, 3.75)):
            self.assertEqual((float(hole["x"]), float(hole["y"]), hole["plating"]), (x, 0, "non_plated"))
        self.assertEqual((left["shape"], float(left["diameter"])), ("circle", .52))
        self.assertEqual((right["shape"], tuple(map(float, right["size"]))), ("oval", (.72, .52)))

    def test_power_only_contact_widths_and_mounting(self):
        # USB4135 A2 sheet 1 and UJC rev 1.01 p. 3. The two CC pins are separate.
        for gct, module, code, y, rating in (
                (True, "gct_usb4135::USB_C_GCT_USB4135_GF_A", "USB4135-GF-A", -6.485, "48V"),
                (False, "same_sky_ujc_p6::USB_C_UJC_H_G_SMT_2_P6_TR", "UJC-H-G-SMT-2-P6-TR", -6.48, "30V")):
            with self.subTest(code=code):
                self.read("usb::connectors::" + module, code, rating)
                self.assertEqual(set(self.roles), {"GND", "VBUS", "CC1", "CC2", "SHIELD"})
                self.assertEqual(set(self.roles.values()), {("required", "passive")})
                self.assertEqual((len(self.lands), self.holes), (10, []))
                for pin, name, x, width in (("B12", "GND", -2.75, .80), ("B9", "VBUS", -1.52, .76),
                                            ("A5", "CC1", -.50, .70), ("B5", "CC2", .50, .70),
                                            ("A9", "VBUS", 1.52, .76), ("A12", "GND", 2.75, .80)):
                    self.pad(pin, name, x, y, width, 1.20)
                for i in range(4):
                    pin, sign, row = "SH" + str(i + 1), (-1, 1)[i % 2], i // 2
                    if gct:
                        self.pad(pin, "SHIELD", sign * 5.125, (-6.43, -2.85)[row], 1.80, (1.35, 1.50)[row])
                    else:
                        self.pad(pin, "SHIELD", sign * 4.32, (-6.40, -2.60)[row], 1.10, 1.70, (.60, 1.20))

    def test_card_detect_is_independent_from_dat3(self):
        self.read("connectors::memory::attend_112a::MICROSD_ATTEND_112A_TAAR_R03", "112A-TAAR-R03", "100V")
        self.assertEqual(len(self.lands), 14)
        self.assertEqual(self.roles["DETECT"], ("optional", "passive"))
        self.assertEqual(self.roles["DAT3"], ("optional", "bidirectional"))
        self.assertEqual(self.roles["DAT0"], ("required", "bidirectional"))
        self.assertEqual(self.roles["CLK"], ("required", "input"))
        for i, name in enumerate(("DAT2", "DAT3", "CMD", "VDD", "CLK", "GND", "DAT0", "DAT1"), 1):
            self.pad(str(i), name, 3.85 - (i - 1) * 1.1, {2: -.4, 4: .2, 6: .2}.get(i, 0), .7, 1.5)
        for i, pin in enumerate(("S1", "G1", "S2", "G2")):
            self.pad(pin, "DETECT" if pin.startswith("S") else "SHIELD", -3.02 + i * 2.85, -10.4, 1.8, 1.2)
        self.pad("G3", "SHIELD", -4.62, 2.85, 1.4, 1.9)
        self.pad("G4", "SHIELD", 8.53, 3.85, 1.4, 1.9)

    def test_hinged_socket_has_its_own_detect_land(self):
        self.read("connectors::memory::hirose_dm3cs_sf::CON_HRS_DM3CS_SF", "DM3CS-SF", "125V")
        self.assertEqual(len(self.pins), 13)
        self.pad("DET", "DETECT", 4.85, .6, 1.2, 1.2)
        self.pad("G4", "SHIELD", 1.8, .7, 2.7, 1.4)
        self.pad("G3", "SHIELD", -3.1, .7, 2.7, 1.4)
        self.pad("G1", "SHIELD", -6.6, 12.9, 1, 2.6)
        self.pad("G2", "SHIELD", 6.75, 12.9, 1.5, 2.6)
        for i, signal in enumerate(("DAT2", "DAT3", "CMD", "VDD", "CLK", "GND", "DAT0", "DAT1")):
            self.pad(str(i + 1), signal, 3.2 - 1.1 * i, 13.4, .7, 2)

    def test_reverse_socket_switch_has_two_floating_contacts(self):
        self.read("connectors::memory::hirose_dm3bt_dsf_pejs::CON_HRS_DM3BT_DSF_PEJS",
                  "DM3BT-DSF-PEJS", "125V")
        self.assertEqual(len(self.pins), 14)
        self.pad("1", "DAT2", -3.2, -.7, .7, 1.4)
        self.pad("8", "DAT1", 4.5, -.7, .7, 1.4)
        self.pad("B", "DETECT_B", 5.45, -.8, .7, 1.2)
        self.pad("A", "DETECT_A", 6.3, 9.7, 1.2, .8)
        self.pad("G2", "SHIELD", 6.3, 3.5, 1.2, 1.2)
        corner = self.items[self.lands["G4"]["pad"]]["pad"]
        self.assertEqual(self.pins["G4"], "SHIELD")
        self.assertEqual(corner["shape"], "polygon")
        self.assertEqual(len(corner["vertices"]), 7)

    def test_molex_tfr_header_separates_card_data_shell_and_switch(self):
        self.read("connectors::memory::molex_47309_2651::CON_MOLEX_47309_2651",
                  "47309-2651", "5V")
        self.assertEqual((len(self.lands), self.holes), (12, []))
        signals = ("DAT2", "DAT3", "CMD", "VDD", "CLK", "GND", "DAT0", "DAT1")
        for i, signal in enumerate(signals):
            self.pad(str(i + 1), signal, 3.85 - 1.1 * i, 0, .6, 1.25)
        self.pad("G1", "SHIELD", -5, 2.48, 1.2, 3.79)
        self.pad("G2", "SHIELD", 5.475, 1.725, 1.45, 1.4)
        self.pad("G3", "POL", 5.7, 2.975, 1, .6)
        self.pad("G4", "DETECT", 4.775, 3.95, .95, .85)
        for pin in ("POL", "DETECT"):
            self.assertEqual(self.roles[pin], ("optional", "passive"))

    def test_card_lever_goes_to_vss_while_detect_is_separate(self):
        self.read("connectors::memory::molex_502570_0893::CON_MOLEX_502570_0893",
                  "502570-0893", None)
        self.assertEqual(len(self.pins), 14)
        self.pad("LEVER", "GND", 5.425, 6.85, 1.15, 1.5)
        self.pad("6", "GND", 1.65, 0, .8, 1.5)
        self.pad("DET", "DETECT", -1.75, 11.575, 1.5, 1.15)
        self.pad("G4", "SHIELD", 4.85, 11.575, 1.5, 1.15)
        self.pad("1", "DAT2", -3.85, 0, .8, 1.5)
        self.pad("8", "DAT1", 3.85, 0, .8, 1.5)

    def test_flex_weld_tabs_are_not_signal_pins(self):
        for n in (10, 20, 40, 50):
            path = f"connectors::fpc::samtec_zf5s_{n}::CON_SAMTEC_ZF5S_{n}_01_T_WT"
            self.read(path, f"ZF5S-{n}-01-T-WT", "276V")
            self.assertEqual(len(self.lands), n + 2)
            for i in range(1, n + 1):
                self.pad(str(i), f"P{i}", (2 * i - n - 1) / 4, -1.98, .30, 1.60)
                self.assertEqual(self.roles[f"P{i}"], ("optional", "bidirectional"))
            self.pad("WT1", "TAB_L", -(n / 4 + 1.397), 0, 2.24, 3.12)
            self.pad("WT2", "TAB_R", n / 4 + 1.397, 0, 2.24, 3.12)
            for name in ("TAB_L", "TAB_R"):
                self.assertEqual(self.roles[name], ("optional", "passive"))

    def test_spring_alignment_posts_are_on_opposite_sides(self):
        # SEI assembly AJ Figs. 1, 3 and 4 and PCB layout D sheet 1.
        for n, side in ((20, "AT"), (25, "AB")):
            code = f"SEI-1{n}-02-G-S-{side}"
            path = f"connectors::headers::samtec_sei_{n}_{side.lower()}::CON_SAMTEC_{code.replace('-', '_')}"
            with self.subTest(mpn=code):
                self.read(path, code, "354V")
                self.assertEqual(len(self.lands), n)
                for i in range(n):
                    self.pad(str(i + 1), f"P{i + 1}", i - (n - 1) / 2, 5.84 - 1.35 / 2, .56, 1.35)
                self.assertEqual(len(self.holes), 0 if side == "AT" else 2)
                for hole, x in zip(sorted(self.holes, key=lambda h: float(h["x"])), (-11.5, 11.5)):
                    self.assertEqual((hole["plating"], hole["shape"]), ("non_plated", "circle"))
                    self.assertEqual(tuple(float(hole[k]) for k in ("x", "y", "diameter")), (x, 0, .99))

    def test_dbv_not_dck_and_reel_variants_share_one_land(self):
        # SBOS351E p. 3 and 4214839/K. Both DBV and DCK have five terminals.
        for suffix in ("R", "T"):
            code = "OPA333AIDBV" + suffix
            self.read("op_amp::" + code, code, "5.5V")
            self.assertEqual(len(self.lands), 5)
            for i, (name, role, x, y) in enumerate((
                    ("OUT", "output", -1.3, -.95), ("VNEG", "power_in", -1.3, 0),
                    ("INP", "input", -1.3, .95), ("INN", "input", 1.3, .95),
                    ("VPOS", "power_in", 1.3, -.95)), 1):
                self.pad(str(i), name, x, y, 1.1, .6)
                self.assertEqual(self.roles[name], ("required", role))
            primary = self.items["op_amp::" + code]["part"]["primary"]
            self.assertEqual(primary["footprint"], "logic::SOT5P95X300X145N")

    def test_adg3301_two_domains_and_en(self):
        # Analog Devices ADG3301 Rev. 0, Table 3 and KS-6 Figure 39.
        for reel in ("REEL", "REEL7"):
            self.read("logic::ADG3301BKSZ_" + reel, "ADG3301BKSZ-" + reel, "5.5V")
            self.assertEqual(len(self.lands), 6)
            for i, (name, role, x, y) in enumerate((
                    ("VCCA", "power_in", -1, -.65), ("A", "bidirectional", -1, 0),
                    ("GND", "power_in", -1, .65), ("EN", "input", 1, .65),
                    ("Y", "bidirectional", 1, 0), ("VCCY", "power_in", 1, -.65)), 1):
                self.pad(str(i), name, x, y, .95, .40)
                self.assertEqual(self.roles[name], ("required", role))

    def test_adp150_3v3_thin_five_pin_option(self):
        # ADP150 Rev. D, Table 5 and Figure 49. Ball A2 on the WLCSP is VOUT.
        self.read("ldo::ADP150AUJZ_3V3_R7", "ADP150AUJZ-3.3-R7", "5.5V")
        self.assertEqual(len(self.lands), 5)
        for i, (name, role, x, y) in enumerate((
                ("VIN", "power_in", -1.275, -.95), ("GND", "power_in", -1.275, 0),
                ("EN", "input", -1.275, .95), ("NC", "passive", 1.275, .95),
                ("VOUT", "power_out", 1.275, -.95)), 1):
            self.pad(str(i), name, x, y, 1.05, .60)
            self.assertEqual(self.roles[name], ("optional" if name == "NC" else "required", role))

    def test_ad7415_rt5_address_pin_can_float(self):
        # AD7414/AD7415 Rev. E, Figure 5 and Tables 3 and 4.
        for packing in ("0REEL7", "0500RL7"):
            key = "temperature_sensor::AD7415ARTZ_" + packing
            self.read(key, "AD7415ARTZ-" + packing, "5.5V")
            self.assertEqual(len(self.lands), 5)
            self.assertEqual(self.items[key]["part"]["primary"]["footprint"], "logic::SOT5P95X300X145N")
            for i, (name, role, x, y) in enumerate((
                    ("AS", "input", -1.3, -.95), ("GND", "power_in", -1.3, 0),
                    ("VDD", "power_in", -1.3, .95), ("SCL", "input", 1.3, .95),
                    ("SDA", "bidirectional", 1.3, -.95)), 1):
                self.pad(str(i), name, x, y, 1.1, .60)
                self.assertEqual(self.roles[name], ("optional" if name == "AS" else "required", role))

    def test_we_tbl_7097_drill_span_is_not_the_signal_span(self):
        self.read("connectors::wire_to_board::we_691709710308::CON_WE_691709710308",
                  "691709710308", "300V")
        self.assertEqual(len(self.lands), 8)
        for i in range(1, 9):
            self.pad(str(i), f"P{i}", 5 * (i - 4.5), 0, 1.4, 4.5)
        self.assertEqual(sorted((float(h["x"]), float(h["y"]), float(h["diameter"]))
                                for h in self.holes), [(-21.3, 5.15, 1.9), (21.3, 5.15, 1.9)])

    def type_c(self, full=True, sbus=True, data=True):
        # Type-C receptacle, by physical contact. The two CC paths are independent.
        pins = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
                "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
                "A5": "CC1", "B5": "CC2"}
        if data:
            pins.update(A6="DP", B6="DP", A7="DN", B7="DN")
        if sbus:
            pins.update(A8="SBU1", B8="SBU2")
        if full:
            pins.update(A2="TX1_P", A3="TX1_N", A10="RX2_N", A11="RX2_P",
                        B2="TX2_P", B3="TX2_N", B10="RX1_N", B11="RX1_P")
        self.assertEqual({k: v for k, v in self.pins.items() if k[0] in "AB"}, pins)

    def test_te_charge_only_types_and_product_datum(self):
        self.read("usb::connectors::te_2479774_1::USB_C_TE_2479774_1", "2479774-1", "20V")
        self.assertEqual(set(self.roles), {"GND", "VBUS", "CC1", "CC2", "SHIELD"})
        self.assertEqual(set(self.roles.values()), {("required", "passive")})
        self.assertEqual((len(self.lands), self.holes), (10, []))
        # C-2479774 A, sheet 1. Product edge lies 2.60 ahead of the front pair.
        for n, role, x, w in (("B12", "GND", -2.75, .80), ("B9", "VBUS", -1.52, .76),
                              ("A5", "CC1", -.50, .70), ("B5", "CC2", .50, .70),
                              ("A9", "VBUS", 1.52, .76), ("A12", "GND", 2.75, .80)):
            self.pad(n, role, x, -3.80 / 2 - 1.08 + 1.60 / 2, w, 1.60)
        for i in range(4):
            self.pad(f"SH{i + 1}", "SHIELD", (-4.32, 4.32)[i % 2], (-1.90, 1.90)[i // 2],
                     1.10, 1.70, (.60, 1.20))

    def test_afci_10133476_mixed_solder_rows_and_locators(self):
        # 10133476 B, sheet 2. X ordinates are measured from the round peg.
        self.read("usb::connectors::afci_10133476_10001lf::USB_C_AFCI_10133476_10001LF",
                  "10133476-10001LF", "20V")
        self.type_c()
        self.assertEqual(len(self.lands), 32)
        for i in range(12):
            name = f"A{i + 1}"
            self.pad(name, self.pins[name], .85 + .50 * i - 3.60, -.56, .30, .90)
        for y, contacts in (
            (.65, {12: .80, 9: 2.40, 7: 3.20, 6: 4.00, 4: 4.80, 1: 6.40}),
            (1.35, {11: 1.20, 10: 2.00, 8: 2.80, 5: 4.40, 3: 5.20, 2: 6.00}),
        ):
            for i, x in contacts.items():
                land = self.lands[f"B{i}"]
                self.assertAlmostEqual(float(land["x"]), x - 3.60)
                self.assertEqual(float(land["y"]), y)
                d = self.items[land["pad"]]["pad"]
                self.assertEqual((d["shape"], d["layer"], d["plating"]),
                                 ("circle", "through_all", "plated_through_hole"))
                self.assertEqual((float(d["size"][0]), float(d["drill"]["round"])), (.65, .40))
        for n, x in enumerate((.23, 2.35, 4.85, 6.97), 5):
            self.pad(f"SH{n}", "SHIELD", x - 3.60, -1.55, .50, .30)
        for n, (x, y) in enumerate(((-.53, 1.25), (7.73, 1.25), (-.89, 7.20), (8.09, 7.20)), 1):
            self.pad(f"SH{n}", "SHIELD", x - 3.60, y, 1., 1.60, (.50, 1.10))
        left, right = sorted(self.holes, key=lambda h: float(h["x"]))
        for h, x in ((left, -3.60), (right, 3.60)):
            self.assertEqual((float(h["x"]), float(h["y"]), h["plating"]), (x, 0, "non_plated"))
        self.assertEqual((left["shape"], float(left["diameter"])), ("circle", .65))
        self.assertEqual((right["shape"], tuple(map(float, right["size"]))), ("oval", (.95, .65)))

    def test_molex_upright_usb2_contact_stagger(self):
        self.read("usb::connectors::molex_216989_0001::USB_C_MOLEX_216989_0001", "216989-0001", None)
        self._upright_usb2_contact_stagger()

    def test_kycon_flag_a3_contact_stagger(self):
        self.read("usb::connectors::kycon_kusbx_sl_cs1n14_b::USB_C_KYCON_KUSBX_SL_CS1N14_B",
                  "KUSBX-SL-CS1N14-B", None)
        self._upright_usb2_contact_stagger()
        self.assertFalse(self.holes)

    def _upright_usb2_contact_stagger(self):
        self.type_c(full=False, sbus=False)
        self.assertEqual(len(self.lands), 18)
        for i, number in enumerate((1, 4, 5, 6, 7, 9, 12)):
            for name, x, y in ((f"A{number}", -.39, 2.45 - .9 * i),
                               (f"B{number}", .39, -2.5 + .9 * i)):
                p = self.lands[name]
                self.assertAlmostEqual(float(p["x"]), x)
                self.assertAlmostEqual(float(p["y"]), y)
                d = self.items[p["pad"]]["pad"]
                self.assertEqual((d["shape"], d["layer"], d["plating"]),
                                 ("circle", "through_all", "plated_through_hole"))
                self.assertEqual((float(d["size"][0]), float(d["drill"]["round"])), (.6, .4))
        for i, (x, y) in enumerate(((-1.43, -2.4), (1.43, -2.4), (-1.43, 2.4), (1.43, 2.4)), 1):
            self.pad(f"SH{i}", "SHIELD", x, y, .9, 1.9, (.6, 1.6))

    def test_molex_top_mount_usb3_distinct_rows_and_offset_slots(self):
        for mpn, y_a, blade, width in (("1054500101", -5.77, 3.1, 1), ("2012670005", -6.17, 3.05, .9)):
            self.read(f"usb::connectors::molex_{mpn}::USB_C_MOLEX_{mpn}", mpn, None)
            self.type_c()
            self.assertEqual(len(self.lands), 28)
            for i in range(1, 13):
                a, b = f"A{i}", f"B{i}"
                self.pad(a, self.pins[a], .5 * (i - (7 if i < 7 else 6)), y_a, .3, .7)
                if i in (1, 12):
                    self.pad(b, "GND", blade if i == 1 else -blade, -4.47, width, .7)
                else:
                    self.pad(b, self.pins[b], .5 * (6.5 - i), -4.47, .3, .7)
            for i, side in enumerate((-1, 1), 1):
                self.pad(f"SH{i}", "SHIELD", side * 4.32, -5.36, 1.1, 2.1, (.6, 1.6))
                tag = f"SH{i + 2}"
                if mpn == "1054500101":
                    self.pad(tag, "SHIELD", side * 4.32, 0, 1.1, 2.6, (.6, 2.1))
                    continue
                # 2012670005 drawing sheet 2. The drill is 0.50 ahead of the copper center.
                p = self.lands[tag]
                self.assertEqual(self.pins[tag], "SHIELD")
                self.assertEqual((float(p["x"]), float(p["y"])), (side * 4.62, 0))
                d = self.items[p["pad"]]["pad"]
                self.assertEqual(d["shape"], "polygon")
                self.assertEqual(tuple(map(float, d["drill"]["slot"])), (.6, 2.1))
                xs, ys = zip(*[(float(x), float(y)) for x, y in d["vertices"]])
                self.assertEqual((min(xs), max(xs), min(ys), max(ys)), (-.55, .55, -2.3, 1.3))

    def test_fci_10132328_connected_ground_option_with_six_inner_feet(self):
        self.read("usb::connectors::afci_10132328_10011lf::USB_C_AFCI_10132328_10011LF",
                  "10132328-10011LF", None)
        self.type_c()
        self.assertEqual((len(self.lands), len(self.holes)), (38, 2))
        for i in range(1, 13):
            a, b = f"A{i}", f"B{i}"
            self.pad(a, self.pins[a], (i - 6.5) * .5, -.83, .3, .85)
            self.pad(b, self.pins[b], (6.5 - i) * .5, .83, .3, .85)
        for i, x in enumerate((-1.2, 0, 1.2), 5):
            self.pad(f"SH{i}", "SHIELD", x, -2.15, .82, .55)
            self.pad(f"SH{i + 3}", "SHIELD", x, 2.15, .82, .55)
        for i, (x, y) in enumerate(((-3.77, -1), (3.77, 1), (-3.77, 1), (3.77, -1)), 11):
            p = self.lands[f"SH{i}"]
            self.assertEqual((float(p["x"]), float(p["y"])), (x, y))
            self.assertEqual(self.pins[f"SH{i}"], "SHIELD")
            vertices = self.items[p["pad"]]["pad"]["vertices"]
            self.assertEqual(len(vertices), 4)
            # At NW and SE the long side slopes up to the right in the top view.
            (a, b), (c, d) = [[float(t) for t in pair] for pair in vertices[:2]]
            self.assertAlmostEqual(abs(c - a), .80046, places=5)
            self.assertAlmostEqual(abs(d - b), .64820, places=5)
            self.assertLess(x * y * (c - a) * (d - b), 0)

    def test_wurth_usb_c_same_pattern_distinct_board_thickness_options(self):
        for code in ("632723100011", "632723300011"):
            name = f"usb::connectors::we_632723::USB_C_WE_{code}"
            self.read(name, code, "20V")
            self.type_c()
            self.assertEqual(len(self.pins), 32)
            footprint = self.items[name]["part"]["primary"]["footprint"]
            self.assertEqual(footprint, "usb::connectors::we_632723::FP_USB_C_WE_632723")
            for i in range(1, 13):
                self.pad(f"A{i}", self.pins[f"A{i}"], (i - 6.5) * .5, -10.58, .3, 1.2)
            for y, row in ((-9.33, ("B12", "G2", "B9", "B7", "B6", "B4", "G1", "B1")),
                           (-8.63, ("B11", "B10", "B8", "", "B5", "B3", "B2"))):
                for i, k in enumerate(row):
                    if not k:
                        continue
                    p = self.lands[k]
                    self.assertAlmostEqual(float(p["x"]), .8 * (i - (len(row) - 1) / 2))
                    self.assertAlmostEqual(float(p["y"]), y)
                    dim = self.items[p["pad"]]["pad"]
                    self.assertEqual((float(dim["size"][0]), float(dim["drill"]["round"])), (.65, .4))
            for k in ("G1", "G2"):
                self.assertEqual(self.pins[k], "MIDPLATE")
            self.pad("T1", "TAB_REAR", 0, -6, .2, 1)
            self.pad("T2", "TAB_FRONT", 0, -2.9, .2, 1)
            for i, x in enumerate((-4.27, 4.27), 1):
                self.pad(f"SH{i}", "SHIELD", x, -8.18, 1, 1.6, (.6, 1.2))
                self.pad(f"SH{i + 2}", "SHIELD", x, -3.45, 1, 1.6, (.6, 1.2))

    def test_smc_154763_contacts_behind_the_locator_line(self):
        self.read("connectors::board_to_board::erni_smc_154763::CON_ERNI_SMC_154763", "154763", None)
        self.assertEqual((len(self.lands), len(self.holes)), (16, 2))
        for letter, y in (("A", -2), ("B", -3.27)):
            for j in range(6):
                key = letter + str(j + 1)
                self.pad(key, key, 3.175 - 1.27 * j, y, .8, .8)
        for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)), 1):
            self.pad(f"MP{i}", f"NC_MP{i}", sx * 5.685, sy * 2.45, 1.2, 2.7)

    def test_hirose_fh29dj_unequal_odd_and_even_lands(self):
        # EDC-355229-99-00 sheet 1 explicitly identifies contacts 1 and 2.
        self.read("connectors::fpc::hirose_fh29dj_80::CON_HIROSE_FH29DJ_80S_0P2SHW",
                  "FH29DJ-80S-0.2SHW(99)", "40V")
        self.assertEqual(len(self.pins), 82)
        for i in range(40):
            for pin, y, length in ((2 * i + 1, -2.05, .85), (2 * i + 2, 1.85, 1.25)):
                x = -7.8 + .4 * i
                self.pad(str(pin), f"P{pin}", x, y, .22, length)
                self.stencil(str(pin), x, -2.05 if pin % 2 else 2.05, .20, .85)
        for j, x in enumerate((-8.4075, 8.4075), 1):
            self.pad(f"MP{j}", f"NC_MP{j}", x, 1.655, .35, .95)
            self.stencil(f"MP{j}", x, 1.78, .25, .7)

    def test_ss65100_shield_and_locators_measure_from_the_second_row(self):
        # CT650085F B4. The 6.35 callout starts at the even row.
        self.read("connectors::modular::stewart_ss65100_038f::CON_STEWART_SS65100_038F",
                  "SS65100-038F", None)
        self.assertEqual((len(self.lands), len(self.holes)), (12, 2))

        def contact(key, pin, x, y, hole_diameter, copper):
            point = self.lands[key]
            land = self.items[point["pad"]]["pad"]
            self.assertEqual(self.pins[key], pin)
            self.assertAlmostEqual(float(point["x"]), x)
            self.assertAlmostEqual(float(point["y"]), y)
            self.assertEqual(land["plating"], "plated_through_hole")
            self.assertEqual(float(land["drill"]["round"]), hole_diameter)
            self.assertEqual(tuple(map(float, land["size"])), (copper,))

        for j in range(1, 11):
            contact(str(j), f"P{j}", (j - 5.5) * 1.27,
                    1.855 - 6.35 - (2.54 if j % 2 else 0), .89, 1.50)
        for i, (s, p) in enumerate(zip((-1, 1), self.holes), 1):
            contact(f"SH{i}", "SHIELD", s * 7.875, 1.855 - 3.89, 1.65, 2.45)
            self.assertEqual(p["plating"], "non_plated")
            self.assertEqual(tuple(float(p[k]) for k in ("x", "y", "diameter")), (s * 5.715, 1.855, 3.20))

    def test_te_1445091_hold_down_spacing_from_left_datum(self):
        # 1445091 B4, component side. Left offset 3.635 and V=13.41 both apply.
        self.read("connectors::wire_to_board::te_2_1445091_3::CON_TE_2_1445091_3",
                  "2-1445091-3", "250V")
        self.assertEqual((len(self.lands), self.holes), (5, []))
        for i, x in enumerate((3, 0, -3), 1):
            self.pad(str(i), f"P{i}", x, 0, 1.27, 2.92)
        self.pad("MP1", "NC_MP1", -3 - 3.635, 5.48, 3.43, 1.65)
        self.pad("MP2", "NC_MP2", -3 - 3.635 + 13.41, 5.48, 3.43, 1.65)

    def test_musbr_m5_vertical_ground_and_contact_rows(self):
        # P-MUSBR-M5C1-XX Rev G, sheet 2. The 18.50 span is for the
        # enclosure screws. Only the 17.00 span belongs on this PCB.
        self.read("usb::connectors::amphenol_musbrm5c1m0::USB_C_AMPHENOL_MUSBRM5C1M0", "MUSBRM5C1M0", None)
        self._musbr_rows()
        self.pad("SH1", "SHIELD", -8.5, 0, 1.15, 3.4, (.65, 2.90))
        self.pad("SH2", "SHIELD", 8.5, 0, 1.15, 3.4, (.65, 2.90))

    def _musbr_rows(self):
        self.assertEqual((len(self.lands), self.holes), (32, []))

        def contact(n, pin, x, y):
            p = self.lands[n]
            typ = self.items[p["pad"]]["pad"]
            self.assertEqual(typ["plating"], "plated_through_hole")
            self.assertEqual(typ["shape"], "circle")
            self.assertEqual(tuple(map(float, typ["size"])), (.93,))
            self.assertEqual(float(typ["drill"]["round"]), .53)
            self.assertEqual(self.pins[n], pin)
            self.assertEqual((float(p["x"]), float(p["y"])), (x, y))

        for j, x in enumerate((-4.95, -3.85, -2.75, 2.75, 3.85, 4.95), 1):
            contact(f"G{j}", "MIDPLATE", x, 0)
        for letter, xs, tx, rx, cc, sideband, side in (
            ("A", (5.725, 4.625, 3.525, 2.425, 1.675, .925), "TX1", "RX2", "CC1", "SBU1", -1),
            ("B", (5.350, 4.250, 3.150, 2.050, 1.300, .550), "TX2", "RX1", "CC2", "SBU2", 1),
        ):
            nets = ("GND", tx + "_P", tx + "_N", "VBUS", cc, "DP",
                    "DN", sideband, "VBUS", rx + "_N", rx + "_P", "GND")
            for j, name in enumerate(nets, 1):
                x = side * (xs[j - 1] if j <= 6 else -xs[12 - j])
                contact(f"{letter}{j}", name, x, side * (.525 if j in (5, 8) else 1.325))

    def test_musbr_m1_horizontal_different_stakes_and_route_strips(self):
        # P-MUSBR-M1C1-XX F. The 18.50 screw spacing is on the panel.
        self.read("usb::connectors::amphenol_musbrm1c1m0::USB_C_AMPHENOL_MUSBRM1C1M0", "MUSBRM1C1M0", None)
        self._musbr_rows()
        self.assertEqual(self.footprint["board_fit"], [
            {"kind": "inside", "dimensions": ["-10", "-2", "10", "2"]},
            {"kind": "outside", "dimensions": ["-12", "6.93", "12", "12"]},
        ])
        strips = self.footprint["keepouts"]
        self.assertEqual(len(strips), 2)
        for i, x in enumerate((-8.90, 8.90), 1):
            self.pad(f"SH{i}", "SHIELD", x, 0, 1.35, 3.55, (.95, 3.15))
            zone = strips[i - 1]
            self.assertEqual(zone["layers"], "mounting_side")
            self.assertEqual(set(zone["prohibits"]), {"tracks", "vias", "copper_pours"})
            cx, cy = map(float, zone["region"]["at"])
            w, h = map(float, zone["region"]["size"])
            self.assertEqual((cx, w), (x, 1.35))
            self.assertAlmostEqual(cy - h / 2, -2.50)
            self.assertAlmostEqual(cy + h / 2, 6.93)

    def _recess(self, thicknesses, w, y, front):
        self.type_c()
        self.assertEqual((len(self.lands), self.holes), (28, []))
        rules = self.footprint["board_fit"]
        self.assertEqual([r["dimensions"] for r in rules if r["kind"] == "thickness"], [thicknesses])
        clear = [tuple(map(float, r["dimensions"])) for r in rules if r["kind"] == "outside"]
        self.assertIn((-w / 2, y, w / 2, front), clear)
        # Both relief cuts must be checked. A square corner cannot clear these.
        for s in (-1, 1):
            self.assertTrue(any(min(s * x, s * u) > w / 2 and y < v < z < y + .5
                                for x, v, u, z in clear))

    def test_molex_105455_mid_mount_tab_stagger(self):
        # SD-105455-001 A2 sheet 2. +Y toward the opening.
        self.read("usb::connectors::molex_1054550101::USB_C_MOLEX_1054550101", "1054550101", "30V")
        self._recess(["0.6", "0.7", "0.8"], 9.30, 1.44, 7.51)
        for i in range(1, 13):
            a, b = f"A{i}", f"B{i}"
            self.pad(a, self.pins[a], .5 * (i - (7 if i <= 6 else 6)), .54 - .60 - .35, .30, .70)
            if i in (1, 12):
                self.pad(b, "GND", 3.10 if i == 1 else -3.10, .54 + .35, 1., .70)
            else:
                self.pad(b, self.pins[b], (6.5 - i) * .50, .54 + .35, .30, .70)
        for i, s in enumerate((-1, 1), 1):
            self.pad(f"SH{i}", "SHIELD", s * 8.64 / 2, 0, 1.10, 2.10, (.60, 1.60))
            self.pad(f"SH{i+2}", "SHIELD", s * 11.30 / 2, 5.36, 1.10, 2.60, (.60, 2.10))

    def test_uj31_hybrid_vertical_and_horizontal_slots(self):
        # Same Sky revision 1.07 page 3. The round holes alternate rows.
        self.read("usb::connectors::same_sky_uj31_ch_3_msmt_tr_67::USB_C_SAME_SKY_UJ31_CH_3_MSMT_TR_67",
                  "UJ31-CH-3-MSMT-TR-67", "20V")
        self._recess(["0.6"], 9.50, -3.45, 3.95)
        for i in range(1, 13):
            pin = f"A{i}"
            self.pad(pin, self.pins[pin], (i - 6.5) / 2, -5.65 - .75 / 2, .35, .75)
        for i, s in enumerate((-1, 1), 1):
            self.pad(f"SH{i}", "SHIELD", s * 12.15 / 2, 0, 1., 2., (.50, 1.50))
            self.pad(f"SH{i+2}", "SHIELD", s * 9.0 / 2, -5.60, 1., 1.60, (.50, 1.10))
            self.pad("B12" if s < 0 else "B1", "GND", s * 5.52 / 2, -4.85, 1.33, .65, (1.08, .40))
            for n, pitch, y in ((2, 4.8, -3.95), (3, 3.2, -3.95), (4, 2.4, -4.85),
                                (5, 1.6, -3.95), (6, .8, -4.85)):
                pad = self.lands[f"B{n if s > 0 else 13-n}"]
                spec = self.items[pad["pad"]]["pad"]
                self.assertEqual((float(pad["x"]), float(pad["y"])), (s * pitch / 2, y))
                self.assertEqual((spec["shape"], spec["plating"]), ("circle", "plated_through_hole"))
                self.assertEqual(list(map(float, spec["size"])), [.65])
                self.assertEqual(float(spec["drill"]["round"]), .40)
