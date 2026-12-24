"""Read objects and their text properties from BioShock 2 packages (.bsm maps, .U scripts).

Header: u32 tag, u16 version (143), u16 licensee (59), u32 flags, then count/offset pairs for names,
exports and imports. Names are UTF-16 (compact-index length) plus 8 flag bytes. An export is: class,
super (compact), outer (i32), 0 (i32), name (compact), number (i32), flags (u64), size (compact),
offset (compact, only when size > 0), 1 (i32). A property tag is: name (compact), number (i32), info
byte (low 4 bits type, bits 4-6 size code), size, data.
"""
import mmap, struct

STR, ARRAY = 13, 9
FIXED = {0: 1, 1: 2, 2: 4, 3: 12, 4: 16}


def cidx(m, o):
    b = m[o]
    o += 1
    neg, v, more, sh = b & 0x80, b & 0x3F, b & 0x40, 6
    while more:
        b = m[o]
        o += 1
        v |= (b & 0x7F) << sh
        more = b & 0x80
        sh += 7
    return (-v if neg else v), o


def pack(v):
    out, b = [], v & 0x3F
    v >>= 6
    out.append(b | (0x40 if v else 0))
    while v:
        b = v & 0x7F
        v >>= 7
        out.append(b | (0x80 if v else 0))
    return bytes(out)


def string(m, o):
    n, o = cidx(m, o)
    if n == 0:
        return "", o
    if n < 0:  # ANSI
        return m[o:o - n].decode("cp1252").rstrip("\0"), o - n
    s = m[o:o + 2 * n].decode("utf-16le")
    if s[-1] != "\0":
        raise ValueError("no NUL")
    return s[:-1], o + 2 * n


class Package:
    def __init__(self, path):
        self.f = open(path, "rb")
        m = self.m = mmap.mmap(self.f.fileno(), 0, access=mmap.ACCESS_READ)
        tag, _, _, _, nc, no, ec, eo, ic, io = struct.unpack_from("<IHHIIIIIII", m, 0)
        if tag != 0x9E2A83C1:
            raise ValueError("not a package: " + path)
        self.names, o = [], no
        for _ in range(nc):
            s, o = string(m, o)
            self.names.append(s)
            o += 8
        self.exports, o = [], eo
        for _ in range(ec):
            cls, o = cidx(m, o)
            _, o = cidx(m, o)
            outer = struct.unpack_from("<i", m, o)[0]
            nm, o = cidx(m, o + 8)
            num = struct.unpack_from("<i", m, o)[0]
            size, o = cidx(m, o + 12)
            off = 0
            if size > 0:
                off, o = cidx(m, o)
            o += 4
            self.exports.append((cls, outer, nm, num, size, off))

    def name(self, i):
        _, _, nm, num, _, _ = self.exports[i]
        return self.names[nm] + (str(num - 1) if num else "")

    def root(self, i):
        """Name of the outermost package an export sits in ('' when it is itself outermost)."""
        outer, last = self.exports[i][1], None
        while outer > 0:
            last = outer - 1
            outer = self.exports[last][1]
        return self.name(last) if last is not None else ""

    def texts(self, i, wanted):
        """{property: str or [str]} for the wanted property names found in one export's data.

        `wanted` maps the encoded tag start (name index + number 0) to the property name. The object
        header before the first tag varies by class, so tags are found by value and then validated.
        """
        _, _, _, _, size, off = self.exports[i]
        d, out = self.m[off:off + size], {}
        for pat, key in wanted.items():
            p = d.find(pat)
            while p >= 0:
                got = self._value(d, p + len(pat))
                if got is not None:
                    out.setdefault(key, got)
                p = d.find(pat, p + 1)
        return out

    @staticmethod
    def _value(d, o):
        try:
            info = d[o]
            kind, code = info & 15, info >> 4 & 7
            if kind not in (STR, ARRAY) or info & 0x80:
                return None
            o += 1
            if code in FIXED:
                n = FIXED[code]
            else:
                w = {5: 1, 6: 2, 7: 4}[code]
                n = int.from_bytes(d[o:o + w], "little")
                o += w
            end = o + n
            if kind == STR:
                s, o = string(d, o)
                return s if o == end else None
            count, o = cidx(d, o)
            vals = []
            for _ in range(count):
                s, o = string(d, o)
                vals.append(s)
            return vals if o == end else None
        except (IndexError, ValueError, UnicodeDecodeError, KeyError):
            return None

    def wanted(self, keys):
        low = {k.lower() for k in keys}
        return {pack(i) + b"\0\0\0\0": s.lower() for i, s in enumerate(self.names) if s.lower() in low}
