"""Read and write BioShock 2's Localized*.lbf and ConfigINI.IBF bundles.

Layout, repeated to the end of the file: two Unreal strings, the file name then the file text. Each
string is [compact index: length in characters, counting the final NUL][UTF-16LE text][NUL]. An empty
string is a single 0 byte. (BioShock 1 differs: u8 name length, u32 byte size, ANSI or BOM text.)
"""


def _index(d, o):
    b = d[o]
    o += 1
    neg, v, more = b & 0x80, b & 0x3F, b & 0x40
    shift = 6
    while more:
        b = d[o]
        o += 1
        v |= (b & 0x7F) << shift
        more = b & 0x80
        shift += 7
    if neg:
        raise ValueError("negative string length at %d" % o)
    return v, o


def _pack(v):
    out, b = [], v & 0x3F
    v >>= 6
    out.append(b | (0x40 if v else 0))
    while v:
        b = v & 0x7F
        v >>= 7
        out.append(b | (0x80 if v else 0))
    return bytes(out)


def _string(d, o):
    n, o = _index(d, o)
    if n == 0:
        return "", o
    s = d[o:o + 2 * n].decode("utf-16le")
    if s[-1] != "\0":
        raise ValueError("string without NUL at %d" % o)
    return s[:-1], o + 2 * n


def _bytes(s):
    return b"\0" if s == "" else _pack(len(s) + 1) + (s + "\0").encode("utf-16le")


def read(path):
    """-> [(name, text)] in file order."""
    d = open(path, "rb").read()
    out, o = [], 0
    while o < len(d):
        name, o = _string(d, o)
        text, o = _string(d, o)
        out.append((name, text))
    return out


def dumps(entries):
    return b"".join(_bytes(n) + _bytes(t) for n, t in entries)


def write(path, entries):
    open(path, "wb").write(dumps(entries))
