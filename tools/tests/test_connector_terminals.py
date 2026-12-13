"""Do not let a new physical part silently inherit a contact-only exemption."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models as cm  # noqa: E402

COHDL = cm.ROOT / "target/debug/cohdl"


@unittest.skipUnless(COHDL.is_file(), "needs cohdl")
class ContactOnlyTests(unittest.TestCase):
    def test_no_jack_or_module_on_these_board_contacts(self):
        package = cm.ROOT / "lib/connectors"
        doc = cm.docs(package, COHDL)
        fps = {i["name"]: i for i in doc["items"] if i["kind"] == "footprint"}
        for land, part, mfr, mpn, xs in [
            ("FP_MIC_2P", "CONN_MIC_2P", "Generic", "", [-0.75, 0.75]),
            ("FP_SPK_2P", "CONN_SPK_2P", "Generic", "", [-0.625, 0.625]),
            (
                "FP_Pico_Castellated_3",
                "HEADER_SWD_3W",
                "Raspberry Pi",
                "CON_PICO_3W",
                [-2.54, 0, 2.54],
            ),
        ]:
            with self.subTest(land=land):
                if not (package / "models" / (land + ".no-body.md")).exists():
                    self.fail(
                        "revisit this test together with the contact-only decision"
                    )
                fp = fps[land]
                self.assertEqual(
                    cm.all_entries(package, fp["fq"], COHDL, doc),
                    {(part, "primary", mfr, mpn)},
                    "A new part or alternate requires a fresh mechanical review",
                )
                self.assertEqual(
                    sorted(
                        (str(p["number"]), float(p["x"]), float(p["y"]))
                        for p in fp["footprint"]["pads"]
                    ),
                    [(str(i + 1), x, 0) for i, x in enumerate(xs)],
                )
                self.assertFalse(fp["footprint"].get("model"))
