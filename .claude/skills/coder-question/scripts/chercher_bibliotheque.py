#!/usr/bin/env python3
"""Ouvre les documents déposés par l'utilisateur, page par page. Avec une requête, lance chercher.py sur ces seuls documents.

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
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

DEPOT = Path(__file__).resolve().parents[4]
DOSSIERS = [DEPOT.parent / "biblioth-que", Path("/mnt/project-files")]
BUREAU = {".docx", ".doc", ".odt", ".rtf", ".pptx", ".ppt", ".odp"}
TABLEURS = {".xlsx", ".xls", ".ods"}
IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}
TYPES = {".pdf", ".epub", ".html", ".htm", ".md", ".txt", ".csv", ".json"} | BUREAU | TABLEURS | IMAGES
MAX_OCR = 60   # pages lues au plus dans un PDF scanné
ENV = os.environ | {"OMP_THREAD_LIMIT": "1"}   # un cœur par page : bien plus rapide quand plusieurs pages sont lues à la fois
CACHE = Path.home() / ".cache" / "bibliotheque"
IGNORES = {"README.md", "CLAUDE.md", "LISEZ-MOI.md", "methode.md", "contexte.yaml", "index.csv"}
HORS_DOCUMENTS = {"textes", "moteur", "fiches"}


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


def fichiers(filtre="", autres=()):
    """Documents lisibles et leur dossier. Les textes archivés, les fiches et les fichiers de réglage n'en font pas partie."""
    out = []
    for d in DOSSIERS + [Path(x) for x in autres]:
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            rel = f.relative_to(d)
            if (f.is_file() and not any(x.startswith(".") for x in rel.parts) and f.name not in IGNORES
                    and not (d == DOSSIERS[0] and rel.parts[0] in HORS_DOCUMENTS)
                    and filtre.lower() in str(rel).lower()):
                out.append((f, d))
    return sorted(x for x in out if x[0].suffix.lower() in TYPES)


def fiches():
    """En-têtes des fiches (dossier fiches/), par chemin du document décrit."""
    out = {}
    for f in (DOSSIERS[0] / "fiches").glob("*.md"):
        t = f.read_text(encoding="utf-8")
        if t.startswith("---") and (x := yaml.safe_load(t.split("---")[1])) and x.get("fichier"):
            out[x["fichier"]] = x
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("requete", nargs="?", default="")
    a.add_argument("--fichier", default="", help="mot du nom de fichier ou du dossier")
    a.add_argument("--page", type=int)
    a.add_argument("--n", type=int, default=8)
    a.add_argument("--liste", action="store_true")
    a.add_argument("--dossier", action="append", default=[])
    a = a.parse_args()
    if a.requete:
        import chercher
        return chercher.lancer([a.requete, "--documents", "--n", str(a.n)])
    tous = fichiers(a.fichier, a.dossier)
    if not tous:
        sys.exit("Aucun document. Déposer les fichiers dans le dépôt privé « biblioth-que » (dossier a-classer/) et l'ajouter au "
                 "projet, ou les déposer dans l'onglet Contexte du projet.")
    with ThreadPoolExecutor(4) as ex:
        textes = list(ex.map(lambda x: pages(x[0]), tous))
    decrits = fiches()
    for (f, d), p in zip(tous, textes):
        nom = str(f.relative_to(d))
        if a.page:
            print(f"== {nom}, page {a.page}\n{p[a.page - 1].strip() if a.page <= len(p) else '(page absente)'}")
            continue
        vide = len("".join(p).split()) < 5 * len(p[:5])
        print(f"{nom} : {len(p)} page(s){' ; pas de texte lisible' if vide else ''}{'' if nom in decrits else ' ; sans fiche'}")
        if f.suffix.lower() in IMAGES:
            print(f"   image : ouvrir aussi le fichier avec l'outil Read ({f})")


if __name__ == "__main__":
    main()
