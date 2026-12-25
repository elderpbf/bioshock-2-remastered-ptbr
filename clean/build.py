"""Assemble the translation into game files, from 2K's files only.

    python -P clean/build.py              ->  work/clean/out/pt-names/   (names translated: Paizão, Enxertado)
    python -P clean/build.py --names en   ->  work/clean/out/en-names/   (the game's names: Big Daddy, Splicer)
    python -P clean/build.py --test       round trip: every string rewritten with its own source text

Each folder holds Localizedint.lbf, ConfigINI.IBF and FlashMovies/ (the captioned plasmid films). Base: the stock English bundle; files it lacks
take their section and key layout from 2K's German bundle. A string with no translation keeps its
source text and is counted, loudly.
"""
import glob, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WORK = os.path.join(ROOT, "work", "clean")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
import film_subs, int_text, lbf

STOCK = os.path.join(ROOT, "backup", "stock-2026-12-23", "ContentBaked", "pc")
FILM_SCREEN = os.path.join(ROOT, "backup", "stock-2026-12-23", "FlashMovies", film_subs.SHARED + ".swf")
LORE = "NarrativeCollectible.ini"
# Labels of the Lore Items, only in ConfigINI (key, English) -> Portuguese, as in BioShock 1.
LORE_LABELS = {("friendlyname", "Newspaper"): "Jornal", ("friendlyname", "Journal"): "Diário", ("useverbtext", "Collect"): "Coletar"}


def jl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def translations(names, test=False):
    """-> ({sid: text}, [sids with no translation])"""
    strings = jl(os.path.join(WORK, "strings.jsonl"))
    src = {s["sid"]: s.get("en") if s.get("en") is not None else s["esp"] for s in strings}
    if test:
        return src, []
    pt = {o["sid"]: o["pt"] for o in jl(os.path.join(WORK, "memory.jsonl"))}
    for p in sorted(glob.glob(os.path.join(WORK, "pt", "*.jsonl"))):
        pt.update((o["sid"], o["pt"]) for o in jl(p))
    if names == "en":
        import names_en
        pt = {k: names_en.transform(v) for k, v in pt.items()}
    out, missing = {}, []
    for s in strings:
        sid = s["sid"]
        if s.get("keep"):
            out[sid] = src[sid]
        elif sid in pt:
            out[sid] = pt[sid]
        elif "same" in s and s["same"] in pt:
            out[sid] = s["pre"] + int_text_strip(pt[s["same"]]) + s["post"]
        else:
            out[sid] = src[sid]
            missing.append(sid)
    return out, missing


def int_text_strip(t):
    import batches
    return batches.OUTER.match(t).group(2)


def patch(text, units, tr, keep_unknown):
    """The file text with each unit's value replaced; with keep_unknown False, other keys are left out."""
    last = {(s.lower(), k.lower()): n for s, k, _, n in int_text.lines(text)}
    at = {last[(u["sec"], u["key"])]: u for u in units}
    if len(at) != len(units):
        raise SystemExit("two units on one line")
    known = set(last.values()) | {n for *_, n in int_text.lines(text)}
    out = []
    for n, line in enumerate(text.splitlines(keepends=True)):
        if n in at:
            body = line.rstrip("\r\n")
            head, rest = body.split("=", 1)
            pad = rest[:len(rest) - len(rest.lstrip())]
            tail = rest[len(rest.rstrip()):]
            out.append(head + "=" + pad + int_text.rebuild(at[n]["value"], [tr[i] for i in at[n]["sids"]]) + tail + line[len(body):])
        elif keep_unknown or n not in known:
            out.append(line)
    return "".join(out)


def drop_empty(text):
    """Remove sections left with no key, so dead objects do not ship as empty headers."""
    out, head = [], []
    for line in text.splitlines(keepends=True):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            head = [line]
        elif "=" in s:
            out += head + [line]
            head = []
        elif head:
            head.append(line)
        else:
            out.append(line)
    return "".join(out)


def lore(text, units, tr):
    """NarrativeCollectible.ini: the same entries as the .int, under [ShockDesignerClasses.<name>] headers, plus labels."""
    by, done = {(u["sec"], u["key"]): u for u in units}, set()
    out, sec = [], None
    for line in text.splitlines(keepends=True):
        s = line.strip()
        body = line.rstrip("\r\n")
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1].split(".")[-1].lower()
        elif "=" in s and sec and not s.startswith(";"):
            head, val = body.split("=", 1)
            k = (sec, head.strip().lower())
            if k in by and k[1] != "type":
                # the ini holds the bare text, with real double quotes where the .int writes two single ones
                src = " ".join(t for _, t in int_text.pieces(by[k]["value"])).replace("''", '"')
                if src.strip() != val.strip().strip('"').strip():
                    raise SystemExit("lore entry differs between ini and int: %s" % (k,))
                line = head + "=" + " ".join(tr[i] for i in by[k]["sids"]).replace("''", '"') + line[len(body):]
                done.add(k)
            elif (k[1], val.strip().strip('"')) in LORE_LABELS:
                line = head + "=" + int_text.rebuild(val, [LORE_LABELS[(k[1], val.strip().strip('"'))]]) + line[len(body):]
        out.append(line)
    left = {k for k in by if k[1] != "type"} - done
    if left:
        raise SystemExit("lore entries not found in the ini: %s" % sorted(left)[:5])
    return "".join(out)


def assemble(tr):
    per = {}
    for u in jl(os.path.join(WORK, "units.jsonl")):
        per.setdefault(u["file"], []).append(u)
    lore_units = per["narrativecollectible"]
    entries = []
    for name, text in lbf.read(os.path.join(STOCK, "Localizedint.lbf")):
        mine = per.pop(name.lower()[:-4], None)
        entries.append((name, patch(text, mine, tr, True) if mine else text))
    stock_files = len(entries)
    for name, text in lbf.read(os.path.join(STOCK, "Localizeddeu.lbf")):
        mine = per.pop(name.lower()[:-4], None)
        if mine:
            entries.append((name[:-4] + ".int", drop_empty(patch(text, mine, tr, False))))
    if per:
        raise SystemExit("units for files found in neither bundle: %s" % sorted(per))
    config = [(n, lore(t, lore_units, tr) if n == LORE else t) for n, t in lbf.read(os.path.join(STOCK, "ConfigINI.IBF"))]
    return entries, stock_files, config


def write_films(out, entries, config, names):
    """The captioned screens in out/FlashMovies; -> entries and config that lead to them."""
    import names_en
    films = film_subs.load(os.path.join(WORK, "films.jsonl"), names_en.transform if names == "en" else lambda s: s)
    folder = os.path.join(out, "FlashMovies")
    os.makedirs(folder, exist_ok=True)
    for old in glob.glob(os.path.join(folder, film_subs.screen("*"))):
        os.remove(old)
    stock = open(FILM_SCREEN, "rb").read()
    for film, seconds, cues in films:
        path = os.path.join(folder, film_subs.screen(film) + ".swf")
        with open(path, "wb") as f:
            f.write(film_subs.add(stock, cues, seconds))
        shutil.copyfile(FILM_SCREEN + ".gsc", path + ".gsc")   # the engine's glyph cache for the same font
    return ([(n, film_subs.prompts(t, films) if n.lower() == "gui.int" else t) for n, t in entries],
            [(n, film_subs.point(t, films) if n == "Gui_perobjectconfig.ini" else t) for n, t in config], len(films))


def test():
    tr, _ = translations("pt", test=True)
    entries, n, config = assemble(tr)
    stock = lbf.read(os.path.join(STOCK, "Localizedint.lbf"))
    bad = [a[0] for a, b in zip(entries, stock) if a != b]
    print("stock files rebuilt: %d, different: %s" % (n, bad or "none"))
    # added files: read back, every unit present with its own text
    units = {(u["file"], u["sec"], u["key"]): u["value"] for u in jl(os.path.join(WORK, "units.jsonl")) if u["src"] != "int"}
    got = {(name.lower()[:-4], s.lower(), k.lower()): v for name, t in entries[n:] for s, k, v, _ in int_text.lines(t)}
    print("added files: %d, keys %d, units %d, equal: %s" % (len(entries) - n, len(got), len(units), got == units))
    lore_now, lore_stock = dict(config)[LORE], dict(lbf.read(os.path.join(STOCK, "ConfigINI.IBF")))[LORE]
    diff = [(a, b) for a, b in zip(lore_stock.splitlines(), lore_now.splitlines()) if a.replace('"', "").strip() != b.replace('"', "").strip()]
    other = [b for a, b in diff if b.split("=", 1)[1].strip('"') not in LORE_LABELS.values()]
    print("lore lines changed: %d labels, %d others" % (len(diff) - len(other), len(other)))
    if bad or other or got != units:
        raise SystemExit("round trip FAILED")
    print("round trip OK")


def main():
    if "--test" in sys.argv:
        return test()
    names = "en" if "--names" in sys.argv and sys.argv[sys.argv.index("--names") + 1] == "en" else "pt"
    tr, missing = translations(names)
    entries, _, config = assemble(tr)
    out = os.path.join(WORK, "out", names + "-names")
    os.makedirs(out, exist_ok=True)
    entries, config, films = write_films(out, entries, config, names)
    lbf.write(os.path.join(out, "Localizedint.lbf"), entries)
    lbf.write(os.path.join(out, "ConfigINI.IBF"), config)
    print("%s: files %d, strings %d, still in the source language: %d, captioned films %d" % (names, len(entries), len(tr), len(missing), films))


if __name__ == "__main__":
    main()
