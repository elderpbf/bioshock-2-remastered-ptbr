"""Split .int values into translatable pieces and put them back.

A value is either plain text or holds double-quoted strings, alone or inside ( ) structures:
"text", ("a","b"), ((Text="..",Speaker=".."),..). Only the text between the quotes is ever handed to
a translator, so the structure cannot be damaged. A quote inside a text is written '' in these files.
"""
import re

QUOTED = re.compile(r'"([^"]*)"')
FIELD = re.compile(r"(\w+)\s*=\s*$")


def pieces(value):
    """-> [(field or None, text)]; an unquoted value is one piece."""
    if '"' not in value:
        return [(None, value)] if value and not value.startswith("(") else []
    return [((FIELD.search(value[:m.start()]) or [None, None])[1], m.group(1)) for m in QUOTED.finditer(value)]


def rebuild(value, texts):
    """The value with its pieces replaced, in order, by `texts`."""
    if '"' not in value:
        return texts[0] if texts else value
    it = iter(texts)
    out = QUOTED.sub(lambda m: '"%s"' % next(it), value)
    if next(it, None) is not None:
        raise ValueError("more texts than pieces")
    return out


def lines(text):
    """-> [(section, key, value, line number)] with the names as written; comments skipped."""
    sec, out = None, []
    for n, line in enumerate(text.splitlines()):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1]
        elif "=" in s and sec is not None and not s.startswith(";"):
            k, v = s.split("=", 1)
            out.append((sec, k.strip(), v.strip(), n))
    return out
