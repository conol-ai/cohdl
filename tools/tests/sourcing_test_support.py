"""Loopback-only HTTP fixture shared by sourcing tool tests."""

from datetime import datetime, timezone
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import sys
import threading
from unittest import mock

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

from sourcing.http import FetchClient  # noqa: E402


class FakeClock:
    def __init__(self):
        self.now = 1000.0
        self.sleeps = []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


class LocalServer:
    def __init__(self, responses=None):
        self.responses = responses or {}
        self.requests = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                outer.requests.append(self.path)
                entry = outer.responses.get(self.path)
                if entry is None and self.path == "/robots.txt":
                    entry = (200, b"User-agent: *\nAllow: /\n")
                if entry is None:
                    entry = (404, b"missing")
                status, body = entry[:2]
                if isinstance(body, str):
                    body = body.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def url(self, path=""):
        return f"http://127.0.0.1:{self.server.server_port}{path}"


def install_socket_guard(testcase):
    real_connect = socket.socket.connect

    def guarded(sock, address):
        host = address[0] if isinstance(address, tuple) else address
        if host != "127.0.0.1":
            raise AssertionError(f"non-loopback connection attempted: {address!r}")
        return real_connect(sock, address)

    guard = mock.patch.object(socket.socket, "connect", new=guarded)
    guard.start()
    testcase.addCleanup(guard.stop)


def make_client(cache_dir, max_requests=100):
    clock = FakeClock()
    return FetchClient(cache_dir, allowed_hosts=["127.0.0.1"], max_requests=max_requests,
                       clock=clock, sleeper=clock.sleep,
                       snapshot_clock=lambda: datetime(2026, 10, 30, tzinfo=timezone.utc))


def page(c, mpn, mfr="Acme", category="Basic", stock=10, related=("C999",), split=7):
    """A self-written partdetail page in the live shape (sample of 2026-10-30).

    It carries a schema.org Product JSON-LD block and a Next.js flight payload
    split across several ``self.__next_f.push`` strings.  The flight payload
    holds the part as two objects (identity/type and stock/datasheet) plus a
    related part with its own code and stock, which the parser must ignore.
    """
    # The live page shows Preferred parts as Extended (sample of 2026-10-30).
    library = {"Basic": "base", "Preferred": "expand", "Extended": "expand"}.get(category, category)
    product = {"@context": "https://schema.org", "@type": "Product", "name": mpn,
               "brand": {"@type": "Brand", "name": mfr}, "sku": c, "mpn": mpn}
    detail = {"componentCode": c, "componentModelEn": mpn, "componentBrandEn": mfr,
              "componentSpecificationEn": "0603", "componentSpecification": "$undefined",
              "componentLibraryType": library, "preferredComponentFlag": "$undefined",
              "dataManualUrl": "https://example.invalid/datasheet.pdf", "priceList": [1]}
    offer = {"componentCode": c, "componentModelEn": mpn, "componentBrandEn": mfr,
             "componentSpecificationEn": "0603", "overseasStockCount": stock,
             "dataManualUrl": "https://example.invalid/datasheet.pdf", "replaceUrlSuffix": None}
    others = [{"componentCode": other, "componentModelEn": "OTHER", "componentBrandEn": "Other",
               "componentLibraryType": "expand", "overseasStockCount": 123456} for other in related]
    compact = {"separators": (",", ":")}
    flight = ("0:" + json.dumps({"related": others}, **compact) + "\n1:" + json.dumps(detail, **compact)
              + "\n2:" + json.dumps(offer, **compact))
    pushes = "".join(
        f'<script>self.__next_f.push([1,{json.dumps(flight[i:i + split])}])</script>'
        for i in range(0, len(flight), split))
    return ('<html><head><script type="application/ld+json">'
            '{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[]}</script>'
            f'<script type="application/ld+json">{json.dumps(product)}</script></head>'
            f'<body>{pushes}</body></html>')

# lib/passive as passive 0.2.12 shipped it: this tree's package content hash is
# sha256:cb495abf5b83c80be92a9ffda85f2bb28544e8da8e9b3820d7e0d0d19b620e55, the
# hash registry.cohdl.org records for the published 0.2.12. Tests whose subject
# is evidence measured on 0.2.12 (W3 groups and records, the 0.2.12 preview
# boards) read the library through this tree, not lib/passive (1.0.0 and later).
# The one definition is sourcing.bindings.PASSIVE_0_2_12_TREE, which also says
# why the tree is reachable (the vendored fixture plus CI's `fetch-depth: 0`).
from sourcing.bindings import PASSIVE_0_2_12_TREE  # noqa: E402


def pinned_passive_env(env=None):
    """ENV (default os.environ) with the passive package pinned to 0.2.12."""
    import os
    return dict(os.environ if env is None else env, COHDL_PASSIVE_TREE=PASSIVE_0_2_12_TREE)


def board_lib_tree(board):
    """The lib/ tree an archived board's manifest was generated from (tools/frame_boards/<board>/lib_pin.json)."""
    return json.loads((TOOLS / "frame_boards" / board / "lib_pin.json").read_text(encoding="utf-8"))["lib_tree"]


def pinned_board_env(board, env=None):
    """ENV (default os.environ) with lib/ pinned to the tree BOARD was generated from, and no passive-only pin:
    that tree carries its own passive."""
    import os
    out = dict(os.environ if env is None else env, COHDL_LIB_TREE=board_lib_tree(board))
    out.pop("COHDL_PASSIVE_TREE", None)
    return out


class pinned_board:
    """In-process: lib/ pinned to BOARD's tree for the duration (sourcing.paths reads it), then restored."""

    KEYS = ("COHDL_LIB_TREE", "COHDL_LIB_TREE_DIR", "COHDL_PASSIVE_TREE")

    def __init__(self, board):
        self.board = board

    def __enter__(self):
        import os
        self.saved = {k: os.environ.get(k) for k in self.KEYS}
        os.environ["COHDL_LIB_TREE"] = board_lib_tree(self.board)
        os.environ.pop("COHDL_PASSIVE_TREE", None)
        return self

    def __exit__(self, *exc):
        import os
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return False


def frame_chain_end(package, footprint, version):
    """The version frame_carry's proved hops carry a row for PACKAGE/FOOTPRINT measured at VERSION to."""
    sys.path.insert(0, str(TOOLS))
    import frame_carry
    return frame_carry.last_version(frame_carry.load_carry(), package, footprint, version)


def shipped_version(package):
    """The version lib/<package>/cohdl.toml ships."""
    import re
    text = (TOOLS.parent / "lib" / package / "cohdl.toml").read_text(encoding="utf-8")
    return re.search(r'^version\s*=\s*"([^"]+)"', text, re.M).group(1)
