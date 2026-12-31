"""The compiler's board and netlist consumers share one stdlib-only reader."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kicad_sexpr import children, parse_sexpr


class KiCadReaderTests(unittest.TestCase):
    def test_placement_literals_quotes_and_unicode(self):
        board = parse_sexpr(r'''
            (kicad_pcb (footprint "J (A)" (layer "B.Cu") (at -1.50 2.000000001 217)
                (property "Value" "接口 \"A\" \\ path") (property "Empty" "")))
        ''')
        fp, = children(board, "footprint")
        self.assertEqual(fp[1], "J (A)")
        self.assertEqual(children(fp, "at"), [["at", "-1.50", "2.000000001", "217"]])
        self.assertEqual(children(fp, "property"),
                         [["property", "Value", '接口 "A" \\ path'], ["property", "Empty", ""]])

    def test_netlist_children_are_direct_and_in_order(self):
        root = parse_sexpr('(export (components (comp (ref "U2")) (comp (ref "U1"))) (nets))')
        self.assertEqual(children(root, "comp"), [])
        group, = children(root, "components")
        self.assertEqual([children(c, "ref")[0][1] for c in children(group, "comp")], ["U2", "U1"])

    def test_malformed_or_concatenated_input_has_no_partial_result(self):
        for text in ("", "atom", "()", ")", "(export", "(export))", "(export) (nets)", "(export) garbage",
                     '(kicad_pcb "open)', r'(export "bad\q")'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_sexpr(text)

    def test_frame_board_keeps_its_error_type(self):
        import jlc_frame_board as frame

        self.assertEqual(frame.board_sexpr("(kicad_pcb)"), ["kicad_pcb"])
        with self.assertRaises(frame.BoardError):
            frame.board_sexpr("(kicad_pcb")
