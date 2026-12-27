"""Prépare une contre-expertise à l'aveugle par un autre modèle (ChatGPT, Gemini…). N'écrit rien dans le dépôt.

Produit dans DOSSIER : un dossier texte par question (cadre, indicateurs et leurs quatre réponses, extraits par parti),
un classeur (extraits, sources, grille) et une grille vide. Nos notes, lettres et justifications n'y figurent jamais.
Choix des extraits : mots de l'indicateur, mots des quatre réponses, verbe de position, propos directs, sources récentes et
sources citées dans nos justifications (sans dire comment elles ont été lues). Chaque nouvel extrait doit apporter un
terme qui manque. Test : part des citations de citations.csv retrouvées (Q5).
Les extraits reprennent des textes de presse : les garder pour un usage privé, ne pas les publier.
Usage, depuis application_test/ : python3 scripts_alt/exporter_contre_expertise.py DOSSIER [Q6 Q7 ...]
"""
import csv
import pickle
import re
import sys
import unicodedata
from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import yaml
from openpyxl import Workbook
from openpyxl.styles import Font

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE.parent / ".claude/skills/coder-question/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chercher_base import NOMS, texte  # noqa: E402
from coder_echelle import questions, retirees  # noqa: E402
from controler_citations import lire_source  # noqa: E402
from generer_notice_qualitative import cadres  # noqa: E402

TEXTES = Path.home() / ".cache" / "sources_textes.pkl"
PARTIS = {"LO": "Lutte ouvrière, Nathalie Arthaud", "LFI": "La France insoumise, Jean-Luc Mélenchon",
          "PCF": "Parti communiste français, Fabien Roussel", "ECO": "Les Écologistes ; candidature de Marine Tondelier retirée le 13/12/2026 : noter le programme propre du parti",
          "PP": "Place publique, Raphaël Glucksmann", "LFH": "La France humaniste, Dominique de Villepin",
          "REN": "Renaissance, Gabriel Attal", "HOR": "Horizons, Édouard Philippe",
          "LR": "Les Républicains, Bruno Retailleau", "NE": "Nouvelle Énergie, David Lisnard",
          "DLF": "Debout la France, Nicolas Dupont-Aignan", "RN": "Rassemblement national, Marine Le Pen",
          "REC": "Reconquête, Éric Zemmour"}
RANG = {"programme": 0, "document": 1, "vote": 1, "presse": 2, "comparateur": 3}
BRUIT = re.compile(r"\bdit : \d{1,2} \w+ 20\d\d|\bRépondre\b.{0,40} dit :|cookies?\b|newsletter|Se connecter|abonne[zr]|Mentions légales|Fil d'Ariane|Partager (sur|cet)|"
                   r"Avocat .{0,40}Avocat|Lire aussi|Playlist|vidéo \d|publicité est", re.I)
POSITION = re.compile(r"\b(propos\w*|veut|veulent|voulons|souhait\w*|défend\w*|refus\w*|s'oppos\w*|oppos[ée]\w*|favorable|"
                      r"contre|pour (la|le|l'|une?)\b|vot[ée]\w*|doit|doivent|il faut|nous \w+(rons|ons)|réclam\w*|estim\w*|promet\w*|"
                      r"supprimer|interdire|abroger|rétablir|créer|instaurer|augmenter|baisser|réduire|garantir|maintenir|abaisser|"
                      r"renforcer|sera|seront|\w{4,}(era|erai|eront|erons)|garanti\w*|inscri\w*|limiter|réserver|sortir|nationaliser|privatiser|garder|relever|taxer|exonérer|lancer|construire)\b", re.I)
QUIZ = re.compile(r"\bQ\d+ [^«]*$|êtes-vous favorable|Estimez-vous|Considérez-vous|Position (inconnue|non documentée)")
SANS_REPONSE = re.compile(r"Position (inconnue|non documentée)|\bQ\d+ [^?]{0,200}\bQ\d+ |êtes-vous favorable|Estimez-vous|Considérez-vous|\d+ sources?$|Accord Q\d+ [^«]*$|^((Q\d+|[A-ZÉ]\w+) )?(Il faut|Faut-il|Doit-on) [^«»]*$")
COUPURE = re.compile(r"🔗 Voir la source ?\??|Position inconnue|Lire la suite|Source ↗")
PAR_SOURCE, PAR_INDICATEUR, TAILLE, COURT, LONG = 4, 8, 1450, 90, 340
FIN = re.compile(r"[.!?…][»”\"]? +(?=[A-ZÉÈÀÊÎÔÇ«“\"•→–-])| [•🔗·] | (?=“)|(?<=”) ")
DIRECT = re.compile(r"\b(nous|je|j'|mon|ma|mes|notre|nos)\b", re.I)
VIDES = set("comme contre doivent faire faut france francais francaise france leurs moins mieux notre plus pour quand toutes toute tous cette ceux celles entre dans avec sans elles faudrait garder".split())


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


@lru_cache(maxsize=None)
def phrases(s):
    """Bornes des phrases du texte de la source s."""
    t = TEXTE.get(s) or ""
    d, B = 0, []
    for m in FIN.finditer(t):
        if m.end() - d > 25:
            B.append((d, m.end()))
            d = m.end()
    return B + [(d, len(t))]


@lru_cache(maxsize=None)
def trouves(motif, s):
    """Mots de l'indicateur dans la source s : lus une seule fois pour les 13 partis."""
    return [(m.start(), m.end()) for m in re.finditer(motif, TEXTE.get(s) or "", re.I)]


def passage(t, B, i, pos):
    """La phrase i, complétée par la suivante si elle est courte, coupée autour du mot si elle est longue."""
    a, b = B[i]
    if b - a < COURT and i + 1 < len(B):
        b = min(B[i + 1][1], a + LONG)
    if b - a > LONG:
        a = max(a, pos - LONG // 3)
        b = min(b, a + LONG)
        a, b = (t.find(" ", a) + 1 if a > B[i][0] else a), (t.rfind(" ", a, b) if b < B[i][1] else b)
    q = [m.start() for m in re.finditer(r"\bQ\d+ [A-ZÉÀ]", t[max(0, a - 260):a])]
    if q and "🔗" not in t[max(0, a - 260) + q[-1]:a]:
        a = max(0, a - 260) + q[-1]
    if t.rfind("«", a, b) > t.rfind("»", a, b):
        f = t.find("»", b, b + 220)
        b = f + 1 if f > 0 else b
    return t[a:b].strip(" ▾·•→–-")


def lisible(x):
    mots = x.split()
    return len(mots) > 7 and not BRUIT.search(x) and sum(w[0].isupper() for w in mots) / len(mots) < 0.36


def racines(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))
    return {m[:7] for m in re.findall(r"[a-z]{5,}", s) if m not in VIDES}


def extraits(sources, rx, parti, reponses, citees):
    """Phrases choisies une à une : la meilleure, puis celle qui apporte le plus de termes nouveaux. Dans une page sur
    plusieurs partis, seulement près du nom du parti."""
    motif, rx, nom, cand = rx, re.compile(rx, re.I), re.compile(NOMS[parti]), []
    for r in sources:
        t = TEXTE.get(r["id"]) or ""
        commun = len(liste(r["partis"])) != 1
        an = int(r["date"][:4]) if r["date"][:4].isdigit() else 2025
        fixe = 1.5 * (r["id"] in citees) + 1.5 * (not commun) - RANG.get(r["type"], 4) * 0.4
        fixe += {2026: 1, 2025: 0.5, 2024: 0, 2023: -0.5}.get(an, -1.5) + 1.5 * THEME[parti, r["id"]]
        B, vues = None, set()
        for debut, bout in trouves(motif, r["id"]):
            if commun and not nom.search(t, max(0, debut - 450), bout + 150):
                continue
            B = B or phrases(r["id"])
            i = bisect_right(B, (debut, len(t))) - 1
            if i in vues:
                continue
            vues.add(i)
            x = passage(t, B, i, debut)
            if not lisible(x) or not rx.search(x):
                continue
            if not POSITION.search(x) and not DIRECT.search(x) and not racines(x) & reponses:
                continue  # le mot est là, mais rien n'indique une position
            sujet = re.match(r"Q\d+ ([^.?]*)", x)
            termes = {re.sub(r"\W", "", y.group(0).lower())[:9] for y in rx.finditer(x)}
            note = fixe + 0.7 * min(3, len(POSITION.findall(x))) + 0.8 * min(4, len(racines(x) & reponses))
            note += 1.5 * bool(DIRECT.search(x)) + 0.5 * bool(commun and nom.search(x)) - 2 * x.endswith("?") - 3 * bool(commun is False and QUIZ.search(x) or commun and SANS_REPONSE.search(x)) - len(x) / 400 - 3 * bool(sujet and not rx.search(sujet[1]) and len(racines(sujet[1]) & reponses) < 2)
            cand.append((note, termes, r, x))
    cand = sorted(cand, key=lambda c: -c[0] - 1.6 * min(3, len(c[1])))[:120]
    out, par, vus, cles, total, seuil = [], {}, set(), [], 0, 0
    while cand and len(out) < PAR_INDICATEUR and total < TAILLE:
        c = max(cand, key=lambda c: c[0] + 1.6 * min(3, len(c[1] - vus)) - 0.7 * par.get(c[2]["id"], 0))
        cand.remove(c)
        _, termes, r, x = c
        seuil = max(seuil, c[0])
        if len(out) > 2 and c[0] < 0.5 * seuil:
            break
        cle = re.sub(r"\W", "", x.lower())
        if par.get(r["id"], 0) == (PAR_SOURCE if len(liste(r["partis"])) == 1 else 2) or any(
                cle[k:k + 60] in v for v in cles for k in (0, 40, 90) if len(cle) > k + 60):
            continue
        cles.append(cle)
        vus |= termes
        par[r["id"]] = par.get(r["id"], 0) + 1
        total += len(x)
        out.append((r, x))
    return out


THEME = {}


def citees():
    """Sources citées dans nos justifications : {(Q6, LO): ids} et, pour Q1 à Q4, {(Q1, 2, LO): ids}."""
    C = {(r["question"], r["parti"]): set(liste(r["sources"])) for r in lire("donnees/positions.csv")}
    for q, t in yaml.safe_load(open(RACINE / "donnees_alt/questions_v4.yaml", encoding="utf-8")).items():
        for x in t["questions"]:
            for p, v in x["partis"].items():
                C[q, int(x["id"].split(".")[1]), p] = set(re.findall(r"\b[PR]\d+\b", str(v)))
    return C


def lire_axe(c):
    """Axe du thème, sans la note sur l'étalonnage de nos notes."""
    axe = re.sub(r"(É|Les quatre groupes)[^.]*\.?$" if "talonnage" in c["axe"] or "groupes" in c["axe"] else r"$^", "", c["axe"]).strip()
    axe = axe.replace("(+)", "(vers A)").replace("(−)", "(vers D)")
    return re.sub(r"^\+ ", "vers A : ", re.sub(r"; − ", "; vers D : ", axe))


def dossier(q):
    i, c, bilan = q["id"], CONTENU[q["id"]], []
    axe = lire_axe(c)
    L = [f"THÈME {i} : {q['question']}", "", "CADRE DE RÉFÉRENCE (niveau 0, droit en vigueur) : " + (c.get("cadre") or CADRE[i]),
         "", "AXE : " + axe]
    if c.get("hors_champ"):
        L.append("HORS CHAMP : " + c["hors_champ"])
    L += ["", "INDICATEURS : une question et quatre réponses, celles que le public verra"]
    for k, d in enumerate(c["indicateurs"], 1):
        if (i, k) not in REPONSES:  # question retirée
            continue
        x = REPONSES[i, k]
        L.append(f"\n{i}.{k} {d[0]} : {x['question']}")
        L += [f"  {n} = {a}. {x[a]}" for a, n in (("A", "-2"), ("B", "-1"), ("C", " 1"), ("D", " 2"))]
    L += ["", "EXTRAITS DE SOURCES, PAR PARTI ET PAR INDICATEUR", "Format : [identifiant, type, date] extrait."]
    ordre = lambda r: (RANG.get(r["type"], 4), len(liste(r["partis"])) != 1, "".join(chr(255 - ord(x)) for x in r["date"]))
    for p, nom in PARTIS.items():
        L += ["", f"=== {p} ({nom}) ==="]
        siennes = [r for r in SOURCES if p in liste(r["partis"])]
        THEME.update({(p, r["id"]): i in liste(r["questions"]) for r in siennes})
        prio = sorted((r for r in siennes if i in liste(r["questions"])), key=ordre)
        for k, (d, rx) in enumerate(zip(c["indicateurs"], MOTS[i]), 1):
            if (i, k) not in REPONSES:
                continue
            mots = racines(" ".join(REPONSES[i, k][a] for a in ("question", "A", "B", "C", "D")))
            X = extraits(siennes, rx, p, mots, CITEES.get((i, p), set()) | CITEES.get((i, k, p), set()))
            bilan.append((i, k, d[0], p, [(r["id"], x) for r, x in X]))
            L.append(f"-- {i}.{k} {d[0]}")
            L += [f"[{r['id']}, {r['type']}, {r['date']}] {x}" for r, x in X] or ["(aucun extrait dans la base)"]
        muettes = [r for r in prio if len(TEXTE.get(r["id"]) or "") < 1000][:8]
        if muettes:
            L.append("-- Sources rattachées dont le texte n'a pas pu être lu (titre inscrit dans la base)")
            L += [f"[{r['id']}, {r['type']}, {r['date']}] {r['titre']}" for r in muettes]
    return i, "\n".join(L) + "\n", bilan


def main():
    global TEXTE, SOURCES, CONTENU, MOTS, CADRE, REPONSES, CITEES
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sortie = Path(sys.argv[1])
    (sortie / "dossiers").mkdir(parents=True, exist_ok=True)
    SOURCES = lire("donnees/sources.csv")
    CONTENU = yaml.safe_load(open(RACINE / "donnees_alt/notice_contenu.yaml", encoding="utf-8"))
    MOTS = yaml.safe_load(open(RACINE / "donnees_alt/mots_indicateurs.yaml", encoding="utf-8"))
    CADRE, REPONSES, CITEES = cadres(), questions(), citees()
    for q in CONTENU:
        assert len(MOTS[q]) == len(CONTENU[q]["indicateurs"]) == sum(k[0] == q for k in {*REPONSES, *retirees()}), q
    TEXTE = textes(SOURCES)
    Q = yaml.safe_load(open(RACINE / "donnees/questions.yaml", encoding="utf-8"))["questions"]
    Q = [q for q in Q if len(sys.argv) == 2 or q["id"] in sys.argv[2:]]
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
    grille = [[q["id"], k, p] + [""] * 7 for q in Q for k in range(1, len(MOTS[q["id"]]) + 1) if (q["id"], k) in REPONSES for p in PARTIS]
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
