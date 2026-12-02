"""Positional PDF text dump, stdlib only: `pN xX yY: text` per text-showing operator.

Usage: python3 -I pdfx.py FILE.pdf > FILE.xy   (reads the PDF as data only)
Handles FlateDecode streams, object streams, the page tree, ToUnicode CMaps
(1- and 2-byte codes), q/Q/cm and the text operators BT ET Tf Tm Td TD T* TL Tj TJ ' ".
"""
import hashlib
import re
import sys
import zlib

data = open(sys.argv[1], "rb").read()
objs = {}


def inflate(raw):
    for fn in (zlib.decompress, lambda b: zlib.decompressobj().decompress(b)):
        try:
            return fn(raw)
        except Exception:
            pass
    return b""


for m in re.finditer(rb"(\d+)\s+0\s+obj(.*?)endobj", data, re.S):
    objs[int(m.group(1))] = m.group(2)


KEY = None
PAD = bytes.fromhex("28BF4E5E4E758A4164004E56FFFA01082E2E00B6D0683E802F0CA9FE6453697A")


def rc4(key, data):
    S, j = list(range(256)), 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 255
        S[i], S[j] = S[j], S[i]
    out, i, j = bytearray(), 0, 0
    for b in data:
        i = (i + 1) & 255
        j = (j + S[i]) & 255
        S[i], S[j] = S[j], S[i]
        out.append(b ^ S[(S[i] + S[j]) & 255])
    return bytes(out)


def stream(body, num=None):
    m = re.search(rb"stream\r?\n", body)
    if not m:
        return None
    raw = body[m.end():body.rfind(b"endstream")]
    if KEY is not None and num is not None and b"/XRef" not in body[:m.start()]:
        k = hashlib.md5(KEY + num.to_bytes(3, "little") + b"\x00\x00").digest()[:min(len(KEY) + 5, 16)]
        raw = rc4(k, raw)
    return inflate(raw) if b"FlateDecode" in body[:m.start()] else raw


def setup_encryption():
    global KEY
    enc = re.search(rb"/Encrypt\s+(\d+)\s+0\s+R", data)
    if not enc:
        return
    d = objs[int(enc.group(1))]
    if b"/V2" not in d and b"/V 2" not in d and b"/R 4" not in d and b"/R 3" not in d:
        raise SystemExit("unsupported encryption")
    def strfield(key):
        m = re.search(rb"/" + key + rb"\s*\(", d)
        i, depth, out = m.end(), 1, bytearray()
        while True:
            c = d[i]
            if c == 92:
                out += d[i:i + 2]; i += 2; continue
            if c == 40: depth += 1
            if c == 41:
                depth -= 1
                if depth == 0: break
            out.append(c); i += 1
        return pdfstr(b"(" + bytes(out) + b")")
    O = strfield(rb"O")
    P = int(re.search(rb"/P\s+(-?\d+)", d).group(1))
    bits = [int(v) for v in re.findall(rb"/Length\s+(\d+)", d)]
    n = max(bits) // 8 if max(bits) >= 40 else 5  # top-level /Length is in bits; a crypt filter's is in bytes
    ID = bytes.fromhex(re.search(rb"/ID\s*\[\s*<([0-9A-Fa-f]+)>", data).group(1).decode())
    h = hashlib.md5(PAD + O[:32] + (P & 0xFFFFFFFF).to_bytes(4, "little") + ID).digest()
    for _ in range(50):
        h = hashlib.md5(h[:n]).digest()
    KEY = h[:n]


def load_objstm():
    for num, body in list(objs.items()):
        if b"/ObjStm" in body[:300]:
            s = stream(body, num)
            n = int(re.search(rb"/N\s+(\d+)", body).group(1))
            first = int(re.search(rb"/First\s+(\d+)", body).group(1))
            pairs = list(map(int, s[:first].split()))
            for k in range(n):
                onum, off = pairs[2 * k], pairs[2 * k + 1]
                end = pairs[2 * k + 3] if k + 1 < n else len(s) - first
                objs.setdefault(onum, s[first + off:first + end])


def ref(body, key):
    m = re.search(rb"/" + key + rb"\s+(\d+)\s+0\s+R", body)
    return int(m.group(1)) if m else None


def deref(x):
    m = re.match(rb"\s*(\d+)\s+0\s+R", x)
    return objs.get(int(m.group(1)), b"") if m else x


def cmap(num):
    s = stream(objs.get(num, b""), num) or b""
    width = 1
    cs = re.search(rb"begincodespacerange\s*<([0-9A-Fa-f]+)>", s)
    if cs:
        width = len(cs.group(1)) // 2
    table = {}
    for block in re.findall(rb"beginbfchar(.*?)endbfchar", s, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block):
            table[int(a, 16)] = bytes.fromhex(b.decode()).decode("utf-16-be", "replace")
    for block in re.findall(rb"beginbfrange(.*?)endbfrange", s, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block):
            lo, hi, base = int(a, 16), int(b, 16), int(c, 16)
            for k in range(hi - lo + 1):
                table[lo + k] = chr(base + k)
    return width, table


def fonts(resources):
    res = deref(resources)
    fm = re.search(rb"/Font\s*(<<.*?>>|\d+\s+0\s+R)", res, re.S)
    out = {}
    if not fm:
        return out
    for name, num in re.findall(rb"/([^\s/<>]+)\s+(\d+)\s+0\s+R", deref(fm.group(1))):
        tu = ref(objs.get(int(num), b""), rb"ToUnicode")
        out[name] = cmap(tu) if tu else (1, {})
    return out


def pages(num, inherited=None):
    body = objs.get(num, b"")
    res = re.search(rb"/Resources\s*(<<(?:[^<>]|<<(?:[^<>]|<<[^<>]*>>)*>>)*>>|\d+\s+0\s+R)", body, re.S)
    res = res.group(1) if res else inherited
    if re.search(rb"/Type\s*/Pages", body):
        kids = re.search(rb"/Kids\s*\[(.*?)\]", body, re.S).group(1)
        for k in re.findall(rb"(\d+)\s+0\s+R", kids):
            yield from pages(int(k), res)
    elif re.search(rb"/Type\s*/Page\b", body):
        yield body, res


TOKEN = re.compile(rb"\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/\[\]()<>]+|[-+]?\d*\.?\d+|[A-Za-z'\"*]+", re.S)


def pdfstr(tok):
    if tok.startswith(b"<"):
        return bytes.fromhex(re.sub(rb"\s", b"", tok[1:-1]).decode() + ("0" if len(re.sub(rb"\s", b"", tok[1:-1])) % 2 else ""))
    s = tok[1:-1]
    out, i = bytearray(), 0
    while i < len(s):
        c = s[i]
        if c == 92 and i + 1 < len(s):
            n = s[i + 1]
            esc = {110: 10, 114: 13, 116: 9, 98: 8, 102: 12}
            if n in esc:
                out.append(esc[n]); i += 2
            elif 48 <= n <= 55:
                j = i + 1
                while j < len(s) and j < i + 4 and 48 <= s[j] <= 55:
                    j += 1
                out.append(int(s[i + 1:j], 8) & 255); i = j
            else:
                out.append(n); i += 2
        else:
            out.append(c); i += 1
    return bytes(out)


def decode(raw, font):
    width, table = font
    if width == 2:
        codes = [int.from_bytes(raw[i:i + 2], "big") for i in range(0, len(raw) - 1, 2)]
    else:
        codes = list(raw)
    return "".join(table.get(c, chr(c) if width == 1 else "") for c in codes)


def mul(a, b):
    return [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2],
            a[2] * b[1] + a[3] * b[3], a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]]


setup_encryption()
load_objstm()
root = ref(data[data.rfind(b"trailer"):] if b"trailer" in data else b"", rb"Root")
if root is None:
    root = next(n for n, b in objs.items() if re.search(rb"/Type\s*/Catalog", b))
top = ref(objs[root], rb"Pages")
for pno, (body, res) in enumerate(pages(top), 1):
    fmap = fonts(res) if res else {}
    cm = re.search(rb"/Contents\s*(\[[^\]]*\]|\d+\s+0\s+R)", body)
    nums = [int(n) for n in re.findall(rb"(\d+)\s+0\s+R", cm.group(1))] if cm else []
    content = b"\n".join(stream(objs.get(n, b""), n) or b"" for n in nums)
    ctm, stack, tm, tlm, lead, font, ops = [1, 0, 0, 1, 0, 0], [], None, None, 0, (1, {}), []
    for tok in TOKEN.findall(content):
        if re.match(rb"[-+]?\d*\.?\d+$", tok):
            ops.append(float(tok)); continue
        if tok[:1] in (b"(", b"<", b"/", b"[", b"]"):
            ops.append(tok); continue
        op = tok
        try:
            if op == b"q":
                stack.append(ctm[:])
            elif op == b"Q" and stack:
                ctm = stack.pop()
            elif op == b"cm":
                ctm = mul(ops[-6:], ctm)
            elif op == b"BT":
                tm = tlm = [1, 0, 0, 1, 0, 0]
            elif op == b"Tf":
                font = fmap.get(ops[-2][1:], (1, {}))
            elif op == b"TL":
                lead = ops[-1]
            elif op == b"Tm":
                tm = tlm = ops[-6:]
            elif op in (b"Td", b"TD"):
                if op == b"TD":
                    lead = -ops[-1]
                tm = tlm = mul([1, 0, 0, 1, ops[-2], ops[-1]], tlm)
            elif op == b"T*":
                tm = tlm = mul([1, 0, 0, 1, 0, -lead], tlm)
            elif op in (b"Tj", b"'", b'"', b"TJ"):
                if op in (b"'", b'"'):
                    tm = tlm = mul([1, 0, 0, 1, 0, -lead], tlm)
                if op == b"TJ":
                    i = len(ops) - 1
                    while i >= 0 and ops[i] != b"[":
                        i -= 1
                    parts = [o for o in ops[i + 1:] if isinstance(o, bytes) and o[:1] in (b"(", b"<")]
                else:
                    parts = [o for o in ops[-1:] if isinstance(o, bytes)]
                text = "".join(decode(pdfstr(p), font) for p in parts)
                if text.strip() and tm is not None:
                    m = mul(tm, ctm)
                    print("p%d x%.1f y%.1f: %s" % (pno, m[4], m[5], text.replace("\n", " ")))
        except (IndexError, TypeError, ValueError):
            pass
        ops = []
