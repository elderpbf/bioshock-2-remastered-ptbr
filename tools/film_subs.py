"""Timed captions for the plasmid films: one copy of their Flash screen per film, with the text on a timeline.

The game shows all the films in PlasmidTrainingContainer.swf, hides the HUD (where subtitles live) and never
tells the screen which film is on. Each film has its own section in Gui_perobjectconfig.ini, so each section
points at its own copy. The films themselves are not touched.
"""
import json, re, struct

FPS = 30                     # of PlasmidTrainingContainer.swf
FONT = 6                     # Century Gothic, embedded in that screen, with the Portuguese accents
SIZE = 21.6                  # pixels on the 1280x720 stage; same size as our HUD subtitles
CENTER, TOP, MAX_WIDTH = 645, 560, 900   # between the film and the "press space" line
LINE = 28.4                  # height of one line at SIZE
OUTLINE = [(-1.4, 0), (1.4, 0), (0, -1.4), (0, 1.4), (-1, -1), (1, -1), (-1, 1), (1, 1)]
FIRST_ID, DEPTH = 100, 6     # free character ids and root depth
SHOWFRAME, END, PLACE, REMOVE, ACTION, SPRITE, FONT_TAG, TEXT = 1, 0, 26, 28, 12, 39, 48, 11
SHARED = "PlasmidTrainingContainer"


def tag(code, body=b""):
    if len(body) < 63:
        return struct.pack("<H", code << 6 | len(body)) + body
    return struct.pack("<HI", code << 6 | 63, len(body)) + body


def tags(b, o=0):
    while o < len(b):
        at = o
        head, = struct.unpack_from("<H", b, o)
        o += 2
        code, n = head >> 6, head & 63
        if n == 63:
            n, = struct.unpack_from("<I", b, o)
            o += 4
        yield code, b[o:o + n], at
        o += n


def bits(*fields):
    s = "".join(format(v & (1 << n) - 1, "0%db" % n) for v, n in fields)
    s += "0" * (-len(s) % 8)
    return int(s, 2).to_bytes(len(s) // 8, "big")


def nbits(*values):
    return max((v if v >= 0 else ~v).bit_length() for v in values) + 1


def move(x, y):
    x, y = round(x * 20), round(y * 20)
    n = nbits(x, y)
    return bits((0, 1), (0, 1), (n, 5), (x, n), (y, n))


def font(body):
    """{character: (glyph index, advance in 1/1024 of the size)} and the ascent of the screen's own font."""
    t = next(t for c, t, _ in tags(body) if c == FONT_TAG and struct.unpack_from("<H", t)[0] == FONT)
    flags, o = t[2], 5 + t[4]
    n, = struct.unpack_from("<H", t, o)
    o += 2
    size, kind = (4, "<I") if flags & 8 else (2, "<H")
    codes = o + struct.unpack_from(kind, t, o + n * size)[0]
    if not (flags & 4 and flags & 128):
        raise ValueError("font without wide codes or layout")
    layout = codes + 2 * n
    advances = struct.unpack_from("<%dh" % n, t, layout + 6)
    glyphs = {chr(c): (i, advances[i]) for i, c in enumerate(struct.unpack_from("<%dH" % n, t, codes))}
    return glyphs, struct.unpack_from("<h", t, layout)[0]


def static_text(cid, text, rgb, face):
    """Text as glyph numbers, centred on x = 0. The game reads the letters of an editable field one byte at a
    time, which breaks every accent; glyph numbers have no encoding."""
    glyphs, ascent = face
    height, body, wide = round(SIZE * 20), b"", 0
    for row, line in enumerate(text.split("\n")):
        missing = [ch for ch in line if ch not in glyphs]
        if missing or len(line) > 255:
            raise ValueError("not in the font, or too long: %s %r" % (missing, line))
        run = [(glyphs[ch][0], round(glyphs[ch][1] * height / 1024)) for ch in line]
        width = sum(w for _, w in run)
        if width > MAX_WIDTH * 20:
            raise ValueError("line too wide: " + line)
        wide = max(wide, width)
        y = round(ascent * height / 1024 + row * LINE * 20)
        # font, colour, x and y offsets
        body += b"\x8f" + struct.pack("<H", FONT) + bytes(rgb) + struct.pack("<hhHB", -width // 2, y, height, len(run))
        body += bits(*[f for g, w in run for f in ((g, 10), (w, 12))])
    bottom = round((text.count("\n") + 1) * LINE * 20)
    n = nbits(wide, bottom)
    box = bits((n, 5), (-wide // 2 - 20, n), (wide // 2 + 20, n), (0, n), (bottom, n))
    return tag(TEXT, struct.pack("<H", cid) + box + move(0, 0) + bytes((10, 12)) + body + b"\0")


def captions(cues, seconds, face):
    """-> (definitions, sprite id). cues: [(start, end, text)], a text of one or two lines split by \\n."""
    defs, on, off, cid = b"", {}, {}, FIRST_ID
    for start, end, text in cues:
        lines = text.count("\n") + 1
        if lines > 2:
            raise ValueError("more than two lines: " + text)
        x, y = CENTER, TOP + (2 - lines) * LINE / 2
        defs += static_text(cid, text, (0, 0, 0), face) + static_text(cid + 1, text, (255, 255, 255), face)
        put = [(cid, dx, dy) for dx, dy in OUTLINE] + [(cid + 1, 0, 0)]
        on[round(start * FPS)] = b"".join(tag(PLACE, struct.pack("<BHH", 6, d, c) + move(x + dx, y + dy))
                                          for d, (c, dx, dy) in enumerate(put, 1))
        off[round(end * FPS)] = b"".join(tag(REMOVE, struct.pack("<H", d)) for d in range(1, len(put) + 1))
        cid += 2
    if max(off) >= round(seconds * FPS) + FPS or sorted(on) != list(on) or any(e > s for e, s in zip(off, list(on)[1:])):
        raise ValueError("cues overlap or run past the film")
    frames = max(max(off), round(seconds * FPS)) + 2
    body = b""
    for n in range(frames):
        body += off.get(n, b"") + on.get(n, b"")
        body += (tag(ACTION, b"\x07\x00") if n == frames - 1 else b"") + tag(SHOWFRAME)   # stop, or it would loop
    return defs + tag(SPRITE, struct.pack("<HH", cid, frames) + body + tag(END)), cid


def add(swf, cues, seconds):
    """The screen with the captions placed on top; everything else byte for byte the same."""
    if swf[:3] != b"FWS" or struct.unpack_from("<I", swf, 4)[0] != len(swf):
        raise ValueError("not the uncompressed Flash file expected")
    start = 8 + (5 + (swf[8] >> 3) * 4 + 7) // 8 + 4
    if struct.unpack_from("<H", swf, start - 4)[0] != FPS << 8:
        raise ValueError("frame rate changed")
    body = swf[start:]
    if any(c in (TEXT, 37, SPRITE) and struct.unpack_from("<H", t)[0] >= FIRST_ID for c, t, _ in tags(body)):
        raise ValueError("character ids taken")
    at = next(o for c, _, o in tags(body) if c == SHOWFRAME)
    defs, sprite = captions(cues, seconds, font(body))
    extra = defs + tag(PLACE, struct.pack("<BHH", 6, DEPTH, sprite) + move(0, 0))
    out = swf[:start] + body[:at] + extra + body[at:]
    return out[:4] + struct.pack("<I", len(out)) + out[8:]


def screen(film):
    return "PlasmidTraining_" + film


def load(path, change=lambda s: s):
    """films.jsonl -> [(film, seconds, cues)], the text passed through `change` (the original-names swap)."""
    films = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    return [(f["film"], f["len"], [(c["start"], c["end"], change(c["pt"])) for c in f["cues"]]) for f in films]


def point(settings, films):
    """Gui_perobjectconfig.ini with every captioned film on its own screen."""
    names, seen = {f for f, _, _ in films}, set()
    line = "Filename=..\\FlashMovies\\%s.swf"

    def one(m):
        film = re.search(r'BackgroundMovie="\.\.\\BinkMovies\\(.*?)\.bik"', m.group(0))
        if not film or film[1] not in names or m.group(0).count(line % SHARED) != 1:
            return m.group(0)
        seen.add(film[1])
        return m.group(0).replace(line % SHARED, line % screen(film[1]))
    out = re.sub(r"(?ms)^\[[^\]\r\n]*\].*?(?=^\[|\Z)", one, settings)
    if seen != names:
        raise SystemExit("films with no section in the settings: %s" % sorted(names - seen))
    return out


def prompts(gui, films):
    """Gui.int with the "press space" texts repeated for each screen: the game looks them up by file name."""
    texts = re.search(r"(?ms)^\[%s\]\r?\n(.*?)(?=^\[|\Z)" % SHARED, gui).group(1).strip()
    return gui.rstrip() + "".join("\r\n\r\n[%s]\r\n%s" % (screen(f), texts) for f, _, _ in films) + "\r\n"
