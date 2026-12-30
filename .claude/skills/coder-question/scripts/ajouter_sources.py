#!/usr/bin/env python3
"""Ajoute des sources à application_test/donnees/sources.csv, sans doublon d'URL.

Usage : python3 ajouter_sources.py nouvelles.json
nouvelles.json : liste d'objets avec les clés
  type (presse, comparateur, programme, document, etude, litterature, vote),
  titre, auteur_ou_media, date, url, sujets (ex. "S6 ; S7"), partis (ex. "NE ; LR"),
  tags (questions lues dans la source, ex. "S6.4 ; S7.1" ; « S7.1? » si c'est à vérifier).
Le texte de chaque page ajoutée est aussitôt archivé dans biblioth-que (à commiter aussi).
Les identifiants P.. sont attribués à la suite. Une URL déjà présente est ignorée, sauf si le
titre contient « page exacte à préciser » (adresse de domaine seule). Écrit avec le module csv
(guillemets automatiques), fins de ligne LF.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

FICHIER = Path(__file__).resolve().parents[4] / "application_test" / "donnees" / "sources.csv"
CLES = ["type", "titre", "auteur_ou_media", "date", "url", "sujets", "partis", "tags"]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    nouvelles = json.load(open(sys.argv[1], encoding="utf-8"))
    with open(FICHIER, encoding="utf-8", newline="") as f:
        lignes = list(csv.reader(f))
    tete = lignes[0]
    manque = [c for c in ["id"] + CLES if c not in tete]
    if manque:
        sys.exit(f"Colonnes absentes de sources.csv : {manque}")
    iu = tete.index("url")
    urls = {r[iu] for r in lignes[1:]}
    n = max(int(m.group(1)) for r in lignes[1:] if (m := re.fullmatch(r"P(\d+)", r[0])))
    ajout, ignor = [], []
    for s in nouvelles:
        if inconnues := set(s) - set(CLES):
            sys.exit(f"Clés inconnues : {sorted(inconnues)} (attendu : {', '.join(CLES)})")
        s = {k: str(s.get(k, "")).strip() for k in CLES}
        if not s["titre"]:
            sys.exit(f"Source sans titre : {s}")
        if faux := [t for t in re.split(r"\s*;\s*", s["tags"]) if t and t != "aucun" and not re.fullmatch(r"S\d+\.\d\??", t)]:
            sys.exit(f"Tags mal écrits : {faux} (attendu : « S6.4 ; S7.1? »)")
        if s["url"] and s["url"] in urls and "page exacte à préciser" not in s["titre"]:
            ignor.append(s["url"])
            continue
        n += 1
        ligne = {"id": f"P{n}", **s}
        lignes.append([ligne.get(c, "") for c in tete])
        urls.add(s["url"])
        ajout.append(f"P{n}")
    with open(FICHIER, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(lignes)
    print(f"Ajoutées : {', '.join(ajout) if ajout else 'aucune'}")
    if ignor:
        print("Doublons ignorés :\n  " + "\n  ".join(ignor))
    if ajout:
        subprocess.run([sys.executable, str(Path(__file__).with_name("archiver.py")), *ajout])


if __name__ == "__main__":
    main()
