#!/usr/bin/env python3
"""Analyse le texte d'un document de biblioth-que et prépare sa fiche, qui sert ensuite de contexte à la recherche.

Usage : python3 analyser_document.py documents/partis/DLF/DLF_2026-12-10_livret_justice.pdf [--ecrire]
Le script relève ce qui se compte : versions déjà présentes dans la base et phrases qui diffèrent, mesures rattachées à un
sous-indicateur (avec la page et la position déjà codée), mots caractéristiques, textes de loi, chiffres, mots à ajouter aux
champs lexicaux. --ecrire crée fiches/<nom>.md. Claude lit ensuite le document et complète « Lecture ».
Les rattachements sont des propositions : aucun ne change une position.
"""
import argparse
import re
import sys
from collections import Counter

import numpy as np

import archiver
import chercher_bibliotheque as cb
from moteur_recherche import BIBLIO, Index, NOMS, VIDES, lire_csv, mots, racines

VERBE = re.compile(r"^(?:[\d\W]*\s)?(?:Ne pas |Se |S['’])?[A-ZÉÈ][\wéèêâîôûç]*(?:er|ir|re)\b")
LOIS = re.compile(r"(?:loi|ordonnance|décret|directive|règlement)\s(?:n°\s?[\d-]+|du \d{1,2}(?:er)? \w+ \d{4}|de \d{4}|[A-Z]\w+)"
                  r"|articles? [LR]?\.? ?\d+[\d-]*(?: (?:du|de la) (?:Code|Constitution)[\w' ]{0,25})?|Code (?:de|du|des) [\w' ]{4,25}")
CHIFFRES = re.compile(r"\d[\d ,.]*\s?(?:%|ans?\b|mois\b|euros?\b|€|milliards?|millions?|places?\b|postes?\b)[\w' ]{0,30}")


def phrases(t):
    """Phrases et puces d'une page, remises sur une ligne."""
    t = re.sub(r"\n\s*\d{1,2}\s*\n", "\n", t)                 # numéro de mesure isolé par la mise en page
    t = re.sub(r"\s*\n\s*[•▪●-]\s+|\n\s*\n", " ¶ ", t)
    t = re.sub(r"\s+", " ", t)
    return [p.strip(" ¶") for p in re.split(r"¶|(?<=[.;:!?])\s+(?=[\dA-ZÉÈÀ•«])", t) if len(p.split()) >= 4]


def grammes(t, n=6):
    m = mots(t)
    return {" ".join(m[i:i + n]) for i in range(len(m) - n + 1)}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("fichier")
    a.add_argument("--ecrire", action="store_true")
    a = a.parse_args()
    f = BIBLIO / a.fichier
    if not f.is_file():
        sys.exit(f"Fichier absent : {f}")
    ix, ps = Index(), cb.pages(f)
    tout = "\n".join(ps)
    out = []

    # 1. Versions déjà dans la base
    g, sac, proches = grammes(tout), Counter(mots(tout)), []
    for s in ix.sources:
        if t := archiver.archive(s["id"]):
            if len(t) < 20 * len(tout) and (h := grammes(t)):
                if len(g & h) > .3 * min(len(g), len(h)) and len(h) > 50:
                    autre = Counter(mots(t))          # mêmes mots, sans tenir compte de l'ordre, que la mise en page change
                    proches.append((2 * (sac & autre).total() / (sac.total() + autre.total()), s, h))
    proches.sort(key=lambda x: -x[0])
    identique = proches[0][1] if proches and proches[0][0] > .996 else None
    out.append("## Versions dans la base\n")
    out += [f"- {s['id']} ({s['date']}) : {r:.1%} de mots communs. {s['titre'][:110]}" for r, s, _ in proches[:6]] or ["- Aucune."]
    for r, s, h in proches[:4]:
        if s is not identique and r > .8:
            neuves = [p for t in ps for p in phrases(t) if (x := grammes(p, 3)) and len(x & grammes(archiver.archive(s["id"]), 3)) < .6 * len(x)]
            out += [f"\nPhrases du document absentes ou différentes dans {s['id']} :"] + ([f"- {p}" for p in neuves[:12]] or ["- aucune"])

    # 2. Mesures et sous-indicateurs
    partis = [p for p in NOMS if f"/partis/{p}/" in "/" + a.fichier] or \
             [p for p, m in NOMS.items() if len(re.findall(m, tout)) >= 3]
    codees = {(r["indicateur"], r["parti"]): r for r in lire_csv("positions.csv")}
    lignes, tags, vues = [], Counter(), set()
    for n, t in enumerate(ps, 1):
        for p in phrases(t):
            cle = " ".join(mots(p))[:45]
            if not VERBE.match(p) or cle in vues:
                continue
            vues.add(cle)
            q = ix.deviner(p)
            j = int(q.argmax())
            tag = ix.ids_si[j] if q[j] >= .4 else ""
            if tag:
                tags[tag] += q[j]
            c = codees.get((tag, partis[0])) if len(partis) == 1 else None
            lignes.append(f"| {n} | {p[:230].replace('|', '/')} | {tag + ' (' + format(q[j], '.0%') + ')' if tag else '–'} | "
                          f"{(c['modalite'] or '–') + ', moyens ' + (c['moyens'] or '–') + ', ' + c['confiance'] if c else '–'} |")
    out += ["\n## Mesures relevées\n", "| Page | Mesure | Sous-indicateur proposé | Position en place (orientation, moyens) |", "| --- | --- | --- | --- |", *lignes]

    # 3. Mots caractéristiques : fréquents ici, rares dans la base
    df = np.diff(ix.M.indptr)
    formes, nb = {}, Counter()
    for w in re.findall(r"[^\W\d_]{4,}", tout.lower()):
        for r in racines(w):
            formes.setdefault(r, Counter())[w] += 1
            nb[r] += 1
    poids = {r: (1 + np.log(n)) * np.log(len(ix.src) / (1 + (df[ix.racines[r]] if r in ix.racines else 0))) for r, n in nb.items() if n >= 2}
    rares = [formes[r].most_common(1)[0][0] for r in sorted(poids, key=poids.get, reverse=True)[:25]]
    suites, w = Counter(), re.findall(r"[^\W_]+", tout.lower())
    for x in zip(w, w[1:], w[2:]):
        if x[0] not in VIDES and x[2] not in VIDES and min(len(x[0]), len(x[2])) > 3:
            suites[" ".join(x)] += 1
    out += ["\n## Mots caractéristiques\n", "- **Mots** : " + ", ".join(rares),
            "- **Expressions répétées** : " + (", ".join(x for x, n in suites.most_common(12) if n > 1) or "aucune"),
            "- **Textes cités** : " + (", ".join(dict.fromkeys(re.sub(r"\s+", " ", x) for x in LOIS.findall(tout))) or "aucun"),
            "- **Chiffres** : " + (", ".join(list(dict.fromkeys(re.sub(r"\s+", " ", x).strip() for x in CHIFFRES.findall(tout)))[:20]) or "aucun")]
    connus = set().union(*ix.mots_si)
    manque = [m for m in rares if not set(racines(m)) & connus]
    out.append("- **Absents des champs lexicaux** (à ajouter s'ils sont utiles) : " + (", ".join(manque) or "aucun"))

    m = re.match(r"([^_]+)_(\d{4}(?:-\d\d){0,2})_([^_]+)_(.+)", f.stem)
    tete = ["---", f"fichier: {a.fichier}", f"titre: {(m[3] + ' ' + m[4]).replace('_', ' ').capitalize() if m else f.stem}",
            f"auteur: {m[1] if m else ''}", f"date: \"{m[2] if m else ''}\"", "type: " + ("programme" if partis and "/partis/" in "/" + a.fichier else "document"),
            f"partis: [{', '.join(partis)}]", f"source: {identique['id'] if identique else ''}",
            f"tags: [{', '.join(t for t, _ in tags.most_common(8))}]", f"pages: {len(ps)}", "---"]
    texte = "\n".join(tete + [f"\n# {f.stem.replace('_', ' ')}\n", "## Lecture\n", "(à compléter par Claude après lecture)\n"] + out) + "\n"
    cible = BIBLIO / "fiches" / f"{f.stem}.md"
    if a.ecrire and cible.exists():
        sys.exit(f"{cible.name} existe déjà : la modifier à la main, ou la supprimer d'abord.")
    if a.ecrire:
        cible.write_text(texte, encoding="utf-8")
        print(f"fiches/{cible.name} créée.")
    print(texte)


if __name__ == "__main__":
    main()
