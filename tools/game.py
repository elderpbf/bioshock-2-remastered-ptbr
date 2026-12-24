"""Where BioShock 2 Remastered is on this machine, and where its stock copies are kept."""
import os, re, winreg

FOLDER = "BioShock 2 Remastered"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
STOCK = os.path.join(ROOT, "backup", "stock-2026-12-23")


def find():
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
        steam = winreg.QueryValueEx(k, "SteamPath")[0]
    libs = [steam]
    with open(os.path.join(steam, "steamapps", "libraryfolders.vdf"), encoding="utf-8") as f:
        libs += [p.replace("\\\\", "\\") for p in re.findall(r'"path"\s+"([^"]+)"', f.read())]
    for lib in libs:
        path = os.path.normpath(os.path.join(lib, "steamapps", "common", FOLDER))
        if os.path.exists(os.path.join(path, "ContentBaked", "pc", "Localizedint.lbf")):
            return path
    raise SystemExit(FOLDER + " not found in any Steam library")


GAME = find()
PC = os.path.join(GAME, "ContentBaked", "pc")
SCRIPTS = os.path.join(GAME, "Build", "Final", "BakedScripts", "pc")
