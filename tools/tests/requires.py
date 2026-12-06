"""The one place a tool test says it needs an external program — so a check cannot silently vanish.

    from requires import requires_tools

    @requires_tools("pdfinfo", "pdftotext", why="poppler reads the shipped datasheets")
    def test_...(self): ...

Where a program is missing the test is skipped, which is right on a developer's
machine that never installed it. Under COHDL_REQUIRE_TOOLS=1 (CI sets it) a missing
program is instead an error naming it: a runner that lacks the tool must fail,
not report a check that never ran as passed. A guard written as a bare
`skipUnless(shutil.which(...))` does not get this — use this decorator.

The check runs when the test runs, not at import, so the switch and PATH
are read as they are at that moment.
"""
import functools
import os
import shutil
import unittest

SWITCH = "COHDL_REQUIRE_TOOLS"


class MissingTool(AssertionError):
    """A required external program is not on PATH while COHDL_REQUIRE_TOOLS=1."""


def missing(*tools: str) -> list[str]:
    return [tool for tool in tools if shutil.which(tool) is None]


def requires_tools(*tools: str, why: str = ""):
    if not tools:
        raise ValueError("requires_tools needs at least one program name")

    def decorate(test):
        @functools.wraps(test)
        def run(*args, **kwargs):
            gone = missing(*tools)
            if gone:
                reason = f"{', '.join(gone)} not on PATH" + (f" ({why})" if why else "")
                if os.environ.get(SWITCH) == "1":
                    raise MissingTool(f"{reason}; {SWITCH}=1 forbids skipping this check")
                raise unittest.SkipTest(reason)
            return test(*args, **kwargs)
        return run
    return decorate
