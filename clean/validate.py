"""Check translated batches against the rules.

    python -P clean/validate.py [NN ...]   ->  work/clean/report/NN.json, summary on stdout

A translation is work/clean/pt/NN.jsonl, {sid, pt} per line, for batch work/clean/batches/NN_*.jsonl.
Errors (must be fixed): missing or extra sid, markup that differs from the source, a double quote, empty text.
Warnings (someone looks): the catchphrase without "faria a gentileza", an English game term left in, a
subtitle much longer than the English, English Title Case, text that still reads as English or Spanish.
"""
import collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work", "clean")

TOKEN = re.compile(r"\\[nr]|%[a-z0-9]|<[^>]*>")
ENGLISH_TERMS = re.compile(r"\b(Splicers?|ADAM|EVE|Big Dadd(?:y|ies)|Little Sisters?|Big Sisters?|Vita-Chambers?|Plasmids?|Gene Tonics?|Alpha Series|Subject Delta)\b")
ENGLISH_WORDS = re.compile(r"\b(the|and|you|your|with|this|that|have|will|from|what)\b", re.I)
SPANISH_WORDS = re.compile(r"\b(el|los|las|del|una|usted|pero|muy|hacia|y|con)\b|[ñ¿¡]", re.I)
ANSI_ONLY = re.compile(r"[^\x20-\xff–—‘’“”…™\n]")


def check(src, pt):
    err, warn = [], []
    en = src.get("en") or src.get("esp") or ""
    if not pt.strip() and en.strip():
        err.append("empty")
    a, b = (collections.Counter(TOKEN.findall(t)) for t in (en, pt))
    if a != b:
        err.append("markup differs: source %s, translation %s" % (dict(a - b), dict(b - a)))
    if '"' in pt:
        err.append("double quote inside the text (write '' instead)")
    if ANSI_ONLY.search(pt):
        warn.append("character the game fonts may lack: " + ANSI_ONLY.search(pt).group(0))
    if "kindly" in en.lower() and "gentileza" not in pt.lower():
        warn.append("would you kindly without faria a gentileza")
    if ENGLISH_TERMS.search(pt):
        warn.append("English game term left: " + ENGLISH_TERMS.search(pt).group(0))
    if len(ENGLISH_WORDS.findall(pt)) >= 2:
        warn.append("reads as English")
    if not src.get("en") and len(SPANISH_WORDS.findall(pt)) >= 2:
        warn.append("reads as Spanish")
    if "speaker" in src and len(pt) > 1.2 * len(en) + 10:
        warn.append("subtitle %d%% of English" % (100 * len(pt) // max(1, len(en))))
    words = re.findall(r"[A-Za-zÀ-ÿ]+", pt)
    if 3 <= len(words) <= 8 and all(w[0].isupper() for w in words if len(w) > 3) and not pt.isupper():
        warn.append("Title Case")
    return err, warn


def main(which):
    os.makedirs(os.path.join(WORK, "report"), exist_ok=True)
    for bpath in sorted(glob.glob(os.path.join(WORK, "batches", "*.jsonl"))):
        nn = os.path.basename(bpath)[:2]
        ppath = os.path.join(WORK, "pt", nn + ".jsonl")
        if which and nn not in which:
            continue
        if not os.path.exists(ppath):
            print("%s: not translated yet" % nn)
            continue
        src = {o["sid"]: o for o in map(json.loads, open(bpath, encoding="utf-8"))}
        pts = {}
        for line in open(ppath, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                pts[o["sid"]] = o["pt"]
        rep = {"missing": sorted(set(src) - set(pts)), "extra": sorted(set(pts) - set(src)), "items": []}
        for sid, s in src.items():
            if sid in pts:
                e, w = check(s, pts[sid])
                if e or w:
                    rep["items"].append(dict(sid=sid, errors=e, warnings=w, en=s.get("en") or s.get("esp"), pt=pts[sid]))
        with open(os.path.join(WORK, "report", nn + ".json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
        print("%s: %d strings, missing %d, extra %d, errors %d, warnings %d" % (
            nn, len(src), len(rep["missing"]), len(rep["extra"]),
            sum(1 for i in rep["items"] if i["errors"]), sum(1 for i in rep["items"] if i["warnings"])))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
