"""Manufacturer drawing checks on the public parts as resolved by the compiler."""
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

    def read(self, path, mpn, rating):
        part = self.items[path]["part"]
        entry = part["primary"]
        self.assertEqual({f["name"]: f["value"] for f in entry["fields"]}["mpn"], mpn)
        device = self.items[part["device"]]["device"]
        self.assertIn({"name": "voltage_rating", "value": rating},
                      [f for group in device["specs"] for f in group["fields"]])
        pins = [p for group in device["pins"] for p in group["pins"]]
        self.pins = {number: p["name"] for p in pins for number in p["numbers"]}
        self.roles = {p["name"]: (p["obligation"], p["role"]) for p in pins}
        self.assertEqual(len(self.pins), sum(len(p["numbers"]) for p in pins))
        self.assertEqual(len(self.roles), len(pins))
        land = self.items[entry["footprint"]]["footprint"]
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
