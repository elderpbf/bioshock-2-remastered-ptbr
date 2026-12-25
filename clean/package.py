"""Zip both name options for a direct download: the game's own text files plus INSTALAR.bat, which copies one into the game.

    python -P -X utf8 clean/package.py   ->  work/clean/dist/BioShock-2-Remastered-PTBR.zip

Each option's folder mirrors the game folder (ContentBaked/pc/...), so installing is copying it over
the game; Steam's "Verify integrity of game files" undoes it. Refuses to pack untranslated strings.
"""
import os, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build

DIST = os.path.join(build.WORK, "dist")
NAME = "BioShock-2-Remastered-PTBR.zip"
VARIANTS = {"pt": "Nomes traduzidos (Paizao, Irmazona, Enxertado...)", "en": "Nomes originais (Big Daddy, Big Sister, Splicer...)"}


def main():
    missing = build.translations("pt")[1]
    if missing:
        raise SystemExit("%d strings have no translation; not packing" % len(missing))
    os.makedirs(DIST, exist_ok=True)
    path = os.path.join(DIST, NAME)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in ("LEIA-ME.txt", "INSTALAR.bat"):
            z.write(os.path.join(HERE, f), f)
        # Windows PowerShell 5.1 reads a .ps1 without BOM as ANSI and garbles the accents
        z.writestr("instalar.ps1", b"\xef\xbb\xbf" + open(os.path.join(HERE, "instalar.ps1"), "rb").read().lstrip(b"\xef\xbb\xbf"))
        for names, folder in VARIANTS.items():
            subprocess.run([sys.executable, "-P", "-X", "utf8", os.path.join(HERE, "build.py"), "--names", names], check=True)
            for f in ("Localizedint.lbf", "ConfigINI.IBF"):
                z.write(os.path.join(build.WORK, "out", names + "-names", f), "%s/ContentBaked/pc/%s" % (folder, f))
            films = os.path.join(build.WORK, "out", names + "-names", "FlashMovies")
            for f in sorted(os.listdir(films)):
                if f.startswith("PlasmidTraining_"):
                    z.write(os.path.join(films, f), "%s/ContentBaked/pc/FlashMovies/%s" % (folder, f))
    print(path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
