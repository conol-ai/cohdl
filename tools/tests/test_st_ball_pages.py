"""Reconcile the labelled ST grids, table choices and the actual STEP extent."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_models as cm  # noqa: E402
import gen_ball_models as gb  # noqa: E402
import gen_models as gm  # noqa: E402
import st_ball_pages as pages  # noqa: E402


def load_all():
    rows = {}
    for path in gb.LEDGERS:
        ledger = json.loads(path.read_text())
        for name, row in ledger["lands"].items():
            if "reading" in row:
                rows[name] = (row, ledger["documents"])
    return rows


def entries(row):
    return [("p", "primary", "STMicroelectronics", n) for n in row["reading"]["mpns"]]


class STPageTests(unittest.TestCase):
    def setUp(self):
        self.rows = load_all()

    def find(self, token):
        (name,) = [n for n in self.rows if token in n]
        return name, *self.rows[name]

    def test_every_record_is_a_sealed_table_and_drawn_maximum(self):
        self.assertEqual(len(self.rows), 10)
        self.assertEqual(
            sum(len(r["reading"]["sources"]) for r, _ in self.rows.values()), 18
        )
        self.assertEqual(sum(len(entries(r)) for r, _ in self.rows.values()), 44)
        self.assertEqual(
            sum(len(pages.labelled_grid(r)) for r, _ in self.rows.values()), 689
        )
        for land, (row, docs) in self.rows.items():
            with self.subTest(land=land):
                pages.check_row(land, row, docs, entries(row))
                step = gb.ROOT / "lib" / row["package"] / "models" / (land + ".step")
                bounds = cm.step_bbox(step)
                kx, ky = gb.axes(land, row)
                self.assertEqual(
                    tuple(round(bounds[i + 1] - bounds[i], 6) for i in [0, 2, 4]),
                    (row[kx][1], row[ky][1], row["A"][2]),
                )
                self.assertLessEqual(step.stat().st_size, cm.MAX_MODEL_BYTES)

    def test_changing_source_or_reading_is_not_an_automatic_acceptance(self):
        n, r, docs = self.find("DIE437")
        pages.check_row(n, r, docs, entries(r))
        r["reading"]["sources"][1]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "hash"):
            pages.check_row(n, r, docs, entries(r))
        n, r, docs = self.find("DIE458")
        r["D"][1] += 0.002
        with self.assertRaisesRegex(ValueError, "rendered"):
            pages.check_row(n, r, docs, entries(r))

    def test_same_count_is_not_enough_for_a_sparse_grid(self):
        n, r, _ = self.find("UFBGA_73")
        mapping = pages.labelled_grid(r)
        self.assertNotIn("A3", mapping)
        self.assertEqual(mapping["A4"], (-0.5, -2))
        fp = {"pads": [dict(number=k, x=x, y=y) for k, (x, y) in mapping.items()]}
        pages.check_map(n, r, fp)
        fp["pads"][0]["number"] = "A3"
        with self.assertRaisesRegex(ValueError, "labelled"):
            pages.check_map(n, r, fp)

    def test_offcentre_and_alternate_rows(self):
        n, r, _ = self.find("WLCSP_80")
        grid = pages.labelled_grid(r)
        self.assertAlmostEqual(grid["A1"][1], -1.326)
        self.assertAlmostEqual(grid["T10"][1], 1.299)
        self.assertAlmostEqual(grid["A1"][0], -1.36399, places=6)
        self.assertNotIn("B1", grid)
        fp = {"pads": [dict(number=k, x=x, y=y + 0.0135) for k, (x, y) in grid.items()]}
        with self.assertRaisesRegex(ValueError, "labelled"):
            pages.check_map(n, r, fp)
        _, r, _ = self.find("WLCSP_56")
        self.assertAlmostEqual(pages.labelled_grid(r)["H14"][1], 1.212436, places=6)

    def test_package_letter_disambiguates_the_two_wlcsp36_drawings(self):
        n, r, docs = self.find("DIE417")
        self.assertEqual(len(entries(r)), 6)
        original = deepcopy(entries(r))
        r["reading"]["mpns"][0] = r["reading"]["mpns"][0].replace("Y6", "F6")
        with self.assertRaisesRegex(ValueError, "order codes"):
            pages.check_row(n, r, docs, original)
        with self.assertRaisesRegex(ValueError, "standard"):
            pages.check_row(n, r, docs, entries(r))

    def test_unreadable_minimum_does_not_become_an_invented_decimal(self):
        n, r, _ = self.find("WLCSP_20")
        self.assertEqual(r["b"], [None, 0.25, 0.28])
        lines = [
            "D 1.92 1.94 1.96",
            "E 2.38 2.40 2.42",
            "A(2) - - 0.59",
            "A1 - 0.18 -",
            "b 023 0.25 0.28",
            "e - 0.40 -",
        ]
        pages.compare_lines(n, lines, r)
        lines[4] = "b 023 0.23 0.28"
        with self.assertRaisesRegex(ValueError, "expected"):
            pages.compare_lines(n, lines, r)

    def test_ink_and_shared_planes_cannot_extend_the_package(self):
        n, r, _ = self.find("WLCSP_20")
        spec = gb.spec(n, r, list(pages.labelled_grid(r).values()))
        self.assertTrue(spec["vertex_anchors"])
        self.assertEqual(gm.version(spec), "gen_models v1.4")
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "t.step"
            f.write_bytes(gm.generate(spec))
            self.assertEqual(tuple(cm.step_bbox(f)), (-0.97, 0.97, -1.2, 1.2, 0, 0.59))
