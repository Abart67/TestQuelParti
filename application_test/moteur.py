# -*- coding: utf-8 -*-
"""
Moteur de calcul de la Cartographie politique (sans dépendance à Streamlit).

Toutes les données viennent du dossier `donnees/` :
  questions.yaml   thèmes, sujets (S1), questions (S1.1 : mesure et quatre positions)
  partis.csv       partis, couleurs, ordre d'affichage
  positions.csv    par question et par parti : modalité, orientation, moyens, confiance,
                   justification, sources
  sources.csv      références citées dans positions.csv
  parametres.yaml  poids, charges croisées, axes, classification, seuils du profil hybride

Rien n'est précalculé : distances, axes et familles sont recalculés à partir de ces fichiers,
ce qui évite toute incohérence entre fichiers.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.cluster.hierarchy import fcluster, linkage, cophenet
from scipy.spatial.distance import squareform

LETTRES = "ABCDEFG"
CONFIANCES = ("solide", "faible", "non classé")
MAX_QUESTION = 120
MAX_LIBELLE = 150


# ------------------------------------------------------------------
# Chargement
# ------------------------------------------------------------------
def _lire_csv(path: Path) -> pd.DataFrame:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return pd.read_csv(path, encoding=enc, dtype=str, keep_default_na=False)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path, encoding="latin-1", dtype=str, keep_default_na=False)


def code_vers_rang(code: str, k: int) -> float:
    """« B » -> 1.0 ; « B/C » -> 1.5 ; vide -> NaN. Rang commençant à 0."""
    code = str(code).strip().upper()
    if not code:
        return np.nan
    m = re.fullmatch(r"([A-G])(?:\s*/\s*([A-G]))?", code)
    if not m:
        raise ValueError(f"code de modalité invalide : {code!r}")
    a = LETTRES.index(m.group(1))
    b = LETTRES.index(m.group(2)) if m.group(2) else a
    if max(a, b) >= k:
        raise ValueError(f"modalité {code!r} hors des {k} modalités de la question")
    return (a + b) / 2


@dataclass
class Donnees:
    dossier: Path
    themes: list
    questions: list
    partis: pd.DataFrame
    positions_long: pd.DataFrame
    sources: pd.DataFrame
    params: dict
    erreurs: list = field(default_factory=list)

    # attributs calculés
    qids: list = field(default_factory=list)
    nmod: np.ndarray = None
    theme_de: dict = field(default_factory=dict)
    sujet_de: dict = field(default_factory=dict)    # question (S1.1) -> sujet (S1)
    rangs: pd.DataFrame = None      # rang (0..k-1, demi-rangs possibles), NaN si non codé
    valeurs: pd.DataFrame = None    # position sur l'axe, dans [0, 1]
    poids: pd.Series = None

    @property
    def sigles(self):
        return list(self.partis.index)

    def question(self, qid):
        return next(q for q in self.questions if q["id"] == qid)

    def nom_theme(self, tid):
        return next(t["nom"] for t in self.themes if t["id"] == tid)


def charger(dossier: str | Path) -> Donnees:
    dossier = Path(dossier)
    qy = yaml.safe_load((dossier / "questions.yaml").read_text(encoding="utf-8"))
    params = yaml.safe_load((dossier / "parametres.yaml").read_text(encoding="utf-8"))
    partis = _lire_csv(dossier / "partis.csv")
    partis["ordre"] = partis["ordre"].astype(int)
    partis = partis.sort_values("ordre").set_index("sigle")
    positions = _lire_csv(dossier / "positions.csv")
    sources = _lire_csv(dossier / "sources.csv").set_index("id")

    # Le répondant prend une position par question : c'est l'unité de calcul de tout le module.
    questions = []
    for s in qy["sujets"]:
        for i in s["questions"]:
            questions.append({
                "id": i["id"], "theme": s["theme"], "sujet": s["id"], "titre": s["titre"], "nom": i["nom"],
                "titre_court": f"{s['titre']} · {i['nom']}", "enjeu": s["enjeu"], "question": i["mesure"],
                "precisions": s["precisions"],
                "modalites": {l: {"libelle": t} for l, t in i["positions"].items()},
            })
    d = Donnees(dossier, qy["themes"], questions, partis, positions, sources, params)
    d.qids = [q["id"] for q in d.questions]
    d.nmod = np.array([len(q["modalites"]) for q in d.questions], dtype=float)
    d.theme_de = {q["id"]: q["theme"] for q in d.questions}
    d.sujet_de = {q["id"]: q["sujet"] for q in d.questions}

    rangs = pd.DataFrame(np.nan, index=d.sigles, columns=d.qids)
    valeurs = rangs.copy()
    pm = float(params.get("poids_moyens", 0.0))
    for _, r in positions.iterrows():
        ou = f"positions.csv ({r['parti']}, {r['question']})"
        if r["parti"] not in rangs.index or r["question"] not in rangs.columns:
            d.erreurs.append(f"{ou} : parti ou question inconnus")
            continue
        k = len(d.question(r["question"])["modalites"])
        e = echelle(d, k)
        try:
            rang = code_vers_rang(r["modalite"], k)
            if np.isnan(rang):
                continue
            orientation = float(r["orientation"])
            moyens = float(r["moyens"]) if r["moyens"].strip() else orientation
        except ValueError as ex:
            d.erreurs.append(f"{ou} : {ex}")
            continue
        if not np.isclose(orientation, np.interp(rang, np.arange(k), e)):
            d.erreurs.append(f"{ou} : l'orientation {r['orientation']} ne correspond pas à la lettre {r['modalite']}")
        if moyens not in e:
            d.erreurs.append(f"{ou} : moyens hors échelle ({r['moyens']})")
        rangs.loc[r["parti"], r["question"]] = rang
        note = (1 - pm) * orientation + pm * moyens
        valeurs.loc[r["parti"], r["question"]] = (note - e[0]) / (e[-1] - e[0])
    d.rangs, d.valeurs = rangs, valeurs
    d.poids = poids_questions(d)
    return d


def echelle(d: Donnees, k: int) -> np.ndarray:
    """Valeur de chaque réponse sur l'axe : `echelle_reponses` (parametres.yaml), sinon écarts réguliers."""
    e = d.params.get("echelle_reponses")
    return np.array(e, dtype=float) if e and len(e) == k else np.arange(k, dtype=float)


def valeur_rang(d: Donnees, rang, k: int):
    """Rang 0..k-1 (demi-rangs possibles) -> valeur dans [0, 1] ; NaN conservé."""
    e = echelle(d, k)
    return (np.interp(rang, np.arange(k), e) - e[0]) / (e[-1] - e[0])


def poids_questions(d: Donnees) -> pd.Series:
    pt = d.params.get("poids_themes", {})
    mult = d.params.get("multiplicateurs_sujets") or {}
    # Poids d'un thème réparti également entre ses sujets, puis entre les questions de chacun.
    themes = {}
    for q in d.qids:
        themes.setdefault(d.theme_de[q], {}).setdefault(d.sujet_de[q], []).append(q)
    w = {}
    for t, sujets in themes.items():
        for s, qs in sujets.items():
            for q in qs:
                w[q] = float(pt.get(t, 1.0)) / len(sujets) * float(mult.get(s, 1.0)) / len(qs)
    w = {q: w[q] for q in d.qids}
    w = pd.Series(w)
    return w / w.sum()


# ------------------------------------------------------------------
# Questionnaire réduit
# ------------------------------------------------------------------
def tirer_questions(d: Donnees, rng=random) -> list:
    """Une question au hasard par sujet, dans l'ordre du questionnaire."""
    sujets = {}
    for q in d.qids:
        sujets.setdefault(d.sujet_de[q], []).append(q)
    return [rng.choice(qs) for qs in sujets.values()]


def restreindre(d: Donnees, qids) -> Donnees:
    """Le même questionnaire, limité aux questions `qids`, pour calculer le répondant.

    Le poids d'un sujet est réparti entre les questions gardées : avec une question par sujet, chacune porte
    le poids entier de son sujet. Les scores, les bornes et les familles des partis se calculent toujours sur
    le questionnaire complet : passer `bornes_axes(complet)` et `classification(complet)` aux fonctions du répondant.
    """
    garde = set(qids)
    if garde == set(d.qids):
        return d
    questions = [q for q in d.questions if q["id"] in garde]
    ids = [q["id"] for q in questions]
    r = replace(d, questions=questions, qids=ids, nmod=np.array([len(q["modalites"]) for q in questions], dtype=float),
                theme_de={q: d.theme_de[q] for q in ids}, sujet_de={q: d.sujet_de[q] for q in ids},
                rangs=d.rangs[ids], valeurs=d.valeurs[ids])
    r.poids = poids_questions(r)
    return r


# ------------------------------------------------------------------
# Validation des données
# ------------------------------------------------------------------
def valider(d: Donnees) -> tuple[list, list]:
    """Renvoie (erreurs bloquantes, avertissements)."""
    err, avert = list(d.erreurs), []
    theme_ids = {t["id"] for t in d.themes}
    ids = [q["id"] for q in d.questions]
    if len(ids) != len(set(ids)):
        err.append("questions.yaml : identifiants de questions en double")
    for q in d.questions:
        if q["theme"] not in theme_ids:
            err.append(f"{q['id']} : thème inconnu {q['theme']}")
        if len(q["question"]) > MAX_QUESTION:
            avert.append(f"{q['id']} : question de {len(q['question'])} caractères (> {MAX_QUESTION})")
        lettres = list(q["modalites"])
        if lettres != list(LETTRES[: len(lettres)]):
            err.append(f"{q['id']} : les modalités doivent être A, B, C… dans l'ordre")
        if not 3 <= len(lettres) <= 5:
            avert.append(f"{q['id']} : {len(lettres)} modalités (3 à 5 recommandées)")
        for l, m in q["modalites"].items():
            if len(m.get("libelle", "")) > MAX_LIBELLE:
                avert.append(f"{q['id']}-{l} : libellé de {len(m['libelle'])} caractères (> {MAX_LIBELLE})")
    # positions complètes et sources connues
    pl = d.positions_long
    for p in d.sigles:
        for q in d.qids:
            n = ((pl["parti"] == p) & (pl["question"] == q)).sum()
            if n != 1:
                err.append(f"positions.csv : {n} lignes pour ({p}, {q}) — il en faut exactement une")
    for _, r in pl.iterrows():
        if r["confiance"] not in CONFIANCES:
            err.append(f"positions.csv ({r['parti']}, {r['question']}) : confiance « {r['confiance']} » invalide")
        if not r["justification"].strip():
            err.append(f"positions.csv ({r['parti']}, {r['question']}) : justification manquante")
        for sid in [s.strip() for s in r["sources"].split(";") if s.strip()]:
            if sid not in d.sources.index:
                err.append(f"positions.csv ({r['parti']}, {r['question']}) : source inconnue {sid}")
        if bool(r["modalite"].strip()) == (r["confiance"] == "non classé"):
            err.append(f"positions.csv ({r['parti']}, {r['question']}) : modalité et confiance incohérentes")
    sans = ((pl["confiance"] == "solide") & (pl["sources"].str.strip() == "")).sum()
    if sans:
        avert.append(f"positions.csv : {sans} positions « solide » sans source liée")
    # paramètres
    pt = d.params.get("poids_themes", {})
    for t in theme_ids:
        if t not in pt:
            avert.append(f"parametres.yaml : pas de poids pour le thème {t} (1.0 utilisé)")
    for c in d.params.get("charges_croisees", []) or []:
        if c["sujet"] not in d.sujet_de.values() or c["theme"] not in theme_ids:
            err.append(f"parametres.yaml : charge croisée invalide {c}")
    for c in d.params.get("charges_modalites", []) or []:
        try:
            q = d.question(c["question"])
            ok = (str(c["modalite"]).upper() in q["modalites"] and c["theme"] in theme_ids
                  and 0.0 <= float(c["valeur"]) <= 1.0 and float(c["charge"]) >= 0.0)
        except (KeyError, StopIteration, TypeError, ValueError):
            ok = False
        if not ok:
            err.append(f"parametres.yaml : charge de modalité invalide {c} "
                       "(question et modalité existantes, thème connu, valeur dans [0, 1], charge ≥ 0)")
    for t in theme_ids:
        if t not in d.params.get("axes", {}):
            err.append(f"parametres.yaml : noms des pôles (axes) manquants pour le thème {t}")
    if d.params["classification"].get("base", "reponses") not in ("themes", "reponses"):
        err.append("parametres.yaml : classification.base doit valoir « themes » ou « reponses »")
    anc = [f["ancre"] for f in d.params["classification"]["familles"]]
    if any(a not in d.sigles for a in anc):
        err.append("parametres.yaml : ancre de famille inconnue")
    if len(anc) != d.params["classification"]["nb_familles"]:
        err.append("parametres.yaml : nb_familles différent du nombre de familles nommées")
    if not err:
        try:
            classification(d)
        except ValueError as e:
            err.append(str(e))
    return err, avert


# ------------------------------------------------------------------
# Distances
# ------------------------------------------------------------------
def distance(v1: np.ndarray, v2: np.ndarray, w: np.ndarray) -> float:
    """Distance de Manhattan pondérée et normalisée (0 = identiques, 1 = opposés partout)."""
    ok = ~(np.isnan(v1) | np.isnan(v2))
    if not ok.any():
        return np.nan
    return float(np.sum(w[ok] * np.abs(v1[ok] - v2[ok])) / np.sum(w[ok]))


def matrice_distances(d: Donnees) -> pd.DataFrame:
    V, w = d.valeurs.to_numpy(float), d.poids.to_numpy(float)
    n = len(V)
    D = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            D[i, j] = D[j, i] = distance(V[i], V[j], w)
    return pd.DataFrame(D, index=d.sigles, columns=d.sigles)


def vecteur_reponses(d: Donnees, reponses: dict) -> np.ndarray:
    """reponses : {"S1.1": "B", …} -> vecteur de valeurs normalisées dans [0, 1]."""
    v = []
    for q, k in zip(d.qids, d.nmod):
        r = reponses.get(q)
        v.append(np.nan if r is None else float(valeur_rang(d, LETTRES.index(r), int(k))))
    return np.array(v, dtype=float)


def distances_repondant(d: Donnees, v: np.ndarray) -> pd.Series:
    w = d.poids.to_numpy(float)
    return pd.Series({p: distance(v, d.valeurs.loc[p].to_numpy(float), w) for p in d.sigles})


# ------------------------------------------------------------------
# Familles (CAH)
# ------------------------------------------------------------------
def _linkage(d: Donnees):
    meth = d.params["classification"]["methode"]
    if d.params["classification"].get("base", "reponses") == "themes":
        # Classement global : positions sur les thèmes, centrées et réduites (chaque thème compte
        # autant), comme dans une ACP normée dont on garde toutes les composantes.
        X = axes_partis(d)
        X = ((X - X.mean()) / X.std(ddof=0)).to_numpy(float)
        return linkage(X, method=meth), None
    if meth == "ward":
        # Ward exige des distances euclidiennes : codes pondérés (racine des poids), valeurs
        # manquantes remplacées par la médiane de la question.
        X = d.valeurs.copy()
        X = X.fillna(X.median())
        X = X.to_numpy(float) * np.sqrt(d.poids.to_numpy(float))
        return linkage(X, method="ward"), None
    D = matrice_distances(d)
    return linkage(squareform(D.to_numpy(), checks=False), method=meth), D


def classification(d: Donnees) -> pd.Series:
    """Famille de chaque parti (nommée grâce aux ancres de parametres.yaml)."""
    Z, _ = _linkage(d)
    k = d.params["classification"]["nb_familles"]
    lab = pd.Series(fcluster(Z, k, criterion="maxclust"), index=d.sigles)
    noms = {}
    for f in d.params["classification"]["familles"]:
        noms.setdefault(lab[f["ancre"]], []).append(f["nom"])
    probl = {c: n for c, n in noms.items() if len(n) > 1}
    sans = sorted(set(lab) - set(noms))
    if probl or sans:
        detail = "; ".join(
            [f"groupe {sorted(lab[lab == c].index)} : plusieurs ancres {n}" for c, n in probl.items()]
            + [f"groupe {sorted(lab[lab == c].index)} : aucune ancre" for c in sans]
        )
        raise ValueError("Classification incompatible avec les ancres de parametres.yaml : " + detail)
    return lab.map(lambda c: noms[c][0])


def qualite_classification(d: Donnees) -> dict:
    Z, D = _linkage(d)
    out = {}
    if D is not None:
        out["correlation_cophenetique"] = float(cophenet(Z, squareform(D.to_numpy(), checks=False))[0])
    return out


def rattacher(d: Donnees, v: np.ndarray, familles: pd.Series | None = None, ecart_themes: pd.Series | None = None) -> dict:
    """Famille du répondant = famille du parti le plus proche ; détection du profil hybride.

    `ecart_themes` (écart moyen avec chaque parti sur les scores par thème) départage les partis exactement à égalité,
    cas rare avec le questionnaire complet, environ 1 sur 100 avec le réduit.
    """
    familles = classification(d) if familles is None else familles
    dist = distances_repondant(d, v).round(12)  # une égalité exacte ne dépend plus des arrondis de calcul
    tri = pd.DataFrame({"d": dist, "e": 0.0 if ecart_themes is None else ecart_themes, "i": range(len(dist))})
    ordre = tri.sort_values(["d", "e", "i"]).index
    par_famille = dist[ordre].groupby(familles[ordre], sort=False).min()  # familles dans l'ordre de leur premier parti
    f1, f2 = par_famille.index[0], par_famille.index[1]
    ecart = float(par_famille.iloc[1] - par_famille.iloc[0])
    dmin = float(par_famille.iloc[0])
    s = d.params["profil_hybride"]
    hybride = ecart < s["ecart_min"] or dmin > s["distance_max"]
    raison = None
    if dmin > s["distance_max"]:
        raison = "eloignement"
    elif ecart < s["ecart_min"]:
        raison = "ecart"
    return {
        "famille": f1, "famille_2": f2, "ecart": ecart, "distance_min": dmin,
        "hybride": hybride, "raison": raison, "parti_proche": ordre[0], "ordre": list(ordre),
        "distances": dist, "distances_familles": par_famille,
    }


# ------------------------------------------------------------------
# Thèmes : score de chacun sur un axe normalisé dans [-1, +1]
# ------------------------------------------------------------------
def matrice_charges(d: Donnees) -> pd.DataFrame:
    tids = [t["id"] for t in d.themes]
    L = pd.DataFrame(0.0, index=d.qids, columns=tids)
    n = pd.Series(d.sujet_de).value_counts()  # chaque sujet pèse 1, partagé entre ses questions
    for q in d.qids:
        L.loc[q, d.theme_de[q]] = 1.0 / n[d.sujet_de[q]]
    for c in d.params.get("charges_croisees", []) or []:
        if qs := [q for q in d.qids if d.sujet_de[q] == c["sujet"]]:
            L.loc[qs, c["theme"]] = float(c["charge"]) / len(qs)
    return L


def charges_modalites(d: Donnees) -> list:
    """Charges par modalité (parametres.yaml, `charges_modalites`) : un point supplémentaire
    (`valeur` dans [0, 1]) ajouté à la moyenne d'un thème quand la réponse est exactement la
    modalité indiquée. Une charge de 0 neutralise la règle."""
    out = []
    for c in d.params.get("charges_modalites") or []:
        out.append({
            "question": c["question"], "rang": LETTRES.index(str(c["modalite"]).upper()),
            "theme": c["theme"], "valeur": float(c["valeur"]), "charge": float(c["charge"]),
        })
    return out


def scores_bruts(d: Donnees, V: pd.DataFrame) -> pd.DataFrame:
    """Moyenne pondérée par les charges des valeurs [0, 1] (questions non codées ignorées).

    Deux types de charges :
      - charges de sujet (`charges_croisees`) : la valeur de la réponse compte aussi sur
        un autre thème, avec une charge (négative = lecture inversée) ;
      - charges de modalité (`charges_modalites`) : une modalité précise ajoute un point de
        valeur fixe à la moyenne du thème. Seule une réponse exactement égale à la modalité
        déclenche la règle (une position intermédiaire comme « C/D » ne la déclenche pas).
    """
    L = matrice_charges(d)
    CM = charges_modalites(d)
    # Rang choisi (0..k-1) retrouvé à partir de la valeur normalisée.
    R = np.full(V[d.qids].shape, np.nan)
    for j, (q, k) in enumerate(zip(d.qids, d.nmod.astype(int))):
        R[:, j] = np.interp(V[q].to_numpy(float), valeur_rang(d, np.arange(k), k), np.arange(k))
    out = {}
    for a in L.columns:
        l = L[a].to_numpy(float)
        X = V[d.qids].to_numpy(float)
        # Charge négative : la question est lue dans l'autre sens sur ce thème (1 - valeur).
        X = np.where(l < 0, 1 - X, X)
        l = np.abs(l)
        M = ~np.isnan(X)
        num = np.nansum(X * l, axis=1)
        den = (M * l).sum(axis=1)
        for c in CM:
            if c["theme"] != a or c["question"] not in d.qids:
                continue
            j = d.qids.index(c["question"])
            actif = np.isclose(R[:, j], c["rang"])  # NaN -> False
            num = num + np.where(actif, c["charge"] * c["valeur"], 0.0)
            den = den + np.where(actif, c["charge"], 0.0)
        out[a] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    return pd.DataFrame(out, index=V.index)


def bornes_axes(d: Donnees) -> pd.DataFrame:
    s = scores_bruts(d, d.valeurs)
    return pd.DataFrame({"min": s.min(), "max": s.max()})


def normaliser(d: Donnees, bruts: pd.DataFrame, bornes: pd.DataFrame | None = None) -> pd.DataFrame:
    """Les partis les plus extrêmes définissent les bornes -1 et +1 de chaque thème."""
    b = bornes_axes(d) if bornes is None else bornes
    return 2 * (bruts - b["min"]) / (b["max"] - b["min"]) - 1


def axes_partis(d: Donnees) -> pd.DataFrame:
    return normaliser(d, scores_bruts(d, d.valeurs))


def axes_repondant(d: Donnees, v: np.ndarray, bornes: pd.DataFrame | None = None) -> pd.Series:
    """`bornes` : celles du questionnaire complet quand `d` est un questionnaire réduit."""
    V = pd.DataFrame([v], columns=d.qids, index=["vous"])
    return normaliser(d, scores_bruts(d, V), bornes).iloc[0]


def tendances(d: Donnees, scores: pd.Series, famille: str, familles: pd.Series, exclure=None) -> list:
    """Thèmes sur lesquels `scores` dépasse le plus haut (ou passe sous le plus bas) score de la famille."""
    membres = [p for p in familles[familles == famille].index if p != exclure]
    if not membres:
        return []
    ap = axes_partis(d)
    out = []
    for a, lib in d.params["axes"].items():
        vals = ap.loc[membres, a].dropna()
        if vals.empty or pd.isna(scores[a]):
            continue
        if scores[a] > vals.max() + 1e-9:
            out.append(lib["tendance_haut"])
        elif scores[a] < vals.min() - 1e-9:
            out.append(lib["tendance_bas"])
    return out


def appartenance(distances_familles: pd.Series) -> pd.Series:
    """Pourcentage d'appartenance à chaque famille (entiers, total 100), par ordre décroissant.

    Degrés d'appartenance des k-médoïdes flous (m = 2) : inverse du carré de la distance au parti le plus
    proche de la famille. La première famille est donc toujours celle de `rattacher`.
    """
    d = distances_familles.sort_values(kind="stable")
    u = (d < 1e-9).astype(float) if (d < 1e-9).any() else 1 / d ** 2
    part = 100 * u / u.sum()
    ent = np.floor(part + 1e-9).astype(int)
    # Plus forts restes : les entiers affichés totalisent exactement 100.
    for f in (part - ent).sort_values(ascending=False, kind="stable").index[: 100 - int(ent.sum())]:
        ent[f] += 1
    return ent


# ------------------------------------------------------------------
# Carte : ACP normée des partis sur les 5 thèmes
# ------------------------------------------------------------------
def acp_partis(d: Donnees) -> dict:
    """Deux premières composantes, calculées sur les partis seulement (mêmes scores réduits que les familles)."""
    X = axes_partis(d)
    moy, ec = X.mean(), X.std(ddof=0)
    _, s, vt = np.linalg.svd(((X - moy) / ec).to_numpy(float), full_matrices=False)
    vt = vt * np.sign(vt[np.arange(len(vt)), np.abs(vt).argmax(axis=1)])[:, None]  # sens stable : gauche -> droite
    acp = {"moyenne": moy, "ecart_type": ec, "vecteurs": vt[:2], "parts": (s ** 2 / (s ** 2).sum())[:2]}
    acp["partis"] = pd.DataFrame([projeter(acp, X.loc[p]) for p in X.index], index=X.index, columns=["x", "y"])
    return acp


def projeter(acp: dict, scores: pd.Series) -> np.ndarray:
    """Point supplémentaire (répondant) : placé dans le plan sans modifier les composantes."""
    return acp["vecteurs"] @ ((scores - acp["moyenne"]) / acp["ecart_type"]).to_numpy(float)


# ------------------------------------------------------------------
# Indicateurs pour la méthodologie
# ------------------------------------------------------------------
def eta_carre(valeurs: pd.Series, groupes: pd.Series) -> float:
    x = pd.Series(valeurs, dtype=float).dropna()
    g = groupes.reindex(x.index)
    tot = ((x - x.mean()) ** 2).sum()
    if tot == 0:
        return np.nan
    inter = sum(len(s) * (s.mean() - x.mean()) ** 2 for _, s in x.groupby(g))
    return float(inter / tot)


def vtests(d: Donnees, familles: pd.Series) -> pd.DataFrame:
    rows, N = [], len(d.sigles)
    for q in d.questions:
        rang = d.rangs[q["id"]]
        codes = np.floor(rang + 0.5)
        ok = ~rang.isna()
        Nq = int(ok.sum())
        for m, (lettre, mod) in enumerate(q["modalites"].items()):
            in_m = (codes == m) & ok
            nm = int(in_m.sum())
            if nm in (0, Nq):
                continue
            p = nm / Nq
            for f in familles.unique():
                mask = (familles == f) & ok
                nf = int(mask.sum())
                var = nf * p * (1 - p) * (Nq - nf) / (Nq - 1)
                if var <= 0:
                    continue
                v = (int((in_m & mask).sum()) - nf * p) / np.sqrt(var)
                rows.append({"Famille": f, "Thème": d.nom_theme(q["theme"]), "Question": q["titre_court"],
                             "Modalité": f"{lettre} — {mod['libelle']}", "V-test": round(float(v), 2)})
    return pd.DataFrame(rows)


def libelle_code(rang: float) -> str:
    if pd.isna(rang):
        return "—"
    if abs(rang - round(rang)) < 1e-9:
        return LETTRES[int(round(rang))]
    return f"{LETTRES[int(np.floor(rang))]}/{LETTRES[int(np.ceil(rang))]}"
