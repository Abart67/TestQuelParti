#!/usr/bin/env python3
"""Cherche dans toute la base (sources archivées et documents de l'utilisateur), de la plus à la moins pertinente.

Usage : python3 chercher.py "impôt fortune financière" [--parti RN] [--tag Q1.1] [--question Q1] [--n 10]
        python3 chercher.py "peines planchers" --par-parti          # les 2 meilleures sources de chacun des 13 partis
        python3 chercher.py "retraites" --famille droite            # partis des familles calculées par l'application
        python3 chercher.py "école" --documents                     # documents de l'utilisateur seulement, avec la page
Indiquer --tag quand le sous-indicateur est connu : c'est ce qui améliore le plus les résultats. Sinon la recherche le
devine et affiche sa devinette, avec la position déjà codée. Un parti nommé dans la requête est reconnu. « Hors de Q… » montre
les sources proches de la requête mais rangées ailleurs. Le classement sert à choisir quoi lire : il ne prouve rien.
"""
import argparse
import re
import signal

from moteur_recherche import DEPOT, Index, NOMS, decoupe, lire_csv, racines

# Noms reconnus dans une requête : sans majuscule ni accent obligatoires, sauf pour les noms qui sont aussi des mots courants.
PARTIS = {"LO": "arthaud|lutte ouvri[eè]re", "LFI": "m[eé]lenchon|insoumise?s?", "PCF": "roussel|parti communiste",
          "ECO": "tondelier|[eé]cologistes", "PP": "glucksmann|(?-i:Place publique)", "LFH": "villepin|france humaniste",
          "REN": "attal|(?-i:Renaissance)", "HOR": "[eé]douard philippe|(?-i:Horizons)", "LR": "retailleau|les r[eé]publicains",
          "NE": "lisnard|nouvelle [eé]nergie", "DLF": "dupont[- ]aignan|debout la france",
          "RN": "le pen|bardella|rassemblement national", "REC": "zemmour|knafo|reconqu[eê]te"}


def partis_de_famille(mot):
    import sys
    sys.path.insert(0, str(DEPOT / "application_test"))
    import moteur
    d = moteur.charger(DEPOT / "application_test" / "donnees")
    f = moteur.classification(d)
    return [p for p in NOMS if mot.lower() in str(f[p]).lower()]


def partis_cites(requete):
    """Partis nommés dans la requête, et la requête sans leurs noms."""
    trouves = [p for p, m in PARTIS.items() if re.search(rf"\b(?:{m})\b", requete, re.I) or re.search(rf"\b{p}\b", requete)]
    if len(trouves) != 1:
        return trouves, requete
    reste = re.sub(rf"\b{trouves[0]}\b", " ", re.sub(rf"\b(?:{PARTIS[trouves[0]]})\b", " ", requete, flags=re.I))
    return (trouves, reste) if racines(reste) else (trouves, requete)


def une_source(ix, r, q, k, taille=70):
    s, ps = ix.sources[k], r["passages"]
    ici = ix.src[ps] == k
    texte, page = ix.extrait(ps[ici][r["detail"][ici].argmax()], q, taille)
    lieu = f"  [{s.get('document') or s['url']}, page {page}]" if s.get("fichier") else ""
    etat = ix.etat.get(s["id"], "lisible")
    avis = ([] if etat == "lisible" or lieu else [f"page {etat} : titre seul"]) + ([] if r["exact"][k] > 0 else ["proche par le sens, aucun mot de la requête"])
    print(f"{s['id']}  {s['date']}  {s['type']}  {s['titre'][:130]}{lieu}")
    print(" ; ".join([f"    tags : {s.get('tags') or 'aucun'}", *avis]))
    print(f"    … {texte} …\n" if texte else "")


def afficher(ix, r, q, n, qid=None):
    note, brut = r["note"], r["brut"]
    montres = [k for k in (-note).argsort(kind="stable")[:n] if note[k] > 0]
    if not montres:
        print("Aucune source.\n")
    for k in montres:
        une_source(ix, r, q, k)
    # sans l'aide du questionnaire, ces sources seraient en tête : sujet voisin, ou tag oublié
    ailleurs = [k for k in (-brut).argsort(kind="stable")[:n] if r["exact"][k] > 0 and k not in montres and qid not in ix.questions[k]]
    if qid and ailleurs:
        print(f"-- Hors de {qid}, mais proches de la requête (sujet voisin, ou question à ajouter) :")
        for k in ailleurs[:3 if n > 2 else 1]:
            une_source(ix, r, q, k, 35)


def lancer(args=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("requete")
    a.add_argument("--parti", choices=list(NOMS))
    a.add_argument("--tag", help="sous-indicateur, ex. Q12.3")
    a.add_argument("--question", help="ne garder que les sources de cette question, ex. Q12")
    a.add_argument("--par-parti", action="store_true")
    a.add_argument("--famille", help="mot d'une famille de partis : droite, gauche, centre, nationale…")
    a.add_argument("--documents", action="store_true")
    a.add_argument("--n", type=int, default=10)
    a = a.parse_args(args)
    ix = Index()
    if a.tag and a.tag not in ix.ids_si:
        raise SystemExit(f"Sous-indicateur inconnu : {a.tag}")
    if not (a.parti or a.par_parti or a.famille):
        cites, reste = partis_cites(a.requete)
        if len(cites) == 1:
            a.parti, a.requete = cites[0], reste
            print(f"Parti reconnu : {a.parti}")
        elif cites:
            print(f"Plusieurs partis nommés ({', '.join(cites)}) : relancer avec --parti pour chacun.")
    q = set(racines(ix.etendre(a.requete)))
    if not q:
        raise SystemExit("Requête vide.")
    if a.documents and not any(s.get("fichier") for s in ix.sources):
        raise SystemExit("Aucun document déposé.")
    p = ix.deviner(ix.etendre(a.requete))
    ordre = [ix.ids_si.index(a.tag)] if a.tag else [j for j in (-p).argsort()[:3] if p[j] >= .1]
    print("Sous-indicateur indiqué :" if a.tag else "Sous-indicateurs devinés (préciser --tag si c'est le bon) :",
          " ; ".join(f"{ix.ids_si[j]} {ix.si[j]['nom']}" + ("" if a.tag else f" ({p[j]:.0%})") for j in ordre) or "aucun, la requête sort du questionnaire", "\n")
    qid = ix.q_si[ordre[0]] if ordre and (a.tag or p[ordre[0]] >= .4) and not a.question else None
    partis = list(NOMS) if a.par_parti else partis_de_famille(a.famille) if a.famille else [a.parti]
    if not partis:
        raise SystemExit(f"Aucune famille ne contient « {a.famille} ».")
    codees = {(r["indicateur"], r["parti"]): r for r in lire_csv("positions.csv")}
    for parti in partis:
        if len(partis) > 1:
            print(f"== {parti}")
        if parti and ordre and (r := codees.get((ix.ids_si[ordre[0]], parti))):
            print(f"Position déjà codée sur {r['indicateur']} : orientation {r['modalite'] or 'non classée'}, "
                  f"moyens {r['moyens'] or 'sans outil connu'} ({r['confiance']}) : "
                  f"{r['justification']} [{r['sources'] or 'sans source'}]\n")
        afficher(ix, ix.chercher(a.requete, parti, a.question, a.tag, a.documents), q, 2 if len(partis) > 1 else a.n, qid)
    illisibles = [s["id"] for s in ix.sources if ix.etat.get(s["id"], "lisible") != "lisible" and not s.get("fichier")
                  and (partis == [None] or set(partis) & set(decoupe(s["partis"]))) and (not a.question or a.question in decoupe(s["questions"]))]
    if illisibles and not a.documents:
        print(f"{len(illisibles)} sources du périmètre sont sans texte (titre seul), à ouvrir autrement au besoin : "
              + ", ".join(illisibles[:15]) + (" …" if len(illisibles) > 15 else ""))


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)   # « | head » ne doit pas afficher d'erreur
    lancer()
