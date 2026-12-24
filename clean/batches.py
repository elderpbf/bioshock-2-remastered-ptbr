"""Turn the source units into unique strings and cut what still needs translating into batches.

    python -P clean/batches.py   ->  work/clean/strings.jsonl, memory.jsonl, batches/NN_kind.jsonl

Never rerun once work/clean/pt exists: sids would shift.

A string is the text between quotes ({sid, en} or {sid, esp, fra}), translated once however many keys
use it. Two kinds need no translator:
- memory: exact English already translated in the published BioShock 1 (its clean translation), when
  that translation is unambiguous -> memory.jsonl {sid, pt};
- same: a diary page equal to a subtitle except for case, punctuation, tags and outer line breaks. It
  points to the subtitle's sid ({"same": sid, "pre", "post"}), so page and audio always agree.
"""
import collections, glob, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WORK = os.path.join(ROOT, "work", "clean")
B1 = os.path.join(ROOT, "..", "BioShock-Remastered", "work", "clean")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import int_text

KINDS = ["sub", "log", "quest", "manual", "game", "ui", "sign", "espfra"]
SIZE = 52000  # source characters per batch; long batches degrade toward the end
# Values the game compares or loads, not text it shows.
CODE_KEYS = {("narrativecollectible", "type"), ("bioshock2", "start"), ("shockgame", "class")}
OUTER = re.compile(r"^((?:\\[nr]|\s)*)(.*?)((?:\\[nr]|\s)*)$", re.S)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\\[nr]|<[^>]*>", " ", s.lower())).strip()


def kind(u):
    f, k = u["file"], u["key"]
    if u["src"] == "esp+fra":
        return "espfra"
    if f == "subtitles":
        return "sub"
    if k in ("entry", "relevantlevel", "creatorfriendlyname") or f.startswith("levelspecific"):
        return "log"
    if f.startswith("quests"):
        return "quest"
    if f.startswith("manual") or f == "narrativecollectible":
        return "manual"
    if f in ("gui", "engine", "startup", "gfwl", "bioshock2"):
        return "ui"
    return "sign" if k == "subtitle" else "game"


def memory():
    pt, tm = {}, collections.defaultdict(set)
    for p in glob.glob(os.path.join(B1, "pt", "*.jsonl")):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                pt[o["sid"]] = o["pt"]
    for line in open(os.path.join(B1, "strings.jsonl"), encoding="utf-8"):
        s = json.loads(line)
        if s["en"] and s["sid"] in pt:
            a, b = int_text.pieces(s["en"]), int_text.pieces(pt[s["sid"]])
            if len(a) == len(b):
                for (_, x), (_, y) in zip(a, b):
                    tm[x].add(y)
    return {k: next(iter(v)) for k, v in tm.items() if len(v) == 1}


def main():
    if glob.glob(os.path.join(WORK, "pt", "*.jsonl")):
        raise SystemExit("work/clean/pt already has translations; rerunning would shift the sids")
    units = [json.loads(l) for l in open(os.path.join(WORK, "units.jsonl"), encoding="utf-8")]
    strings, by_text = [], {}
    for u in units:
        ps = int_text.pieces(u["value"])
        alt = int_text.pieces(u.get("alt") or "")
        u["sids"] = []
        for i, (fld, t) in enumerate(ps):
            fra = alt[i][1] if len(alt) == len(ps) else None
            key = (t, fra) if u["src"] == "esp+fra" else t
            if key not in by_text:
                by_text[key] = len(strings)
                s = dict(sid=len(strings), kind=kind(u), where="%s [%s] %s%s" % (u["file"], u["sec"], u["key"], "" if fld in (None, "Text") else "." + fld))
                s.update(dict(esp=t, fra=fra) if u["src"] == "esp+fra" else dict(en=t))
                if u["key"] == "subtitles" and fld == "Text":
                    s["speaker"] = ps[i + 1][1] if i + 1 < len(ps) and ps[i + 1][0] == "Speaker" else ""
                if (u["file"], u["key"]) in CODE_KEYS or not re.search(r"[A-Za-zÀ-ÿ]", re.sub(r"\\[nr]|%\w|^\(R=\d.*\)$", "", t)):
                    s["keep"] = True
                strings.append(s)
            u["sids"].append(by_text[key])
    tm = memory()
    subs = {}
    for s in strings:
        if s["kind"] == "sub" and "speaker" in s and norm(s["en"]):
            subs.setdefault(norm(s["en"]), s)
    mem, todo = [], collections.defaultdict(list)
    tally = collections.Counter()
    for s in strings:
        if s.get("keep"):
            tally["keep"] += 1
            continue
        twin = subs.get(norm(s.get("en", "")))
        if twin and twin["sid"] < s["sid"]:
            a, b = OUTER.match(s["en"]), OUTER.match(twin["en"])
            if a.group(2).count("\\n") == b.group(2).count("\\n") and ("<" in s["en"]) == ("<" in twin["en"]):
                s.update(same=twin["sid"], pre=a.group(1), post=a.group(3))
                tally["same"] += 1
                continue
        if s.get("en") in tm:
            mem.append(dict(sid=s["sid"], pt=tm[s["en"]]))
            tally["memory"] += 1
            continue
        todo[s["kind"]].append(s)
        tally["translate"] += 1
    dump = lambda path, rows: open(path, "w", encoding="utf-8").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    dump(os.path.join(WORK, "units.jsonl"), units)
    dump(os.path.join(WORK, "strings.jsonl"), strings)
    dump(os.path.join(WORK, "memory.jsonl"), mem)
    bdir = os.path.join(WORK, "batches")
    shutil.rmtree(bdir, ignore_errors=True)
    os.makedirs(bdir)
    size = lambda s: len(s.get("en") or s["esp"]) + 25  # a string costs something even when short
    n = 0
    small = todo.pop("espfra", []) + todo.pop("sign", [])
    groups = [(k, todo[k]) for k in KINDS if todo.get(k)] + [("sign", small)]
    for k, rows in groups:
        total = sum(map(size, rows))
        parts = max(1, round(total / SIZE))
        acc, part, buf = 0, 1, []
        for s in rows:
            buf.append(s)
            acc += size(s)
            if acc >= total * part / parts or s is rows[-1]:
                n += 1
                dump(os.path.join(bdir, "%02d_%s.jsonl" % (n, k)), [{x: r[x] for x in ("sid", "en", "esp", "fra", "speaker", "where") if r.get(x) is not None} for r in buf])
                print("%02d_%-7s %5d strings %7d chars" % (n, k, len(buf), sum(len(r.get("en") or r["esp"]) for r in buf)))
                buf, part = [], part + 1
    print("strings", len(strings), dict(tally))


if __name__ == "__main__":
    main()
