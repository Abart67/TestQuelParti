"""Prépare une contre-expertise à l'aveugle par un autre modèle (ChatGPT, Gemini…). N'écrit rien dans le dépôt.

Produit dans DOSSIER : un dossier texte par question (cadre, indicateurs et leurs quatre réponses, extraits par parti),
un classeur (extraits, sources, grille) et une grille vide. Nos notes, lettres et justifications n'y figurent jamais.
Les extraits reprennent des textes de presse : les garder pour un usage privé, ne pas les publier.
Usage, depuis application_test/ : python3 scripts_alt/exporter_contre_expertise.py DOSSIER
"""
import csv
import pickle
import re
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import yaml
from openpyxl import Workbook
from openpyxl.styles import Font

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE.parent / ".claude/skills/coder-question/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chercher_base import NOMS, texte  # noqa: E402
from coder_echelle import questions  # noqa: E402
from controler_citations import lire_source  # noqa: E402
from generer_notice_qualitative import cadres  # noqa: E402

TEXTES = Path.home() / ".cache" / "sources_textes.pkl"
PARTIS = {"LO": "Lutte ouvrière, Nathalie Arthaud", "LFI": "La France insoumise, Jean-Luc Mélenchon",
          "PCF": "Parti communiste français, Fabien Roussel", "ECO": "Les Écologistes, Marine Tondelier",
          "PP": "Place publique, Raphaël Glucksmann", "LFH": "La France humaniste, Dominique de Villepin",
          "REN": "Renaissance, Gabriel Attal", "HOR": "Horizons, Édouard Philippe",
          "LR": "Les Républicains, Bruno Retailleau", "NE": "Nouvelle Énergie, David Lisnard",
          "DLF": "Debout la France, Nicolas Dupont-Aignan", "RN": "Rassemblement national, Marine Le Pen",
          "REC": "Reconquête, Éric Zemmour"}
RANG = {"programme": 0, "document": 1, "vote": 1, "presse": 2, "comparateur": 3}
BRUIT = re.compile(r"cookies?\b|newsletter|Se connecter|abonne[zr]|Mentions légales|Fil d'Ariane|Partager (sur|cet)|"
                   r"Avocat .{0,40}Avocat|Lire aussi|Playlist|vidéo \d|publicité est", re.I)
POSITION = re.compile(r"\b(propos\w*|veut|veulent|voulons|souhait\w*|défend\w*|refus\w*|s'oppos\w*|oppos[ée]\w*|favorable|"
                      r"contre|pour (la|le|l'|une?)\b|vot[ée]\w*|doit|doivent|il faut|nous \w+(rons|ons)|réclam\w*|estim\w*|promet\w*|"
                      r"supprimer|interdire|abroger|rétablir|créer|instaurer|augmenter|baisser|réduire|garantir|maintenir|abaisser|"
                      r"renforcer|limiter|réserver|sortir|nationaliser|privatiser|garder|relever|taxer|exonérer|lancer|construire)\b", re.I)
COUPURE = re.compile(r"🔗 Voir la source ?\??|Position inconnue|Lire la suite|Source ↗")
PAR_SOURCE, PAR_INDICATEUR, AVANT, APRES = 2, 5, 150, 330


def liste(s):
    return [x for x in re.split(r"\s*;\s*", s.strip()) if x]


def lire(nom):
    with open(RACINE / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def textes(R):
    T = pickle.load(open(TEXTES, "rb")) if TEXTES.exists() else {}
    manque = [r for r in R if r["id"] not in T]
    with ThreadPoolExecutor(20) as ex:
        T.update(zip([r["id"] for r in manque], ex.map(lambda r: lire_source(r["url"]) or texte(r["url"]), manque)))
    if manque:
        pickle.dump(T, open(TEXTES, "wb"))
    return T


def passage(t, m, apres):
    a, b = max(0, m.start() - AVANT), min(len(t), m.end() + apres)
    d = max(t.rfind(". ", a, m.start()), t.rfind("» ", a, m.start()))
    f = t.rfind(". ", m.end(), b)
    return t[d + 2 if d > 0 else a:f + 1 if f > 0 else b].strip()


def lisible(x):
    mots = x.split()
    return len(mots) > 7 and not BRUIT.search(x) and sum(w[0].isupper() for w in mots) / len(mots) < 0.36


def extraits(sources, rx, parti, comparateur_long=300):
    """Meilleurs passages : termes de l'indicateur et verbe de position. Dans une page sur plusieurs partis,
    seulement près du nom du parti. L'ordre des sources (programme d'abord, récent d'abord) départage."""
    rx, nom, cand = re.compile(rx, re.I), re.compile(NOMS[parti]), []
    for rang, r in enumerate(sources):
        t, fin = TEXTE.get(r["id"]) or "", -1
        commun = len(liste(r["partis"])) != 1
        for m in rx.finditer(t):
            if m.start() < fin or commun and not nom.search(t, max(0, m.start() - 450), m.end() + 150):
                continue
            x = passage(t, m, APRES + (comparateur_long if r["type"] == "comparateur" else 0))
            x = max(COUPURE.split(x), key=lambda y: (bool(rx.search(y)), len(y))).strip(" ▾·")
            if not lisible(x) or not rx.search(x):
                continue
            fin = m.end() + APRES // 2
            note = 2 * min(3, len({y.group(0).lower() for y in rx.finditer(x)})) + min(3, len(POSITION.findall(x)))
            note += 2 * bool(not commun or nom.search(x)) - RANG.get(r["type"], 4) * 0.5 - min(rang, 20) * 0.1
            cand.append((-note, len(cand), r, x))
    vus, par, out = set(), {}, []
    for _, _, r, x in sorted(cand, key=lambda c: c[:2]):
        cle = re.sub(r"\W", "", x.lower())
        if par.get(r["id"], 0) == PAR_SOURCE or any(cle[20:90] in v or v[20:90] in cle for v in vus):
            continue
        vus.add(cle)
        par[r["id"]] = par.get(r["id"], 0) + 1
        out.append((r, x))
        if len(out) == PAR_INDICATEUR:
            break
    return out


def dossier(q):
    i, c, bilan = q["id"], CONTENU[q["id"]], []
    axe = re.sub(r"(É|Les quatre groupes)[^.]*\.?$" if "talonnage" in c["axe"] or "groupes" in c["axe"] else r"$^", "", c["axe"]).strip()
    axe = axe.replace("(+)", "(vers A)").replace("(−)", "(vers D)")
    axe = re.sub(r"^\+ ", "vers A : ", re.sub(r"; − ", "; vers D : ", axe))
    L = [f"THÈME {i} : {q['question']}", "", "CADRE DE RÉFÉRENCE (niveau 0, droit en vigueur) : " + (c.get("cadre") or CADRE[i]),
         "", "AXE : " + axe]
    if c.get("hors_champ"):
        L.append("HORS CHAMP : " + c["hors_champ"])
    L += ["", "INDICATEURS : une question et quatre réponses, celles que le public verra"]
    for k, d in enumerate(c["indicateurs"], 1):
        x = REPONSES[i, k]
        L.append(f"\n{i}.{k} {d[0]} : {x['question']}")
        L += [f"  {n} = {a}. {x[a]}" for a, n in (("A", "-2"), ("B", "-1"), ("C", " 1"), ("D", " 2"))]
    L += ["", "EXTRAITS DE SOURCES, PAR PARTI ET PAR INDICATEUR", "Format : [identifiant, type, date] extrait."]
    ordre = lambda r: (RANG.get(r["type"], 4), len(liste(r["partis"])) != 1, "".join(chr(255 - ord(x)) for x in r["date"]))
    for p, nom in PARTIS.items():
        L += ["", f"=== {p} ({nom}) ==="]
        siennes = [r for r in SOURCES if p in liste(r["partis"])]
        prio = sorted((r for r in siennes if i in liste(r["questions"])), key=ordre)
        autres = sorted((r for r in siennes if i not in liste(r["questions"])), key=ordre)
        for k, (d, rx) in enumerate(zip(c["indicateurs"], MOTS[i]), 1):
            X = extraits(prio, rx, p)
            if len(X) < 2:
                X += extraits(autres, rx, p)[:3 - len(X)]
            bilan.append((i, k, d[0], p, [(r["id"], x) for r, x in X]))
            L.append(f"-- {i}.{k} {d[0]}")
            L += [f"[{r['id']}, {r['type']}, {r['date']}] {x}" for r, x in X] or ["(aucun extrait dans la base)"]
        muettes = [r for r in prio if len(TEXTE.get(r["id"]) or "") < 1000][:8]
        if muettes:
            L.append("-- Sources rattachées dont le texte n'a pas pu être lu (titre inscrit dans la base)")
            L += [f"[{r['id']}, {r['type']}, {r['date']}] {r['titre']}" for r in muettes]
    return i, "\n".join(L) + "\n", bilan


def main():
    global TEXTE, SOURCES, CONTENU, MOTS, CADRE, REPONSES
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sortie = Path(sys.argv[1])
    (sortie / "dossiers").mkdir(parents=True, exist_ok=True)
    SOURCES = lire("donnees/sources.csv")
    CONTENU = yaml.safe_load(open(RACINE / "donnees_alt/notice_contenu.yaml", encoding="utf-8"))
    MOTS = yaml.safe_load(open(RACINE / "donnees_alt/mots_indicateurs.yaml", encoding="utf-8"))
    CADRE, REPONSES = cadres(), questions()
    for q in CONTENU:
        assert len(MOTS[q]) == len(CONTENU[q]["indicateurs"]) == sum(k[0] == q for k in REPONSES), q
    TEXTE = textes(SOURCES)
    Q = yaml.safe_load(open(RACINE / "donnees/questions.yaml", encoding="utf-8"))["questions"]
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(dossier, Q))
    vides, lignes, src = [], [], {r["id"]: r for r in SOURCES}
    for i, t, bilan in res:
        (sortie / "dossiers" / f"{i}.txt").write_text(t, encoding="utf-8")
        vides += [f"{q}.{k} {p}" for q, k, _, p, X in bilan if not X]
        for q, k, nom, p, X in bilan:
            lignes += [[q, k, nom, p, s, src[s]["type"], src[s]["date"], src[s]["auteur_ou_media"], src[s]["url"], x]
                       for s, x in X]
        print(i, len(t), "caractères ;", sum(len(b[4]) for b in bilan), "extraits")
    print("cases sans extrait :", len(vides), "/", sum(len(b) for _, _, b in res), vides)
    grille = [[q["id"], k, p] + [""] * 7 for q in Q for k in range(1, len(MOTS[q["id"]]) + 1) for p in PARTIS]
    colonnes = "question indicateur parti position moyens nature source citation confiance motif".split()
    with open(sortie / "grille_vide.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, delimiter=";").writerows([colonnes] + grille)
    wb = Workbook()
    wb.remove(wb.active)
    base = [list(SOURCES[0]) + ["texte_lu"]] + [
        list(r.values()) + ["oui" if len(TEXTE.get(r["id"]) or "") >= 1000 else "non"] for r in SOURCES]
    entete = "question indicateur nom_indicateur parti source type date auteur_ou_media url extrait".split()
    for nom, tableau in (("Extraits", [entete] + lignes), ("Sources", base), ("Grille vide", [colonnes] + grille)):
        ws = wb.create_sheet(nom)
        for li in tableau:
            ws.append([re.sub(r"[\x00-\x08\x0b-\x1f]", " ", str(x)) for x in li])
        ws.freeze_panes, ws.auto_filter.ref = "A2", ws.dimensions
        for c, titre in zip(ws.columns, tableau[0]):
            ws.column_dimensions[c[0].column_letter].width = {"extrait": 110, "titre": 80, "url": 45, "citation": 60}.get(titre, 14)
            c[0].font = Font(bold=True)
    wb.save(sortie / "base_extraits.xlsx")


if __name__ == "__main__":
    main()
