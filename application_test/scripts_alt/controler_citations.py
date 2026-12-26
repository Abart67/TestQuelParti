"""Contrôle donnees_alt/citations.csv : une position par parti et par mesure, avec une citation courte et sa source.

1. Complétude : chaque parti a une position sur chaque mesure, dans l'échelle de citations_echelles.yaml.
2. Exactitude : la citation figure mot pour mot dans le texte de la source (téléchargé, gardé hors du dépôt).
3. Cohérence, par indicateur d'origine : deux partis de mêmes positions sur toutes ses mesures mais de notes
   différentes ; ou un parti au moins aussi à droite (ou à gauche) partout, mais noté moins fermement.
   Note comparée : O x (1 + M / 3), de notes_indicateurs.csv. C'est un signal à examiner, pas une correction.
N'écrit rien. Usage, depuis application_test/ : python3 scripts_alt/controler_citations.py [Q5] [--hors-ligne]
"""
import csv
import html
import itertools as it
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE.parent / ".claude/skills/coder-question/scripts"))
from chercher_base import texte  # noqa: E402

PARTIS = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()
SANS_CITATION = {"déduite"}
# Clause « position révolutionnaire » décidée par l'utilisateur : LO est à gauche par règle, donc hors comparaison.
CLAUSE_LO = {"Q1", "Q2", "Q3", "Q4", "Q5", "Q7", "Q8"}


def lire(chemin):
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def aplatir(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("’", "'")
    return re.sub(r"[^\w']+", " ", s).strip()


def lire_source(url):
    """Texte de la source ; un message X se lit par l'accès public oEmbed."""
    if not re.match(r"https://(x|twitter)\.com/\w+/status/\d+", url):
        return texte(url)
    adresse = "https://publish.twitter.com/oembed?omit_script=1&url=" + url.replace("//x.com", "//twitter.com")
    r = subprocess.run(["curl", "-sL", "-m", "20", adresse], capture_output=True, text=True).stdout
    try:
        return html.unescape(re.sub(r"<[^>]+>", " ", json.loads(r)["html"]))
    except (ValueError, KeyError):
        return ""


def verifier(lignes, sources):
    ids = sorted({l["source"] for l in lignes if l["citation"]})
    with ThreadPoolExecutor(12) as ex:
        T = dict(zip(ids, ex.map(lambda i: aplatir(lire_source(sources[i]["url"])), ids)))
    etat = {}
    for l in lignes:
        c = l["citation"]
        if not c:
            etat[id(l)] = "sans citation"
        elif aplatir(c) in T[l["source"]]:
            etat[id(l)] = "exacte"
        else:
            etat[id(l)] = "source illisible" if len(T[l["source"]]) < 1000 else "INTROUVABLE"
    return etat


def coherence(q, ech, pos, notes):
    partis = [p for p in PARTIS if not (p == "LO" and q in CLAUSE_LO)]
    par_ind = defaultdict(list)
    for m, d in ech.items():
        par_ind[d["indicateur"]].append(m)
    for ind, ms in par_ind.items():
        print(f"\n{ind} (mesures : {', '.join(ech[m]['nom'] for m in ms)})")
        v = {p: tuple(pos[m, p] for m in ms) for p in partis}
        n = {p: notes[q, ind, p] for p in partis}
        groupes = defaultdict(list)
        for p in partis:
            groupes[v[p]].append(p)
        for g in groupes.values():
            if len({n[p][0] for p in g}) > 1:
                print("  MÊMES POSITIONS, NOTES DIFFÉRENTES : " + ", ".join(f"{p} {n[p][1]}" for p in g))
        for a, b in it.permutations(partis, 2):
            if v[a] != v[b] and all(x >= y for x, y in zip(v[a], v[b])) and n[a][0] > n[b][0] + 1e-9:
                print(f"  ORDRE INVERSÉ : {a} {n[a][1]} noté plus à gauche que {b} {n[b][1]}, "
                      f"mais jamais plus à gauche dans ses positions {v[a]} / {v[b]}")


def main():
    choix = [a for a in sys.argv[1:] if a.startswith("Q")]
    E = yaml.safe_load(open(RACINE / "donnees_alt/citations_echelles.yaml", encoding="utf-8"))
    sources = {r["id"]: r for r in lire(RACINE / "donnees/sources.csv")}
    notes = {}
    for r in lire(RACINE / "donnees_alt/notes_indicateurs.csv"):
        if r["O"]:
            o, m = int(r["O"]), int(r["M"])
            notes[r["question"], r["indicateur"], r["parti"]] = (o * (1 + m / 3), f"{m}/{o:+d}")
    tout, erreurs = lire(RACINE / "donnees_alt/citations.csv"), 0
    for q in choix or E:
        L = [l for l in tout if l["question"] == q]
        pos = {(l["mesure"], l["parti"]): int(l["position"]) for l in L}
        manque = [(m, p) for m in E[q] for p in PARTIS if (m, p) not in pos]
        hors = [k for k, x in pos.items() if x not in E[q][k[0]]["echelle"]]
        inconnues = [l["source"] for l in L if l["source"] not in sources]
        sansmot = [(l["mesure"], l["parti"]) for l in L if not l["citation"] and l["nature"] not in SANS_CITATION]
        print(f"== {q} : {len(L)} positions, {len(E[q])} mesures ; nature :", dict(Counter(l["nature"] for l in L)))
        print("manquantes :", manque or "aucune", "| hors échelle :", hors or "aucune",
              "| sources inconnues :", inconnues or "aucune", "| citation absente :", sansmot or "aucune")
        erreurs += len(manque) + len(hors) + len(inconnues) + len(sansmot)
        if "--hors-ligne" not in sys.argv and not inconnues:
            etat = verifier(L, sources)
            print("citations :", dict(Counter(etat.values())))
            for l in L:
                if etat[id(l)] in ("INTROUVABLE", "source illisible"):
                    print(f"  {etat[id(l)]} : {l['mesure']} {l['parti']} {l['source']} « {l['citation'][:90]} »")
                    erreurs += etat[id(l)] == "INTROUVABLE"
        vieux = [f"{l['mesure']} {l['parti']} ({l['date'][:4]})" for l in L if l["date"][:4] < "2025" and l["citation"]]
        print("antérieures à 2025 :", ", ".join(vieux) or "aucune")
        coherence(q, E[q], pos, notes)
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
