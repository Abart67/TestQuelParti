"""Cherche des mots dans le texte complet des sources déjà inscrites (tous thèmes). À lancer AVANT toute recherche web.

Usage : python3 .claude/skills/coder-question/scripts/chercher_base.py REC "dividende|flat.?tax|plus-value" [--lot 1/2] [--n 3]
Affiche les extraits, puis les sources illisibles (à ouvrir autrement). Lit d'abord les textes archivés dans
biblioth-que (textes/), sinon télécharge la page (cache : ~/.cache/sources_base). --lot 1/2 et 2/2 : à lancer en parallèle pour les partis qui ont beaucoup de sources.
Dans une page qui traite plusieurs partis, seuls les extraits qui citent le parti ou son candidat sont gardés.
"""
import argparse
import csv
import hashlib
import html
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path

CSV = Path(__file__).resolve().parents[4] / "application_test" / "donnees" / "sources.csv"
CACHE = Path.home() / ".cache" / "sources_base"
NOMS = {"LO": "Arthaud|Lutte ouvrière", "LFI": "Mélenchon|insoumis", "PCF": "Roussel|communiste",
        "ECO": "Tondelier|cologistes", "PP": "Glucksmann|Place publique", "LFH": "Villepin|humaniste",
        "REN": "Attal|Renaissance", "HOR": "Philippe|Horizons", "LR": "Retailleau|Républicains",
        "NE": "Lisnard|Nouvelle [ÉE]nergie", "DLF": "Dupont-Aignan|Debout la France",
        "RN": "Le Pen|Bardella|Rassemblement national", "REC": "Zemmour|Knafo|Reconqu"}


def texte(url):
    """Télécharge une page (ou la reprend dans le cache) et en extrait le texte."""
    if not url.startswith("http"):
        return ""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / hashlib.md5(url.encode()).hexdigest()
    if not f.exists() or f.stat().st_size < 500:
        subprocess.run(["curl", "-sL", "-m", "20", "-A", "Mozilla/5.0", "-o", str(f), url], capture_output=True)
    if not f.exists():
        return ""
    b = f.read_bytes()
    if b[:4] == b"%PDF":
        t = subprocess.run(["pdftotext", str(f), "-"], capture_output=True).stdout.decode("utf-8", "ignore")
    else:
        t = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", b.decode("utf-8", "ignore"))
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def texte_source(r):
    """Texte d'une source : archive de biblioth-que d'abord, sinon la page elle-même."""
    from archiver import archive
    return archive(r["id"]) or texte(r["url"])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("parti")
    a.add_argument("motif")
    a.add_argument("--lot", default="1/1")
    a.add_argument("--n", type=int, default=3)
    a = a.parse_args()
    k, n = map(int, a.lot.split("/"))
    with open(CSV, encoding="utf-8-sig") as f:
        lignes = [r for r in csv.DictReader(f) if a.parti in re.split(r"\s*;\s*", r["partis"])]
    lot = lignes[k - 1::n]
    ex = ThreadPoolExecutor(20)
    taches = [(r, ex.submit(texte_source, r)) for r in lot]
    wait([t for _, t in taches], timeout=70)
    illisibles, lues = [], 0
    for r, t in taches:
        t = t.result() if t.done() else ""
        if len(t) < 500:
            illisibles.append(r["id"])
            t = ""
        else:
            lues += 1
        t = r["titre"] + " // " + t
        seul = r["partis"].strip() == a.parti
        vus, fin = 0, -999
        for m in re.finditer(a.motif, t, re.I):
            x = t[max(0, m.start() - 180):m.end() + 180]
            if m.start() - fin < 180 or not (seul or re.search(NOMS[a.parti], x)):
                continue
            print(f"{r['id']} [{r['questions']}] … {x}\n")
            vus, fin = vus + 1, m.end()
            if vus >= a.n:
                break
    print(f"{a.parti} : {len(lignes)} sources dans la base, lot {k}/{n} : {lues} lues, "
          f"{len(illisibles)} illisibles {illisibles}", flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
