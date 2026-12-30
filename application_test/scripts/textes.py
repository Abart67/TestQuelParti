# -*- coding: utf-8 -*-
"""Lecture et écriture de questions.yaml et methode.yaml dans une mise en forme fixe.

L'écriture garde l'en-tête (commentaires du début) et refuse un fichier dont la mise en forme a été
changée à la main, pour ne rien perdre.
"""
import json
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
QUESTIONS = RACINE / "donnees" / "questions.yaml"
METHODE = RACINE / "donnees" / "methode.yaml"
LETTRES = "ABCD"


def _q(s):
    return json.dumps(s, ensure_ascii=False)


def _entete(texte):
    lignes = []
    for ligne in texte.split("\n"):
        if ligne and not ligne.startswith("#"):
            break
        lignes.append(ligne)
    return "".join(x + "\n" for x in lignes)


def _questions(d, entete):
    o = [entete + "themes:"]
    for t in d["themes"]:
        o += [f"  - id: {t['id']}", f"    nom: {t['nom']}"]
    o += ["", "sujets:"]
    for s in d["sujets"]:
        o += [f"  - id: {s['id']}", f"    theme: {s['theme']}", f"    titre: {_q(s['titre'])}",
              f"    enjeu: {_q(s['enjeu'])}", "    syntheses:"]
        o += [f"      {x}: {_q(s['syntheses'][x])}" for x in LETTRES] + ["    precisions:"]
        for x in LETTRES:
            p = s["precisions"][x]
            o += [f"      {x}:", f"        titre: {_q(p['titre'])}", f"        texte: {_q(p['texte'])}"]
        o += ["    questions:"]
        for i in s["questions"]:
            o += [f"      - id: {i['id']}", f"        nom: {_q(i['nom'])}", f"        mesure: {_q(i['mesure'])}"]
            o += [f"        {c}: {_q(i[c])}" for c in ("appui", "a_noter") if i.get(c)]
            o += ["        positions:"] + [f"          {x}: {_q(i['positions'][x])}" for x in LETTRES]
    return "\n".join(o) + "\n"


def _methode(d, entete):
    o = [entete + "regles:"]
    for r in d["regles"]:
        o += [f"  - nom: {_q(r['nom'])}", f"    texte: {_q(r['texte'])}"]
    return "\n".join(o) + "\n"


FORMES = {QUESTIONS: _questions, METHODE: _methode}


def lire(chemin):
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def ecrire(chemin, d):
    actuel = chemin.read_text(encoding="utf-8")
    entete = _entete(actuel)
    if FORMES[chemin](yaml.safe_load(actuel), entete) != actuel:
        raise SystemExit(f"{chemin.name} : mise en forme inattendue (modifié à la main ?), rien n'est écrit. "
                         "Reporter le changement directement dans ce fichier.")
    chemin.write_text(FORMES[chemin](d, entete), encoding="utf-8")
