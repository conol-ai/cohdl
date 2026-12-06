"""requires_tools skips for a missing program, except under COHDL_REQUIRE_TOOLS=1, where it errors naming it."""

import os
import unittest
from unittest import mock

from requires import SWITCH, MissingTool, requires_tools

ABSENT = "cohdl-test-no-such-program-7f3a"


def body():
    return "ran"


class RequiresToolsTests(unittest.TestCase):
    def test_absent_tool_with_the_switch_unset_skips(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(SWITCH, None)
            with self.assertRaises(unittest.SkipTest) as skip:
                requires_tools(ABSENT, why="a reason")(body)()
        self.assertEqual(str(skip.exception), f"{ABSENT} not on PATH (a reason)")

    def test_absent_tool_with_the_switch_set_errors_naming_the_tool(self):
        with mock.patch.dict(os.environ, {SWITCH: "1"}):
            with self.assertRaises(MissingTool) as error:
                requires_tools("sh", ABSENT, why="a reason")(body)()
        self.assertNotIsInstance(error.exception, unittest.SkipTest)
        self.assertEqual(str(error.exception),
                         f"{ABSENT} not on PATH (a reason); {SWITCH}=1 forbids skipping this check")

    def test_only_the_value_1_turns_the_switch_on(self):
        with mock.patch.dict(os.environ, {SWITCH: "0"}):
            with self.assertRaises(unittest.SkipTest):
                requires_tools(ABSENT)(body)()

    def test_present_tools_run_the_test_whatever_the_switch(self):
        for value in ("1", "0"):
            with self.subTest(switch=value), mock.patch.dict(os.environ, {SWITCH: value}):
                self.assertEqual(requires_tools("sh")(body)(), "ran")

    def test_a_skipped_test_reports_skipped_and_a_required_one_reports_an_error(self):
        # Through unittest itself, as discover runs it: skip vs. error, not pass.
        class Probe(unittest.TestCase):
            @requires_tools(ABSENT)
            def test_needs_it(self):
                pass

        for value, skipped, errors in ((None, 1, 0), ("1", 0, 1)):
            with self.subTest(switch=value), mock.patch.dict(os.environ, {}):
                os.environ.pop(SWITCH, None)
                if value:
                    os.environ[SWITCH] = value
                result = unittest.TestResult()
                Probe("test_needs_it").run(result)
                self.assertEqual((len(result.skipped), len(result.errors) + len(result.failures)), (skipped, errors))
                if errors:
                    self.assertIn(ABSENT, (result.errors + result.failures)[0][1])


if __name__ == "__main__":
    unittest.main()
