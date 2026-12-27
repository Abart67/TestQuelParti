"""Étape 1 du classement supervisé : extrait des sources de Q1 les passages utiles, noms masqués.

Usage (depuis la racine du dépôt) :
  python3 application_test/donnees_alt/supervise/extraire_anonyme.py            # titres et pages
  python3 application_test/donnees_alt/supervise/extraire_anonyme.py --titres   # titres seuls, sans réseau

Écrit extraits_anonymes_q1.csv (indicateur, extrait) SANS identifiant de source, et trace_q1.csv
(numéro d'extrait -> identifiant), à n'ouvrir qu'à l'étape 4. N'ouvre ni positions.csv ni questions.yaml.
"""
import argparse
import csv
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE / ".claude" / "skills" / "coder-question" / "scripts"))
from chercher_base import texte  # noqa: E402  (lecture des pages, avec cache hors dépôt)

CSV = RACINE / "application_test" / "donnees" / "sources.csv"

MOTIFS = {
    "Q1.1": r"\bISF\b|\bIFI\b|imp[oô]t sur la fortune|fortune immobili|fortune financi|grandes? fortunes|ultra.?riches|"
            r"milliardaires|Zucman|imp[oô]t plancher|patrimoine|h[ée]ritage|successions?\b|donations?\b|droits de mutation|"
            r"taxe fonci[eè]re|Dutreil|assurance.vie",
    "Q1.2": r"imp[oô]ts? sur les soci[ée]t[ée]s|\bCVAE\b|\bC3S\b|\bCFE\b|imp[oô]ts? de production|surtaxe|superprofits?|"
            r"surprofits?|cr[ée]dit d.imp[oô]t recherche|\bCIR\b|aides? (?:publiques )?aux entreprises|niches? fiscales?|"
            r"rachats? d.actions|taxe sur les salaires|fiscalit[ée] des entreprises|multinationales",
    "Q1.3": r"imp[oô]t sur le revenu|tranches?\b|bar[eè]me|flat.?tax|pr[ée]l[eè]vement forfaitaire|\bPFU\b|dividendes?|"
            r"plus.values?|revenus? du capital|quotient (?:familial|conjugal)|d[ée]fiscalis|imp[oô]t universel|"
            r"hauts? revenus|revenu maximum|\bCDHR\b|heures suppl[ée]mentaires",
}

# Personnes, partis, groupes et sites à masquer. « Zucman » est gardé : c'est le nom courant d'une mesure.
PERSONNES = r"""Nathalie Arthaud|Arthaud|Jean-Luc M[ée]lenchon|M[ée]lenchon|Fabien Roussel|Roussel|Marine Tondelier|Tondelier|
Rapha[eë]l Glucksmann|Glucksmann|Dominique de Villepin|de Villepin|Villepin|Gabriel Attal|Attal|[ÉE]douard Philippe|Edouard Philippe|
Bruno Retailleau|Retailleau|David Lisnard|Lisnard|Nicolas Dupont.Aignan|Dupont.Aignan|\bNDA\b|Marine Le Pen|Le Pen|Jordan Bardella|Bardella|
[ÉE]ric Zemmour|Eric Zemmour|Zemmour|Sarah Knafo|Knafo|Emmanuel Macron|Macron|S[ée]bastien Lecornu|Lecornu|Fran[cç]ois Bayrou|Bayrou|
Michel Barnier|Barnier|Laurent Wauquiez|Wauquiez|Xavier Bertrand|G[ée]rald Darmanin|Darmanin|Bruno Le Maire|Le Maire|
Fran[cç]ois Ruffin|Ruffin|Cl[ée]mentine Autain|Autain|Olivier Faure|Faure|Fran[cç]ois Hollande|Hollande|Nicolas Sarkozy|Sarkozy|
Manuel Bompard|Bompard|Mathilde Panot|Panot|[ÉE]ric Coquerel|Coquerel|Cyrielle Chatelain|Chatelain|Sandrine Rousseau|Rousseau|
Boris Vallaud|Vallaud|Bernard Cazeneuve|Cazeneuve|Am[ée]lie de Montchalin|Montchalin|[ÉE]ric Ciotti|Ciotti|Marion Mar[ée]chal|Mar[ée]chal|
Jean-Philippe Tanguy|Tanguy|Philippe Juvin|Juvin|Charles de Courson|Courson|Val[ée]rie P[ée]cresse|P[ée]cresse|Rima Hassan|Manon Aubry|
Aur[ée]lie Trouv[ée]|Philippe Brun|Eva Sas|[ÉE]va Sas|Nicolas Sansu|Sansu|Florian Philippot|Philippot|Fran[cç]ois Asselineau|Asselineau|
Philippe Poutou|Poutou|Anasse Kazib|Kazib|Jean Lassalle|Lassalle|Philippe de Villiers|Villiers|G[ée]rard Larcher|Larcher|
Karim Bouamrane|J[ée]r[oô]me Guedj|Guedj|S[ée]gol[eè]ne Royal|Delphine Batho|Batho|Bruno Gollnisch|Laurent Jacobelli|S[ée]bastien Chenu|
Edwige Diaz|Christine Lavarde|Bernard Delcros|Emmanuel Capus|Gr[ée]gory Blanc|Vincent Capo-Canellas|Damien Maudet|Avec [ÉE]douard(?: 2027)?|R[ée]veiller l.Europe""".replace("\n", "")
PARTIS = r"""Lutte ouvri[eè]re|La France insoumise|France insoumise|insoumis(?:es?)?|Parti communiste(?: fran[cç]ais)?|communistes?|
Les [ÉE]cologistes|[ÉE]cologistes?|Europe [ÉE]cologie(?: Les Verts)?|EELV|Place publique|Parti socialiste|socialistes?|La France humaniste|
France humaniste|humanistes?|Renaissance|macronistes?|macronie|Horizons|MoDem|Les R[ée]publicains|R[ée]publicains|Droite r[ée]publicaine|
Nouvelle [ÉE]nergie|Debout la France|Debout.la.France|Rassemblement national|frontistes?|l[ée]p[ée]nistes?|Front national|Reconqu[eê]te ?!?|
Nouveau Front populaire|\bNFP\b|\bNUPES\b|Ensemble pour la R[ée]publique|\bEPR\b|\bLIOT\b|\bGDR\b|\bUDR\b|\bUDI\b|\bNPA\b|
R[ée]volution permanente|Union populaire|L.Avenir en commun|avenir en commun|AEC|l.extr[eê]me.gauche|l.extr[eê]me.droite|
extr[eê]me.gauche|extr[eê]me.droite|la gauche|la droite|le bloc central|bloc central""".replace("\n", "")
SIGLES = r"\b(?:LO|LFI|PCF|ECO|PP|PS|LFH|REN|HOR|LR|NE|DLF|RN|REC|FN)\b"
SITES = r"\b[\w.-]*\.(?:fr|com|eu|org|net|vote|app|io|co)\b(?:/\S*)?"


def masquer(t):
    t = re.sub(SITES, "[SITE]", t)
    t = re.sub(PERSONNES, "[X]", t, flags=re.I)
    t = re.sub(r"\b(?:M\. |Mme )?Philippe\b", "[X]", t)
    t = re.sub(PARTIS, "[P]", t, flags=re.I)
    t = re.sub(SIGLES, "[P]", t)
    return re.sub(r"(\[[XP]\][\s,/;'’-]*){2,}", "[X] ", t)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--titres", action="store_true")
    a.add_argument("--n", type=int, default=6, help="extraits par source et par indicateur")
    a.add_argument("--rayon", type=int, default=220)
    a = a.parse_args()
    with open(CSV, encoding="utf-8-sig") as f:
        src = [r for r in csv.DictReader(f) if re.search(r"\bQ1\b", r["questions"])]
    if a.titres:
        pages = [""] * len(src)
    else:
        with ThreadPoolExecutor(16) as ex:
            pages = list(ex.map(lambda r: texte(r["url"]), src))
    lignes, vus, illisibles = [], set(), []
    for r, p in zip(src, pages):
        illisible, p = len(p) < 500, masquer(p)     # masquer AVANT de couper : un nom tronqué échapperait au masque
        if not a.titres and illisible:
            illisibles.append(r["id"])
        for ind, motif in MOTIFS.items():
            morceaux = [r["titre"]] if re.search(motif, r["titre"], re.I) else []
            fin, k = -1, 0
            for m in re.finditer(motif, p, re.I):
                if m.start() <= fin or k >= a.n:
                    continue
                d, fin = max(0, m.start() - a.rayon), m.end() + a.rayon
                morceaux.append(p[d:fin])
                k += 1
            for x in morceaux:
                x = masquer(x).strip()     # titres, et noms isolés par la découpe
                cle = re.sub(r"\W+", "", x.lower())
                if cle and (ind, cle) not in vus:
                    vus.add((ind, cle))
                    lignes.append((ind, x, r["id"]))
    random.Random(2027).shuffle(lignes)          # l'ordre de la base trahirait les partis
    lignes.sort(key=lambda x: x[0])
    with open(ICI / "extraits_anonymes_q1.csv", "w", encoding="utf-8", newline="") as f, \
         open(ICI / "trace_q1.csv", "w", encoding="utf-8", newline="") as g:
        w, t = csv.writer(f), csv.writer(g)
        w.writerow(["n", "indicateur", "extrait"])
        t.writerow(["n", "source"])
        for n, (ind, x, s) in enumerate(lignes, 1):
            w.writerow([n, ind, x])
            t.writerow([n, s])
    print(len(src), "sources ;", len(lignes), "extraits ;", len(illisibles), "pages illisibles")


if __name__ == "__main__":
    main()
