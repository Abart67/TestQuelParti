#!/usr/bin/env python3
"""Archive le texte des sources dans le dépôt privé « biblioth-que » (dossier textes/), pour ne plus retélécharger.

Usage : python3 archiver.py                    # lit les sources pas encore archivées
        python3 archiver.py P2712 P2713        # relit ces sources
        python3 archiver.py --etat             # montre ce qui n'a pas pu être lu, sans rien télécharger
textes/etat.csv dit pour chaque source si son texte est lisible, et sinon pourquoi. Un texte déjà archivé n'est jamais
effacé par une lecture ratée : il reste la preuve de ce que la page disait. Penser à commiter biblioth-que ensuite.
"""
import argparse
import csv
import datetime
import hashlib
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
CSV = DEPOT / "application_test" / "donnees" / "sources.csv"
BIBLIO = DEPOT.parent / "biblioth-que"
TEXTES = BIBLIO / "textes"
ETAT = TEXTES / "etat.csv"
CHAMPS = ["id", "etat", "date_lecture", "caracteres", "empreinte", "url"]
ROBOT = re.compile(r"not a bot|Just a moment|Access denied|enable JavaScript and cookies", re.I)
ABSENTE = re.compile(r"page (non trouvée|introuvable|not found)|erreur 404|404 not found", re.I)


def chemin(i):
    """textes/P2700/P2711.txt : cent fichiers au plus par dossier, pour rester lisible sur GitHub."""
    m = re.fullmatch(r"([A-Z]+)(\d+)", i)
    return TEXTES / f"{m[1]}{int(m[2]) // 100 * 100:04d}" / f"{i}.txt"


def lire_etat():
    if not ETAT.exists():
        return {}
    with open(ETAT, encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def archive(i):
    """Texte archivé d'une source, ou chaîne vide."""
    f = chemin(i) if re.fullmatch(r"[A-Z]+\d+", i) else None
    return f.read_text(encoding="utf-8") if f and f.exists() else ""


def diagnostic(url, t):
    if not url.startswith("http"):
        return "sans lien"
    if len(t) < 500:
        return "illisible"
    if ROBOT.search(t[:300]):
        return "bloquée"
    if ABSENTE.search(t[:250]):
        return "introuvable"
    if "www2.assemblee-nationale.fr/scrutins/" in url:   # ancien lien : renvoie une page générale
        return "générique"
    return "lisible"


def lire_page(url):
    from chercher_base import texte
    try:
        return texte(url)
    except Exception:
        return ""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ids", nargs="*")
    a.add_argument("--etat", action="store_true")
    a = a.parse_args()
    if not BIBLIO.is_dir():
        sys.exit("Dépôt biblioth-que absent à côté de celui-ci : l'ajouter au fil.")
    with open(CSV, encoding="utf-8-sig") as f:
        sources = list(csv.DictReader(f))
    etat = lire_etat()
    if a.etat:
        c = defaultdict(list)
        for s in sources:
            c[etat.get(s["id"], {}).get("etat", "pas encore lue")].append(s["id"])
        for k, v in sorted(c.items(), key=lambda x: -len(x[1])):
            print(f"{k} : {len(v)}" + ("" if k == "lisible" else "  " + ", ".join(v[:40]) + (" …" if len(v) > 40 else "")))
        return
    voulues = [s for s in sources if (s["id"] in a.ids if a.ids else s["id"] not in etat)]
    with ProcessPoolExecutor(12) as ex:
        textes = list(ex.map(lire_page, [s["url"].strip() for s in voulues], chunksize=4))
    # même texte servi à au moins quatre adresses : l'adresse ne mène pas à son propre contenu
    adresses = defaultdict(list)
    for s, t in zip(voulues, textes):
        u = s["url"].split("#")[0].rstrip("/")
        if len(t) >= 500 and u not in adresses[t]:
            adresses[t].append(u)
    jour = datetime.date.today().isoformat()
    for s, t in zip(voulues, textes):
        url = s["url"].strip()
        e = diagnostic(url, t)
        if e == "lisible" and len(adresses[t]) >= 4 and url.split("#")[0].rstrip("/") != adresses[t][0]:
            e = "générique"
        f = chemin(s["id"])
        if e != "lisible" and f.exists():
            print(f"{s['id']} : page devenue « {e} », texte archivé conservé.")
            continue
        if e == "lisible":
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(t.strip() + "\n", encoding="utf-8")
        etat[s["id"]] = {"id": s["id"], "etat": e, "date_lecture": jour, "caracteres": len(t) if e == "lisible" else 0,
                         "empreinte": hashlib.md5(t.encode()).hexdigest()[:12] if e == "lisible" else "", "url": url}
    TEXTES.mkdir(exist_ok=True)
    ordre = {s["id"]: k for k, s in enumerate(sources)}
    with open(ETAT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(etat.values(), key=lambda r: ordre.get(r["id"], 10**9)))
    print(f"{len(voulues)} sources lues :", dict(Counter(etat[s["id"]]["etat"] for s in voulues)))


if __name__ == "__main__":
    main()
