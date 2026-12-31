# -*- coding: utf-8 -*-
"""
Contrôle complet, à lancer avant de dire qu'un travail est fini (aussi exécuté par GitHub à chaque envoi).

    python scripts/controle.py            # tout (environ 10 s)
    python scripts/controle.py --rapide   # sans ouvrir l'application

Code de sortie 1 si un point bloque. Les points « à revoir » n'empêchent pas la publication.
"""
import csv
import json
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RACINE), str(RACINE / "scripts")]
import notices  # noqa: E402

bloquants, revoir = [], []


def donnees():
    r = subprocess.run([sys.executable, str(RACINE / "scripts/valider.py"), "--court"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        bloquants.append("données invalides :\n" + (r.stdout + r.stderr).strip())
    sources = notices.lire_csv("sources.csv")
    bloquants.extend(f"sources.csv : numéro {i} utilisé {n} fois" for i, n in Counter(s["id"] for s in sources).items() if n > 1)
    connus = {r["question"] for r in notices.lire_csv("positions.csv")}
    if faux := [f"{s['id']} ({t})" for s in sources for t in re.split(r"\s*;\s*", s.get("tags", "")) if t and t != "aucun" and t.rstrip("?") not in connus]:
        bloquants.append(f"sources.csv : tags inconnus : {', '.join(faux[:10])}")
    urls = Counter(s["url"].strip().rstrip("/") for s in sources if s["url"].strip())
    if n := sum(1 for v in urls.values() if v > 1):
        revoir.append(f"{n} adresses inscrites plusieurs fois dans sources.csv")
    dates = {s["id"]: s["date"][:4] for s in sources}
    vieux, sans = [], []
    for r in notices.lire_csv("positions.csv"):
        ids = re.findall(r"[A-Z]+\d+", r["sources"])
        if r["confiance"] == "solide" and not any(dates.get(i, "") >= "2025" for i in ids):
            (vieux if ids else sans).append(f"{r['question']} {r['parti']}")
    if sans:
        revoir.append(f"{len(sans)} positions « Solide » sans source liée : {', '.join(sans)}")
    if vieux:
        revoir.append(f"{len(vieux)} positions « Solide » dont les sources liées sont antérieures à 2025 : {', '.join(vieux)}")


def notices_a_jour():
    v = notices.empreinte(notices.etat_donnees())
    if not notices.REFERENCE.exists() or json.loads(notices.REFERENCE.read_text(encoding="utf-8"))["version"] != v:
        bloquants.append("notices en retard sur les données : python scripts/notices.py generer")
    for f in (notices.IDEAUX, notices.POSITIONS):
        if not f.exists():
            bloquants.append(f"{f.name} absent : python scripts/notices.py generer")
            continue
        ch, pb = notices.comparer(f)
        if ch or pb:
            bloquants.append(f"{f.name} : {len(ch)} changement(s) à la main non reporté(s), {len(pb)} problème(s) : "
                             "python scripts/notices.py verifier")


def application():
    import moteur as m
    from streamlit.testing.v1 import AppTest
    d = m.charger(RACINE / "donnees")
    familles = m.classification(d)
    for p in d.sigles:
        for mode, qids in (("complet", d.qids), ("reduit", m.tirer_questions(d, random.Random(p)))):
            at = AppTest.from_file(str(RACINE / "app.py"), default_timeout=60).run()
            at.session_state["answers"] = {q: m.LETTRES[int(x)] if (x := d.rangs.loc[p, q]) == x else "B" for q in qids}
            at.session_state["mode"], at.session_state["qids"] = mode, list(qids)
            at.session_state["nav"], at.session_state["q_idx"] = "Questionnaire", len(qids)
            at.run()
            at.button(key="btn_validate").click().run()
            if at.exception:
                bloquants.append(f"application : erreur avec les réponses de {p} ({mode}) : {at.exception[0].value}")
                continue
            r, a = at.session_state["results"]["rattachement"], at.session_state["results"]["parts"]
            # Avec 17 questions, un parti très proche peut passer devant (LO et LFI) : seule la famille est vérifiée.
            if mode == "complet" and r["parti_proche"] != p:
                bloquants.append(f"application : les réponses de {p} donnent {r['parti_proche']}")
            if r["famille"] != familles[p] or r["famille"] != familles[r["parti_proche"]]:
                bloquants.append(f"application : les réponses de {p} ({mode}) donnent la famille {r['famille']}")
            if a.sum() != 100 or a.index[0] != r["famille"]:
                bloquants.append(f"application : pourcentages d'appartenance incohérents avec les réponses de {p} ({mode}) : {a.to_dict()}")
    for nav in ("Accueil", "Profil des partis", "Méthodologie"):
        at.session_state["nav"] = nav
        if at.run().exception:
            bloquants.append(f"application : erreur sur la page {nav}")
    # Parcours du réduit : accueil, sas, deux réponses, retour par l'accueil ; le tirage ne doit pas changer.
    at = AppTest.from_file(str(RACINE / "app.py"), default_timeout=60).run()
    at.button(key="btn_start").click().run()
    at.button(key="btn_reduit").click().run()
    tirage = list(at.session_state["qids"])
    for _ in range(2):
        at.radio[0].set_value("B").run()
        next(b for b in at.button if b.label.startswith("Suivante")).click().run()
    at.sidebar.radio[0].set_value("Accueil").run()
    at.button(key="btn_start").click().run()
    reprise = at.button(key="btn_reduit").label
    at.button(key="btn_reduit").click().run()
    if at.exception or [d.sujet_de[c] for c in tirage] != list(dict.fromkeys(d.sujet_de.values())):
        bloquants.append(f"application : tirage du questionnaire réduit incorrect : {tirage}")
    elif reprise != f"Reprendre à la question 3 sur {len(tirage)}" or list(at.session_state["qids"]) != tirage or at.session_state["q_idx"] != 2:
        bloquants.append(f"application : le questionnaire réduit ne reprend pas où il était (« {reprise} »)")


def main():
    donnees()
    notices_a_jour()
    if "--rapide" not in sys.argv and not bloquants:
        application()
    if revoir:
        print(f"À REVOIR ({len(revoir)})", *("  ! " + x for x in revoir), sep="\n", end="\n\n")
    if bloquants:
        print(f"BLOQUANT ({len(bloquants)})", *("  ✗ " + x for x in bloquants), sep="\n")
        return 1
    print("CONTRÔLE RÉUSSI : données, notices" + ("" if "--rapide" in sys.argv else " et application") + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
