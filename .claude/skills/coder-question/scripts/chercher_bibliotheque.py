#!/usr/bin/env python3
"""Cherche dans les documents déposés par l'utilisateur, page par page (BM25).

Usage : python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py "syndicats magistrats" [--fichier DLF] [--n 8]
        python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py --liste
        python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py --fichier Livret --page 12
Dossiers lus : le dépôt privé « biblioth-que » cloné à côté de celui-ci, et les fichiers déposés dans le projet
(/mnt/project-files). --dossier en ajoute un autre.
Formats : PDF (scannés compris), Word, .odt, .rtf, présentations, tableurs (une page par feuille), .epub (par chapitre),
.html, .md, .txt, .csv, .json, images. Audio, vidéo et archives .zip ne sont pas lus : ils sont signalés.
Ces documents sont privés : ne pas en copier le texte dans ce dépôt, qui est public.
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from chercher_bm25 import B, K1, mots

DEPOT = Path(__file__).resolve().parents[4]
DOSSIERS = [DEPOT.parent / "biblioth-que", Path("/mnt/project-files")]
BUREAU = {".docx", ".doc", ".odt", ".rtf", ".pptx", ".ppt", ".odp"}
TABLEURS = {".xlsx", ".xls", ".ods"}
IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}
TYPES = {".pdf", ".epub", ".html", ".htm", ".md", ".txt", ".csv", ".json"} | BUREAU | TABLEURS | IMAGES
MAX_OCR = 60   # pages lues au plus dans un PDF scanné
ENV = os.environ | {"OMP_THREAD_LIMIT": "1"}   # un cœur par page : bien plus rapide quand plusieurs pages sont lues à la fois
CACHE = Path.home() / ".cache" / "bibliotheque"
IGNORES = {"README.md", "modele_fiche.md"}


def lancer(*cmd):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, timeout=60, env=ENV).stdout.decode("utf-8", "ignore")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def convertir(f, vers, dossier):
    """Conversion par LibreOffice, avec un profil par appel pour pouvoir convertir plusieurs fichiers à la fois."""
    lancer("soffice", f"-env:UserInstallation=file://{dossier}/profil", "--headless", "--convert-to", vers, "--outdir", dossier, f)


def ocr(image):
    return lancer("tesseract", image, "-", "-l", "fra") if shutil.which("tesseract") else ""


def pages_pdf(f, dossier):
    ps = lancer("pdftotext", "-layout", f, "-").split("\f")[:-1] or [""]
    if len("".join(ps).split()) >= 20 * min(len(ps), 5):
        return ps
    if not shutil.which("tesseract"):   # PDF scanné en images
        return ps
    lancer("pdftoppm", "-r", "150", "-gray", "-l", MAX_OCR, "-png", f, Path(dossier) / "p")
    with ThreadPoolExecutor(4) as ex:
        lues = list(ex.map(ocr, sorted(Path(dossier).glob("p-*.png"))))
    return lues if len("".join(lues).split()) > len("".join(ps).split()) else ps


def lire(f):
    ext = f.suffix.lower()
    with tempfile.TemporaryDirectory() as d:
        if ext == ".pdf":
            return pages_pdf(f, d)
        if ext in BUREAU:
            convertir(f, "pdf", d)
            return pages_pdf(p, d) if (p := Path(d) / (f.stem + ".pdf")).exists() else [""]
        if ext in TABLEURS:   # une « page » par feuille
            convertir(f, "csv:Text - txt - csv (StarCalc):59,34,76,1,,0,false,true,false,false,false,-1", d)
            return [f"[feuille {c.stem[len(f.stem) + 1:]}] " + c.read_text(encoding="utf-8", errors="ignore")
                    for c in sorted(Path(d).glob("*.csv"), key=lambda c: c.stat().st_mtime_ns)] or [""]
        if ext in IMAGES:
            return [ocr(f)]
        if ext == ".epub":   # une « page » par chapitre
            return re.split(r"\n(?=# )", lancer("pandoc", "-t", "markdown", "--wrap=none", f))
        if ext in (".html", ".htm"):
            return [lancer("pandoc", "-f", "html", "-t", "plain", "--wrap=none", f)]
    return [f.read_text(encoding="utf-8", errors="ignore")]


def pages(f):
    """Texte par page, gardé en cache hors du dépôt tant que le fichier ne change pas."""
    st = f.stat()
    c = CACHE / hashlib.md5(f"{f}|{st.st_size}|{st.st_mtime_ns}|{bool(shutil.which('tesseract'))}".encode()).hexdigest()
    if c.exists():
        return json.loads(c.read_text(encoding="utf-8"))
    p = lire(f)
    if any(x.strip() for x in p):
        CACHE.mkdir(parents=True, exist_ok=True)
        c.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    return p


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("requete", nargs="?", default="")
    a.add_argument("--fichier", default="", help="mot du nom de fichier ou du dossier")
    a.add_argument("--page", type=int)
    a.add_argument("--n", type=int, default=8)
    a.add_argument("--liste", action="store_true")
    a.add_argument("--dossier", action="append", default=[])
    a = a.parse_args()
    tous = sorted((f, d) for d in DOSSIERS + [Path(x) for x in a.dossier] if d.is_dir() for f in d.rglob("*")
                  if f.is_file() and not any(x.startswith(".") for x in f.relative_to(d).parts) and f.name not in IGNORES
                  and a.fichier.lower() in str(f.relative_to(d)).lower())
    fichiers = [x for x in tous if x[0].suffix.lower() in TYPES]
    non_lus = [str(f.relative_to(d)) for f, d in tous if f.suffix.lower() not in TYPES]
    if non_lus:
        print("Format non lu :", ", ".join(non_lus), "\n")
    if not fichiers:
        sys.exit("Aucun document. Déposer les fichiers dans le dépôt privé « biblioth-que » (dossier pdfs/) et l'ajouter au "
                 "projet, ou les déposer dans l'onglet Contexte du projet.")
    with ThreadPoolExecutor(4) as ex:
        textes = list(ex.map(lambda x: pages(x[0]), fichiers))
    docs = [(str(f.relative_to(d)), p) for (f, d), p in zip(fichiers, textes)]
    vides = [n for n, p in docs if len("".join(p).split()) < 5 * len(p[:5])]
    if images := [str(f) for f, _ in fichiers if f.suffix.lower() in IMAGES]:
        print("Images : le texte est lu ci-dessous ; pour un graphique, un tableau ou une affiche, ouvrir le fichier avec l'outil Read :",
              *images, "", sep="\n  ")
    if a.liste or (not a.requete and not a.page):
        for n, p in docs:
            print(f"{n} : {len(p)} page(s){' ; pas de texte lisible' if n in vides else ''}")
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
        print("Sans texte lisible :", ", ".join(vides))


if __name__ == "__main__":
    main()
