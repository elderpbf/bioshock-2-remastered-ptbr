"""Collect the English text compiled into the game's packages, for the files the English bundle lacks.

    python -P tools/packages_en.py   ->  work/clean/packages_en.jsonl  {pkg, sec, key, en, src}

Sections and keys come from 2K's German bundle. A section is an object name and its file is the
package the object sits in, so each lookup is by (package, object), falling back to the object name
alone when only one text exists for it.
"""
import glob, json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import game, lbf, upk

STOCK = os.path.join(game.STOCK, "ContentBaked", "pc")


def keys(text):
    sec, out = None, {}
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"\[(.+)\]$", s)
        if m:
            sec = m.group(1).lower()
        elif "=" in s and sec is not None and not s.startswith(";"):
            k, v = s.split("=", 1)
            out[(sec, k.strip().lower())] = v.strip()
    return out


def config_english():
    """{(section, key): [values]} of ConfigINI.IBF; a repeated key is an array."""
    out = collections.defaultdict(list)
    for _, t in lbf.read(os.path.join(STOCK, "ConfigINI.IBF")):
        sec = None
        for line in t.splitlines():
            s = line.strip()
            m = re.match(r"\[(.+)\]$", s)
            if m:
                sec = m.group(1).split(".")[-1].split()[0].lower()
            elif "=" in s and sec is not None and not s.startswith(";"):
                k, v = s.split("=", 1)
                out[(sec, k.strip().lower())].append(v.strip())
    return out


def main():
    en = {n.lower()[:-4] for n, _ in lbf.read(os.path.join(STOCK, "Localizedint.lbf"))}
    need = {}
    for n, t in lbf.read(os.path.join(STOCK, "Localizeddeu.lbf")):
        if n.lower()[:-4] not in en:
            for (sec, key), v in keys(t).items():
                need[(n.lower()[:-4], sec, key)] = v
    allkeys = {k for _, _, k in need}
    secs = collections.defaultdict(set)
    for f, sec, key in need:
        secs[sec].add(f)
    exact, loose, objects = {}, collections.defaultdict(dict), set()
    files = sorted(glob.glob(os.path.join(game.SCRIPTS, "*.U"))) + sorted(glob.glob(os.path.join(game.PC, "Maps", "*.bsm")))
    for p in files:
        pk = upk.Package(p)
        want = pk.wanted(allkeys)
        hits = 0
        objects.update(pk.name(i).lower() for i in range(len(pk.exports)))
        for i, e in enumerate(pk.exports):
            sec = pk.name(i).lower()
            if sec not in secs or e[4] <= 0:
                continue
            for key, v in pk.texts(i, want).items():
                hits += 1
                rec = (v, os.path.basename(p))
                exact.setdefault((pk.root(i).lower(), sec, key), rec)
                loose[(sec, key)].setdefault(json.dumps(v), rec)
        print("%-28s exports %6d  texts %5d" % (os.path.basename(p), len(pk.exports), hits), flush=True)
    out, tally, miss = [], collections.Counter(), collections.Counter()
    cfg, gone = config_english(), []
    for (f, sec, key), de in need.items():
        rec = exact.get((f, sec, key))
        how = "exact"
        if rec is None and len(loose[(sec, key)]) == 1:
            rec, how = next(iter(loose[(sec, key)].values())), "loose"
        if rec is None and (sec, key) in cfg:
            v = cfg[(sec, key)]
            rec, how = (v[0] if len(v) == 1 else v, "ConfigINI.IBF"), "config"
        if rec is None:
            tally["missing"] += 1
            miss[(f, key)] += 1
            gone.append(dict(pkg=f, sec=sec, key=key, live=sec in objects))
            continue
        tally[how] += 1
        out.append(dict(pkg=f, sec=sec, key=key, en=rec[0], src=rec[1], how=how))
    with open(os.path.join(ROOT, "work", "clean", "packages_en.jsonl"), "w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(ROOT, "work", "clean", "packages_missing.jsonl"), "w", encoding="utf-8") as fh:
        for r in gone:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("needed", len(need), dict(tally), "missing whose object exists somewhere:", sum(r["live"] for r in gone))
    print("missing by key", collections.Counter({k: sum(n for (f, kk), n in miss.items() if kk == k) for _, k in miss}).most_common(20))
    print("missing by file", collections.Counter({f: sum(n for (ff, k), n in miss.items() if ff == f) for f, _ in miss}).most_common(25))


if __name__ == "__main__":
    main()
