"""Read the S-expression subset in CoHDL's KiCad boards and netlists.

Atoms stay strings so callers can choose their own numeric precision.
Quoted values use the compiler's JSON-compatible escaping.
"""

import json
import re

# The final alternative catches a quote without a complete string. It must
# not be skipped by finditer or swallowed by an unquoted atom.
_TOKEN = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+|"')


def parse_sexpr(text):
    """Return a single expression as nested lists, rejecting partial files."""
    roots = []
    stack = [roots]
    for match in _TOKEN.finditer(text):
        token = match.group()
        if token == "(":
            child = []
            stack[-1].append(child)
            stack.append(child)
        elif token == ")":
            if len(stack) == 1:
                raise ValueError("unexpected closing parenthesis in KiCad file")
            stack.pop()
        elif token == '"':
            raise ValueError("unterminated string in KiCad file")
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    if len(stack) != 1:
        raise ValueError("unclosed parenthesis in KiCad file")
    if len(roots) != 1 or not isinstance(roots[0], list) or not roots[0]:
        raise ValueError("expected one nonempty KiCad expression")
    return roots[0]


def children(node, name):
    """Return direct child lists with this head in file order."""
    return [n for n in node if isinstance(n, list) and n and n[0] == name]
