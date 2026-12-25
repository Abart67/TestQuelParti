"""Compare une notice_v3.odt corrigée par l'utilisateur à la version que mesures_v3.yaml produirait.

Affiche les lignes changées, avec le titre où elles se trouvent, et les commentaires de marge. À lancer
avant toute modification de mesures_v3.yaml. Ne modifie rien ; les suppressions suivies comptent comme faites.
Usage, depuis application_test/ : python3 scripts_alt/relire_notice_v3.py fichier.odt
"""
import difflib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from generer_notice_v3 import markdown


def lignes(odt):
    t = subprocess.run(["pandoc", str(odt), "-t", "markdown", "--wrap=none", "--columns=10000"],
                       check=True, capture_output=True, text=True).stdout
    t = re.sub(r"\]\([^)]*\)|\{[^}]*\}|[\[\]*`]", "", t)
    return [re.sub(r"\s+", " ", x).strip() for x in t.splitlines() if x.strip(" -|:=+")]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        md, ref = Path(tmp) / "n.md", Path(tmp) / "n.odt"
        md.write_text(markdown(), encoding="utf-8")
        subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(ref)], check=True)
        avant, apres = lignes(ref), lignes(sys.argv[1])
    titre, vu, n = "", None, 0
    for x in difflib.ndiff(avant, apres):
        if x[0] in " +" and x[2:].startswith("#"):
            titre = x[2:].lstrip("# ")
        if x[0] in "+-":
            if titre != vu:
                print(f"\n== {titre or 'Début'}")
                vu = titre
            print(x)
            n += 1
    xml = zipfile.ZipFile(sys.argv[1]).read("content.xml").decode("utf-8")
    for c in re.findall(r"(?s)<office:annotation\b.*?</office:annotation>", xml):
        print("\n[commentaire de marge]", re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", c)).strip())
        n += 1
    print(f"\n{n} ligne(s) changée(s)")


if __name__ == "__main__":
    main()
