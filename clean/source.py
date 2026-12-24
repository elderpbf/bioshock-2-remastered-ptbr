"""Build the source for the translation: every text the game can show, from 2K's files only.

    python -P clean/source.py   ->  work/clean/units.jsonl

One unit per .int key: {file, sec, key, value, src}. `value` is the whole value in English, or in 2K's
Spanish with `alt` in French where no English exists.
- int: every key of the English bundle;
- pkg: keys of the files the English bundle lacks (layout from 2K's German bundle), with the English
  compiled into the maps and scripts, or in ConfigINI (tools/packages_en.py);
- esp+fra: such keys with no English anywhere, only when their object exists in the game. Keys whose
  object exists in no map or script are leftovers nothing can show, and are dropped.
"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import lbf, int_text

STOCK = os.path.join(ROOT, "backup", "stock-2026-12-23", "ContentBaked", "pc")
WORK = os.path.join(ROOT, "work", "clean")
# Never shown to a player: editor, compiler and debug tools, and the web server.
SKIP = {"editor", "unrealed", "scriptcompiler", "uweb", "udebugmenu", "window", "windrv", "d3ddrv", "ipdrv", "core"}


def bundle(lang):
    return {n.lower()[:-4]: {(s.lower(), k.lower()): v for s, k, v, _ in int_text.lines(t)}
            for n, t in lbf.read(os.path.join(STOCK, "Localized%s.lbf" % lang))}


def jl(name):
    return [json.loads(l) for l in open(os.path.join(WORK, name), encoding="utf-8")]


def fit(layout, en):
    """The English text(s) in the .int form the official translations use for the same key."""
    clean = lambda s: s.replace('"', "''").replace("\r\n", "\\n").replace("\n", "\\n")
    if isinstance(en, str):
        return en if en.startswith(("\"", "(")) else '"%s"' % clean(en)
    if en and en[0].startswith(("(", "\"")):  # repeated config keys, already structures
        return "(" + ",".join(en) + ")"
    return "(" + ",".join('"%s"' % clean(s) for s in en) + ")"


def main():
    en, de, es, fr = (bundle(l) for l in ("int", "deu", "esp", "fra"))
    out = [dict(file=f, sec=s, key=k, value=v, src="int") for f, kv in en.items() if f not in SKIP for (s, k), v in kv.items()]
    for r in jl("packages_en.jsonl"):
        if r["pkg"] not in SKIP:
            out.append(dict(file=r["pkg"], sec=r["sec"], key=r["key"], value=fit(de[r["pkg"]][(r["sec"], r["key"])], r["en"]), src="pkg"))
    for r in jl("packages_missing.jsonl"):
        k = (r["sec"], r["key"])
        if r["live"] and r["pkg"] not in SKIP and es.get(r["pkg"], {}).get(k):
            out.append(dict(file=r["pkg"], sec=r["sec"], key=r["key"], value=es[r["pkg"]][k], alt=fr.get(r["pkg"], {}).get(k), src="esp+fra"))
    with open(os.path.join(WORK, "units.jsonl"), "w", encoding="utf-8") as fh:
        for u in out:
            fh.write(json.dumps(u, ensure_ascii=False) + "\n")
    print("units", len(out), collections.Counter(u["src"] for u in out))


if __name__ == "__main__":
    main()
