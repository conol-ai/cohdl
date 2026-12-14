"""Mechanical assertions on the expanded, replayable connector records."""
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import check_models as cm
import gen_connector_models as drawn

LIB = ROOT / "lib/connectors"
COHDL = ROOT / "target/debug/cohdl"
FH12 = {"FP_FPC10_0P5": (10, 5.50), "FP_FPC24_0P5": (24, 12.50),
        "FP_HIROSE_FH12_26S_0P5SH": (26, 13.50)}


def solids(name):
    record = (LIB / "models" / (name + ".step.md")).read_text()
    return json.loads(cm.GENERATED.search(record).group(1))["solids"]


def covers(s, x, y, z):
    """Point inside an extruded section. Probe away from shared faces."""
    if s["kind"] == "box":
        return all(s[k][0] < v < s[k][1] for k, v in zip("xyz", (x, y, z)))
    poly = s["polygon"]
    if s["kind"] == "ramp":
        i = ("x", "y").index(s["axis"])
        lo, hi = min(p[i] for p in poly), max(p[i] for p in poly)
        base, a, b = s["z"]
        if not base < z < a + (b - a) * ((x, y)[i] - lo) / (hi - lo):
            return False
    else:
        axis, x, y, d = {"xz_prism": ("y", x, z, y), "yz_prism": ("x", y, z, x),
                         "prism": ("z", x, y, z)}[s["kind"]]
        if not s[axis][0] < d < s[axis][1]:
            return False
    crossings = sum(min(b, v) <= y < max(b, v) and x < a + (y - b) * (u - a) / (v - b)
                    for (a, b), (u, v) in zip(poly, poly[1:] + poly[:1]))
    return crossings % 2 == 1


class MatingFaces(unittest.TestCase):
    def at(self, parts, point, color=None):
        self.assertEqual([p.get("color", "body") for p in parts if covers(p, *point)],
                         [] if color is None else [color], point)

    def test_microsd_push_pull_mouth_and_wing(self):
        key = "FP_MicroSD_Wurth_693070010811"
        record = (ROOT / "lib/@contrib/sd-card/models" / (key + ".step.md")).read_text()
        parts = json.loads(cm.GENERATED.search(record).group(1))["solids"]
        # 1 is on the right. A +Y probe goes in from the mouth. The
        # shell is closed at the other end, wing is absent on the left.
        for y in (2.24, .1, -1.2, -6.5, -8.7):
            self.at(parts, (0, y, 1.12))
        self.at(parts, (0, -9.45, 1.12), "stamp")
        self.at(parts, (6.35, 2.24, .75), "stamp")
        self.at(parts, (-6.35, 2.24, .75))
        for i in range(8):
            x = -3.85 + 1.1 * i
            self.at(parts, (x, .24, .06), "gold")
            self.at(parts, (x, .26, .06))
            self.at(parts, (x, -5, 2.05))
        for x in (-3.03, 3.03):
            self.at(parts, (x, -9.25, .05), "steel")
        self.assertAlmostEqual(max(s["z"][1] for s in parts if "z" in s), 2.1)

    def test_microsd_revision_and_part_height_are_pinned(self):
        key = "FP_MicroSD_Wurth_693070010811"
        row = json.loads(drawn.DRAWN.read_text())["lands"][key]
        part = ("card", "primary", "Wurth Elektronik", "693070010811")
        self.assertEqual(drawn.heights(key, row, [part])[0][4], 2.1)
        with self.assertRaises(ValueError):
            drawn.heights(key, row, [part, ("card", "alt", "Wurth Elektronik", "unknown")])
        with self.assertRaises(ValueError):
            drawn.heights(key, dict(row, axes=["11.96..12.36", "11.8..12.0", "1.9..2.0"]), [part])
        with self.assertRaises(ValueError):
            drawn.mating_faces.body(dict(row, pads=row["pads"][:-1]))

    def test_micro_fit_keys_are_specific_to_each_circuit_count(self):
        # Front view in the land frame. Pin 1 is at (0, 0), opposite
        # the latch. 430250000-SD mating plug views and SD-43045-005.
        for keys in ("R.", "LRRL", "RRRLRR"):
            parts = solids("FP_Molex_43045_%02d12" % len(keys))
            cols = len(keys) // 2
            with self.subTest(circuits=len(keys)):
                for i, key in enumerate(keys):
                    x, y = i % cols * 3, i // cols * 3
                    self.at(parts, (x, y, 9.50))
                    self.at(parts, (x, y, 6), "metal")
                    for sign, side in ((-1, "L"), (1, "R")):
                        self.at(parts, (x + sign * 1.15, y - 1.15, 9.50),
                                "body" if key == side else None)
                        self.at(parts, (x + sign * 1.15, y + 1.15, 9.50))
                self.at(parts, (1.5 * (cols - 1), 6.26, 7), "body")
                self.at(parts, (-3.51, 3.94, 6.70), "body")
                self.at(parts, (-3.51, 3.94, 6.80))

    def test_six_ssw_sockets_admit_a_square_post_above_the_standoff(self):
        parts = solids("FP_Socket_2x3_254_SMD")
        for x in (-2.54, 0, 2.54):
            for y in (-1.27, 1.27):
                # A .025 inch square post and the .250 inch insertion limit.
                for z in (9.75, 9.4, 8.9, 7, 4.2, 3.44):
                    for u in (-.3175, 0, .3175):
                        for v in (-.3175, .3175):
                            self.at(parts, (x + u, y + v, z))
                self.at(parts, (x + .39, y, 7), "gold")
                self.at(parts, (x + .65, y, 9.38), "body")
                self.at(parts, (x + .65, y, 9.72))
        for z, expected in ((1.26, None), (1.28, "body"), (9.77, "body"), (9.78, None)):
            self.at(parts, (.1, 0, z), expected)

    def test_xh_opens_towards_positive_y_over_the_board(self):
        parts = solids("FP_BAT_2P_2P5")
        for x in (-1.25, 1.25):
            self.at(parts, (x, 0, .01), "metal")
            self.at(parts, (x, 6.0, 3.05), "metal")
            self.at(parts, (x, 6.0, 3.39))
            self.at(parts, (x, 9.1, 3.05))
            self.at(parts, (x, 1.85, 3.05), "ivory")
        self.at(parts, (0, 9.1, 5.9), "ivory")
        self.at(parts, (0, 9.1, 3.05))

    def test_fh12_flex_enters_from_positive_y_over_the_bottom_contacts(self):
        for name, (n, width) in FH12.items():
            with self.subTest(socket=name):
                parts = solids(name)
                first = -(n - 1) * .25
                for i in range(n):
                    x = first + i * .5
                    self.at(parts, (x, -1.86, .05), "gold")
                    self.at(parts, (x, 1.28, .54), "gold")
                    self.at(parts, (x + .2, 1.28, .54))
                for x in (-width / 2, first, 0, -first, width / 2):
                    # Sheet 1, detail a. Nominal flex occupies z = .55 .. .85.
                    for z in (.551, .7, .849):
                        self.at(parts, (x, -.01, z), "beige")
                        for y in (.01, 1.28, 2.5, 3.5, 4.39):
                            self.at(parts, (x, y, z))
                    self.at(parts, (x, 4.39, 1.3), "brown")
                self.at(parts, (first, 3.36, 1.99), "beige")
                self.at(parts, (-first, 3.36, 1.99))

    def test_fh12_signal_order_and_tab_position_are_independent_of_the_shell(self):
        row = json.loads(drawn.DATA.read_text())["lands"]["FP_FPC10_0P5"]
        for k in (0, -1):
            pads = [p.copy() for p in row["pads"]]
            pads[k][1] *= -1  # Two pin 10 positions or two right brackets.
            with self.assertRaisesRegex(ValueError, "terminal pattern"):
                drawn.mating_faces.body(dict(row, pads=pads))
        for n in (12, 10.0, "10", None):
            with self.assertRaisesRegex(ValueError, "FH12"):
                drawn.mating_faces.body(dict(row, interface=dict(row["interface"], contacts=n)))

    def test_cx01_uses_the_staggered_rows_below_the_front_latch(self):
        parts = solids("FP_LAILAN_FPC_CX01_31P0_3_GW")
        for n in range(1, 32):
            x = (n - 16) * .30
            y = 1.20 if n % 2 else -1.44
            self.at(parts, (x, y, .04), "metal")
            self.at(parts, (x, -y, .04))
            self.at(parts, (x, .84, .385), "gold")
            self.at(parts, (x + .10, .84, .385))
        for x in (-5.15, 5.15):
            self.at(parts, (x, 1.03, .05), "metal")
        # 9.60 wide, .20 thick flex. Contact points face upwards.
        for x in (-4.8, -4.50, 0, 4.50, 4.80):
            for z in (.391, .49, .589):
                self.at(parts, (x, -1.25, z), "ivory")
                for y in (-.86, .4, .84, 1.17, 1.6):
                    self.at(parts, (x, y, z))
        self.at(parts, (0, 1.53, .87), "body")
        self.at(parts, (0, -1.59, .89), "ivory")
        # The .20 rear heel extends past the 3.25 plastic envelope.
        self.at(parts, (-4.20, -1.79, .10), "metal")
        self.at(parts, (-4.20, -1.81, .10))

    def test_sf72_card_channel_faces_the_pwb_edge_on_the_negative_y_side(self):
        parts = solids("FP_JAE_SF72S006")
        # ETSI TS 102 221 V17.4.0 section 4.0.4, nominal 4FF, and
        # MB-0282-1 p. 3, .75 projection from the front when mated.
        for x in (-4.28, -2.54, 0, 2.54, 4.52):
            for z in (.376, .7, 1.044):
                for y in (-5.05, -2.46, 0, .71, 4.20, 6.48):
                    self.at(parts, (x, y, z))
                self.at(parts, (x, 6.55, z), "body")
        for x in (-2.54, 0, 2.54):
            for y in (-2.46, .71):
                self.at(parts, (x, y, .03), "gold")
                self.at(parts, (x, y + 1.54, .37), "gold")
                self.at(parts, (x, y, 1.2))  # open inspection window
                self.at(parts, (x + .75, y, 1.2), "steel")
        self.at(parts, (-5.1, -2.5, .68), "body")  # ejector side
        self.at(parts, (4.27, 4.04, .03), "gold")
        self.at(parts, (.55, 7.715, .03), "gold")
        for x in (-6.48, 4.49):
            self.at(parts, (x, -3.16, .03), "metal")

    def test_contact_labels_and_one_of_ten_repeated_shields_cannot_move(self):
        ledger = json.loads(drawn.DATA.read_text())["lands"]
        for name, idx, other in (("FP_LAILAN_FPC_CX01_31P0_3_GW", 0, 1),
                                 ("FP_JAE_SF72S006", 0, 3),
                                 ("FP_JAE_SF72S006", 8, 9)):
            row = ledger[name]
            pads = [p.copy() for p in row["pads"]]
            pads[idx][1:] = pads[other][1:]
            with self.subTest(name=name, moved=idx), self.assertRaisesRegex(ValueError, "terminal pattern"):
                drawn.mating_faces.body(dict(row, pads=pads))

    def test_changed_drawing_dimensions_or_pin_numbers_stop_generation(self):
        for row in json.loads(drawn.DATA.read_text())["lands"].values():
            if "interface" in row:
                with self.assertRaisesRegex(ValueError, "envelope"):
                    drawn.mating_faces.body(dict(row, body=row["body"][:2] + [0]))
                with self.assertRaisesRegex(ValueError, "terminal pattern"):
                    drawn.mating_faces.body(dict(row, pads=[[99, 0, 0]] + row["pads"][1:]))

    def test_incomplete_and_ambiguous_interfaces_fail_closed(self):
        row = json.loads(drawn.DATA.read_text())["lands"]["FP_Molex_43045_0212"]
        for edits in (dict(solids=[]), dict(usb_c={}), dict(interface={"family": "micro_fit"}),
                      dict(interface=dict(row["interface"], keys="R?")),
                      dict(interface=dict(row["interface"], keys="R")),
                      dict(interface=dict(row["interface"], keys=["R", "."]))):
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                drawn.mating_faces.body(dict(row, **edits))

    @unittest.skipUnless(COHDL.exists() or os.environ.get("COHDL_REQUIRE_BINARY") == "1", "needs cohdl")
    def test_connector_records_use_the_compilers_module_paths(self):
        doc = cm.docs(LIB, COHDL)
        names = {i["name"]: i["fq"] for i in doc["items"] if i["kind"] == "footprint"}
        for name in json.loads(drawn.DATA.read_text())["lands"]:
            with self.subTest(land=name):
                text = (LIB / "models" / (name + ".step.md")).read_text()
                self.assertIn("bound to `%s`" % names[name], text)

    @unittest.skipUnless(COHDL.exists() or os.environ.get("COHDL_REQUIRE_BINARY") == "1", "needs cohdl")
    def test_all_exposed_smt_feet_land_inside_their_actual_copper_rectangles(self):
        doc = cm.docs(LIB, COHDL)
        pads = {i["fq"]: i["pad"] for i in doc["items"] if i["kind"] == "pad"}
        counts = {name: n + 2 for name, (n, _) in FH12.items()}
        counts["FP_Socket_2x3_254_SMD"] = 6
        counts["FP_LAILAN_FPC_CX01_31P0_3_GW"] = 33
        counts["FP_JAE_SF72S006"] = 18
        for name, count in counts.items():
            with self.subTest(socket=name):
                fp = next(i["footprint"] for i in doc["items"] if i["kind"] == "footprint" and i["name"] == name)
                rects = cm.pad_rects(fp, pads)
                self.assertEqual(len(rects), count)
                for p in solids(name):
                    if p["kind"] not in ("yz_prism", "xz_prism"):
                        continue
                    edge = sorted(u for u, z in p["polygon"] if z == 0)
                    if not edge:
                        continue
                    self.assertIn(p["color"], ("metal", "gold"))
                    (x0, x1), (y0, y1) = (p["x"], edge) if "x" in p else (edge, p["y"])
                    hits = [r for r in rects if r[0] <= x0 < x1 <= r[1] and r[2] <= y0 < y1 <= r[3]]
                    self.assertEqual(len(hits), 1)
                    rects.remove(hits[0])
                self.assertFalse(rects)
