#!/usr/bin/env python3
"""Cherche dans les documents déposés par l'utilisateur (PDF, Word, .odt, .md, .txt), page par page (BM25).

Usage : python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py "syndicats magistrats" [--fichier DLF] [--n 8]
        python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py --liste
        python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py --fichier Livret --page 12
Dossiers lus : le dépôt privé « biblioth-que » cloné à côté de celui-ci, et les fichiers déposés dans le projet
(/mnt/project-files). --dossier en ajoute un autre.
Ces documents sont privés : ne pas en copier le texte dans ce dépôt, qui est public.
"""
import argparse
import math
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from chercher_bm25 import B, K1, mots

DEPOT = Path(__file__).resolve().parents[4]
DOSSIERS = [DEPOT.parent / "biblioth-que", Path("/mnt/project-files")]
TYPES = {".pdf", ".docx", ".odt", ".md", ".txt"}
IGNORES = {"README.md", "modele_fiche.md"}


def pages(f):
    if f.suffix.lower() == ".pdf":
        t = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True).stdout.decode("utf-8", "ignore")
        return t.split("\f")[:-1] or [""]
    if f.suffix.lower() in (".docx", ".odt"):
        return [subprocess.run(["pandoc", "-t", "plain", "--wrap=none", str(f)], capture_output=True).stdout.decode("utf-8", "ignore")]
    return [f.read_text(encoding="utf-8", errors="ignore")]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("requete", nargs="?", default="")
    a.add_argument("--fichier", default="", help="mot du nom de fichier ou du dossier")
    a.add_argument("--page", type=int)
    a.add_argument("--n", type=int, default=8)
    a.add_argument("--liste", action="store_true")
    a.add_argument("--dossier", action="append", default=[])
    a = a.parse_args()
    fichiers = sorted((f, d) for d in DOSSIERS + [Path(x) for x in a.dossier] if d.is_dir() for f in d.rglob("*")
                      if f.suffix.lower() in TYPES and f.name not in IGNORES and ".git" not in f.parts
                      and a.fichier.lower() in str(f.relative_to(d)).lower())
    if not fichiers:
        sys.exit("Aucun document. Déposer des PDF dans le dépôt privé « biblioth-que » (dossier pdfs/) et l'ajouter au "
                 "projet, ou les déposer dans l'onglet Contexte du projet.")
    with ThreadPoolExecutor(8) as ex:
        textes = list(ex.map(lambda x: pages(x[0]), fichiers))
    docs = [(str(f.relative_to(d)), p) for (f, d), p in zip(fichiers, textes)]
    vides = [n for n, p in docs if len("".join(p).split()) < 20 * min(len(p), 5)]
    if a.liste or (not a.requete and not a.page):
        for n, p in docs:
            print(f"{n} : {len(p)} page(s){' ; ILLISIBLE (scan, OCR nécessaire)' if n in vides else ''}")
        return
    if a.page:
        for n, p in docs:
            print(f"== {n}, page {a.page}\n{p[a.page - 1].strip() if a.page <= len(p) else '(page absente)'}")
        return
    q = set(mots(a.requete))
    if not q:
        sys.exit("Requête vide.")
    blocs = []
    for n, ps in docs:
        for k, t in enumerate(ps, 1):
            t = t.split()
            for i in range(0, max(1, len(t)), 200):
                x = " ".join(t[i:i + 250])
                m = mots(x)
                blocs.append((n, k, len(m), Counter(y for y in m if y in q), x))
    moyenne = sum(b[2] for b in blocs) / len(blocs) or 1
    df = Counter(y for b in blocs for y in b[3])
    idf = {y: math.log(1 + (len(blocs) - df[y] + .5) / (df[y] + .5)) for y in q}
    notes = {}
    for n, k, long, c, x in blocs:
        s = sum(idf[y] * v * (K1 + 1) / (v + K1 * (1 - B + B * long / moyenne)) for y, v in c.items())
        if s > notes.get((n, k), (0,))[0]:
            notes[n, k] = (s, x)
    for (n, k), (s, x) in sorted(notes.items(), key=lambda z: -z[1][0])[:a.n]:
        i = next((m.start() for m in re.finditer(r"\S+", x) if set(mots(m[0])) & q), 0)
        print(f"{n}, page {k}  ({s:.1f})\n    … {x[max(0, i - 120):i + 330]} …\n")
    if not notes:
        print("Aucun passage.")
    if vides:
        print("Illisibles (scan, OCR nécessaire) :", ", ".join(vides))


if __name__ == "__main__":
    main()
