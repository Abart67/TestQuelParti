"""Moteur de la recherche : mots exacts (BM25), sens des mots (vecteurs légers) et questionnaire comme guide.

Utilisé par chercher.py, tags.py et tester_recherche.py. Trois classements sont fusionnés selon le rang de chaque source :
  1. les mots de la requête, ramenés à leur racine, dans des passages de 120 mots précédés du titre de la source ;
  2. la proximité de sens, avec des vecteurs de mots déjà calculés (biblioth-que/moteur/mots.npz) ;
  3. la proximité avec la fiche et le champ lexical du sous-indicateur deviné (ou indiqué).
Les sources rattachées à ce sous-indicateur (colonne « tags ») ou à sa question remontent, d'autant plus que la devinette
est sûre. La devinette apprend des décisions déjà prises : justifications des positions et titres des sources citées.
Sans biblioth-que, la recherche marche encore, plus lentement et avec les mots seuls.
L'index est reconstruit en moins d'une minute quand les données changent (~/.cache/recherche) ; il n'est jamais commité.
"""
import csv
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import yaml

import archiver
from chercher_base import NOMS, texte

DEPOT = Path(__file__).resolve().parents[4]
DONNEES = DEPOT / "application_test" / "donnees"
BIBLIO = DEPOT.parent / "biblioth-que"
VECTEURS = BIBLIO / "moteur" / "mots.npz"
CACHE = Path.home() / ".cache" / "recherche"
FENETRE, PAS = 120, 90                    # mots par passage, décalage entre deux passages
K1, B = 1.5, 0.75                         # BM25
# Réglages choisis sur les questions impaires et contrôlés sur les paires le 29/12/2026 (tester_recherche.py)
P_MOTS, P_SENS, P_FICHE = 2, 0.5, 2       # poids des trois classements
BONUS, BONUS_INDIQUE = 1.5, 3             # sources de la question ou du sous-indicateur : deviné, indiqué
TEMPERATURE = 0.1                         # plus bas : la devinette est plus tranchée
HORS_SUJET, EN_SUJET = 0.25, 0.40         # ressemblance au questionnaire : devinette ignorée en dessous, entière au-dessus
RIDGE, POIDS_MOTS = 1, 2                  # apprentissage de la devinette
VIDES = set("le la les l de des du d un une et ou a au aux en dans sur pour par qui que qu ce cet cette ces "
            "se sa son ses il elle ils elles est sont etre avec sans ne pas plus".split())
SUFFIXES = re.compile(r"(issement|issant|ement|ation|ition|ateur|atrice|iste|isme|ite|ique|aire|eur|euse|er|ee|ent|ant|ir|if"
                      r"|ive|al|aux|ale|el|elle|e)$")


def lire_csv(nom):
    with open(DONNEES / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def decoupe(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]


def mots(t):
    """Mots en minuscules, sans accents, sans mots vides ni pluriels."""
    t = unicodedata.normalize("NFKD", t.lower().replace("œ", "oe").replace("æ", "ae")).encode("ascii", "ignore").decode()
    return [m[:-1] if len(m) > 3 and m[-1] in "sx" and m != "pacs" else m for m in re.findall(r"[a-z0-9]+", t) if m not in VIDES]


def racines(t):
    return [SUFFIXES.sub("", m) if len(m) > 5 else m for m in mots(t)]


def contexte():
    f = BIBLIO / "contexte.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}) if f.exists() else {}


def sous_indicateurs():
    q = yaml.safe_load((DONNEES / "questions.yaml").read_text(encoding="utf-8"))
    champs = yaml.safe_load((DONNEES / "champs_lexicaux.yaml").read_text(encoding="utf-8"))
    return [{"id": i["id"], "nom": f"{t['titre']} · {i['nom']}", "champ": champs.get(i["id"], ""),
             "fiche": " ".join([t["titre"], i["nom"], i["mesure"], i.get("appui") or "", *i["positions"].values()])}
            for t in q["questions"] for i in t["indicateurs"]]


def exemples(sauf=None):
    """Textes dont on connaît le sous-indicateur : questionnaire, justifications des positions, titres des sources citées.
    sauf : parti laissé de côté, pour mesurer sans tricher."""
    q = yaml.safe_load((DONNEES / "questions.yaml").read_text(encoding="utf-8"))
    ex = [(i["id"], x) for t in q["questions"] for i in t["indicateurs"]
          for x in [i["mesure"], i["nom"] + " " + t["titre"], *i["positions"].values()]]
    titres = {s["id"]: s["titre"] for s in lire_csv("sources.csv")}
    for r in lire_csv("positions.csv"):
        if r["parti"] != sauf:
            if r["justification"] and "Déduite de la ligne" not in r["justification"]:
                ex.append((r["indicateur"], r["justification"]))
            ex += [(r["indicateur"], titres[i]) for i in decoupe(r["sources"]) if i in titres]
    return ex


class Vecteurs:
    """Vecteur d'un texte = moyenne des vecteurs de ses mots."""

    def __init__(self):
        z = np.load(VECTEURS)
        self.rang = {m: k for k, m in enumerate(str(z["mots"]).split("\n"))}
        self.v = z["vecteurs"].astype(np.float32) * (z["echelle"] / 127)[:, None]
        self.jetons = z["jetons"].astype(np.float32)

    def __call__(self, t):
        ids = [self.rang[m] for m in re.findall(r"\w+", t.lower()) if m in self.rang]
        if not ids:
            return np.zeros(self.v.shape[1], np.float32)
        v = self.v[ids].sum(0) / self.jetons[ids].sum()
        return v / (np.linalg.norm(v) + 1e-9)


def documents():
    """Documents déposés par l'utilisateur : un « document » par fichier, décrit par sa fiche si elle existe."""
    import chercher_bibliotheque as cb
    fiches = cb.fiches()
    docs = []
    for f, d in cb.fichiers():
        rel = str(f.relative_to(d))
        x = fiches.get(rel, {})
        nom = re.search(r"/partis/([A-Z]+)/", "/" + rel)
        partis = x.get("partis") or ([nom[1]] if nom and nom[1] in NOMS else [])
        docs.append({"id": x.get("source") or rel, "titre": x.get("titre") or f.stem.replace("_", " "), "type": x.get("type", "document"),
                     "date": str(x.get("date", "")), "auteur_ou_media": x.get("auteur", ""), "url": rel, "partis": " ; ".join(partis),
                     "questions": " ; ".join(dict.fromkeys(t.split(".")[0] for t in x.get("tags", []))),
                     "tags": " ; ".join(x.get("tags", [])), "fichier": f})
    return docs


class Index:
    def __init__(self, bavard=True):
        self.docs = documents()
        lies = {d["id"]: d for d in self.docs}
        self.sources = []
        for s in lire_csv("sources.csv"):        # une source dont on a le document est lue dans le document, page par page
            if d := lies.pop(s["id"], None):
                s = {**s, "fichier": d["fichier"], "document": d["url"]}
            self.sources.append(s)
        self.sources += lies.values()
        self.etat = {i: r["etat"] for i, r in archiver.lire_etat().items()}
        self.si = sous_indicateurs()
        self.ids_si = [i["id"] for i in self.si]
        self.vecteurs = Vecteurs() if VECTEURS.exists() else None
        if not self._charger():
            if bavard:
                print("Préparation de l'index (moins d'une minute, une seule fois)…", file=sys.stderr, flush=True)
            self._construire()
        self._preparer()
        self._charger_devinette()

    # --- construction et cache ---------------------------------------------------------------------------------------
    def _cle(self):
        h = hashlib.md5()
        for f in [archiver.ETAT, VECTEURS, Path(__file__), *(d["fichier"] for d in self.docs)]:
            if f.exists():
                h.update(f"{f}|{hashlib.md5(f.read_bytes()).hexdigest()}".encode())
        # ni les tags ni les questions : les changer ne demande pas de tout relire
        h.update(json.dumps([[s[c] for c in ("id", "titre", "auteur_ou_media", "partis", "url")] for s in self.sources]).encode())
        return h.hexdigest()[:16]

    def _pages(self, s):
        """Texte d'une source : liste de (numéro de page, texte) ; page 0 pour une page web."""
        if s.get("fichier"):
            from chercher_bibliotheque import pages
            return list(enumerate(pages(s["fichier"]), 1))
        t = archiver.archive(s["id"])
        if not t and s["id"] not in self.etat:       # pas encore archivée : lecture directe
            t = texte(s["url"])
            t = t if archiver.diagnostic(s["url"], t) == "lisible" else ""
        return [(0, t)]

    def _construire(self):
        with ThreadPoolExecutor(12) as ex:
            contenus = list(ex.map(self._pages, self.sources))
        vus, voc, rac = {}, {}, {}                 # forme écrite -> mots ; mot -> rang ; racine -> rang
        lignes, cols, src, page, debut, cite = [], [], [], [], [], []
        motifs = [re.compile(NOMS[p]) for p in NOMS]

        def numeros(formes):
            out = []
            for f in formes:
                if (x := vus.get(f)) is None:
                    x = vus[f] = [voc.setdefault(m, len(voc)) for m in re.findall(r"\w+", f.lower())]
                out += x
            return out

        for k, (s, ps) in enumerate(zip(self.sources, contenus)):
            titre = numeros((s["titre"] + " " + s["auteur_ou_media"]).split())
            seul = set(decoupe(s["partis"]))
            for p, t in ps:
                w = t.split()
                for i in range(0, max(1, len(w) - (FENETRE - PAS)), PAS):
                    extrait = w[i:i + FENETRE]
                    if p > 1 and not extrait:
                        continue
                    ids = titre + numeros(extrait)
                    lignes.append(np.full(len(ids), len(src)))
                    cols.append(ids)
                    src.append(k), page.append(p), debut.append(i)
                    brut = s["titre"] + " " + " ".join(extrait)
                    cite.append([seul == {q} or bool(m.search(brut)) for q, m in zip(NOMS, motifs)])
        n = len(src)
        lignes, cols = np.concatenate(lignes), np.concatenate([np.array(c, dtype=np.int64) for c in cols])
        C = sp.csr_matrix((np.ones(len(cols), np.float32), (lignes, cols)), shape=(n, len(voc)))   # passages × mots
        paires = [(j, rac.setdefault(r, len(rac))) for m, j in voc.items() for r in racines(m)]
        R = sp.csr_matrix((np.ones(len(paires), np.float32), tuple(np.array(paires).T)), shape=(len(voc), len(rac)))
        M = (C @ R).tocsr()
        long = np.asarray(M.sum(1)).ravel()
        df = np.bincount(M.indices, minlength=len(rac))
        idf = np.log(1 + (n - df + .5) / (df + .5))
        k = K1 * (1 - B + B * long / long.mean())
        M.data = (idf[M.indices] * M.data * (K1 + 1) / (M.data + np.repeat(k, np.diff(M.indptr)))).astype(np.float32)
        z = {"src": np.array(src), "page": np.array(page), "debut": np.array(debut), "cite": np.array(cite)}
        M = M.tocsc()
        z |= {"m_data": M.data, "m_ind": M.indices, "m_ptr": M.indptr, "forme": np.array(M.shape)}
        if self.vecteurs:
            v = self.vecteurs
            connus = [(j, v.rang[m]) for m, j in voc.items() if m in v.rang]
            j, r = np.array(connus).T
            V, nb = np.zeros((len(voc), v.v.shape[1]), np.float32), np.zeros(len(voc), np.float32)
            V[j], nb[j] = v.v[r], v.jetons[r]
            E = (C @ V) / np.maximum(C @ nb, 1)[:, None]
            E /= np.linalg.norm(E, axis=1, keepdims=True) + 1e-9
            z["E"] = np.round(E * 127).astype(np.int8)
        self._garder(self._cle(), z, rac)
        self.z, self.racines = z, rac

    @staticmethod
    def _garder(cle, tableaux, mots_connus):
        """Écrit dans le cache d'un seul coup : plusieurs agents peuvent chercher en même temps."""
        CACHE.mkdir(parents=True, exist_ok=True)
        for f in CACHE.glob("*"):
            if time.time() - f.stat().st_mtime > 86400:
                f.unlink(missing_ok=True)
        for nom, ecrire in ((f"{cle}.json", lambda f: f.write(json.dumps(mots_connus).encode())), (f"{cle}.npz", lambda f: np.savez(f, **tableaux))):
            tmp = CACHE / f"{nom}.{os.getpid()}"
            with open(tmp, "wb") as f:
                ecrire(f)
            os.replace(tmp, CACHE / nom)

    def _charger(self):
        f = CACHE / f"{self._cle()}.npz"
        if not f.exists() or not f.with_suffix(".json").exists():
            return False
        self.z = dict(np.load(f))
        self.racines = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        return True

    def _preparer(self):
        z = self.z
        self.src, self.n = z["src"], len(self.sources)
        self.M = sp.csc_matrix((z["m_data"], z["m_ind"], z["m_ptr"]), shape=tuple(z["forme"]))
        self.E = z["E"].astype(np.float32) / 127 if "E" in z else None
        self.partis = [set(decoupe(s["partis"])) for s in self.sources]
        self.questions = [set(decoupe(s["questions"])) for s in self.sources]
        self.q_si = [i.split(".")[0] for i in self.ids_si]
        self.masque = np.array([[q in x for q in self.q_si] for x in self.questions], dtype=np.float32)
        tags = [{t.rstrip("?") for t in decoupe(s.get("tags", ""))} for s in self.sources]
        self.tags = np.array([[i in t for i in self.ids_si] for t in tags], dtype=np.float32)
        self.regler_champs([i["champ"] for i in self.si])
        c = contexte()
        self.synonymes = {str(k).lower(): str(v) for k, v in (c.get("synonymes") or {}).items()}
        pr, an = c.get("priorites_types") or {}, c.get("priorite_recente", 1)
        self.priorite = np.array([pr.get(s["type"], 1) * (an if s["date"][:4] >= "2025" else 1) for s in self.sources], dtype=np.float32)

    def regler_champs(self, champs):
        self.mots_si = [set(racines(i["fiche"] + " " + c)) for i, c in zip(self.si, champs)]
        self.V = None
        if self.vecteurs:
            V = np.array([self.vecteurs(i["fiche"]) + self.vecteurs(c) for i, c in zip(self.si, champs)])
            self.V = V / (np.linalg.norm(V, axis=1, keepdims=True) + 1e-9)

    # --- recherche ---------------------------------------------------------------------------------------------------
    def etendre(self, requete):
        """Ajoute les synonymes et sigles développés de contexte.yaml."""
        formes = dict.fromkeys(re.findall(r"\w+", requete.lower()))
        return " ".join([requete] + [self.synonymes[m] for m in formes if m in self.synonymes])

    def _traits(self, textes):
        """Un texte = le vecteur de son sens, puis ses mots (racines connues de la devinette)."""
        X = np.zeros((len(textes), len(self.appris_mots)), np.float32)
        for k, t in enumerate(textes):
            ids = [self.appris_mots[r] for r in set(racines(t)) if r in self.appris_mots]
            X[k, ids] = POIDS_MOTS / max(1, len(ids)) ** .5
        return X if self.vecteurs is None else np.hstack([np.array([self.vecteurs(t) for t in textes]), X])

    def apprendre(self, ex):
        """Régression ridge : associe les mots et le sens d'un texte à un sous-indicateur."""
        self.appris_mots = {r: k for k, r in enumerate(sorted({r for _, t in ex for r in racines(t)}))}
        X, Y = self._traits([t for _, t in ex]), np.zeros((len(ex), len(self.si)), np.float32)
        Y[np.arange(len(ex)), [self.ids_si.index(i) for i, _ in ex]] = 1
        A = X @ X.T
        A[np.diag_indices(len(A))] += RIDGE
        self.appris = X.T @ np.linalg.solve(A, Y - 1 / len(self.si))

    def _charger_devinette(self):
        ex = exemples() + [(i["id"], i["champ"]) for i in self.si]
        cle = "devinette-" + hashlib.md5((json.dumps(ex) + str(self.vecteurs is None) + Path(__file__).read_text(encoding="utf-8")).encode()).hexdigest()[:16]
        f = CACHE / f"{cle}.npz"
        if f.exists() and f.with_suffix(".json").exists():
            self.appris = np.load(f)["appris"]
            self.appris_mots = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        else:
            self.apprendre(ex)
            self._garder(cle, {"appris": self.appris}, self.appris_mots)

    def deviner(self, requete):
        """Probabilité de chaque sous-indicateur ; la somme est inférieure à 1 quand la requête sort du questionnaire."""
        r = set(racines(requete))
        s = np.array([.15 * len(r & m) for m in self.mots_si])
        if self.V is not None:
            s = s + self.V @ self.vecteurs(requete)
        sujet = np.clip((s.max() - HORS_SUJET) / (EN_SUJET - HORS_SUJET), 0, 1)
        s = s + (self._traits([requete]) @ self.appris).ravel()
        e = np.exp((s - s.max()) / TEMPERATURE)
        return sujet * e / e.sum()

    def _par_source(self, notes, passages):
        """Une source vaut son meilleur passage."""
        o = np.full(self.n, -np.inf)
        np.maximum.at(o, self.src[passages], notes)
        return o

    def _rangs(self, o):
        r = np.empty(self.n)
        r[np.argsort(-o, kind="stable")] = np.arange(self.n)
        return np.where(np.isfinite(o), 1 / (60 + r), 0)

    def passages(self, parti=None, question=None, documents=False):
        ok = np.ones(len(self.src), bool)
        if parti:
            ok &= self.z["cite"][:, list(NOMS).index(parti)] & np.array([parti in p for p in self.partis])[self.src]
        if question:
            ok &= np.array([question in q for q in self.questions])[self.src]
        if documents:
            ok &= np.array([bool(s.get("fichier")) for s in self.sources])[self.src]
        return np.where(ok)[0]

    def chercher(self, requete, parti=None, question=None, tag=None, documents=False, passages=None):
        """Notes des sources (avec et sans l'aide du questionnaire), des passages, et probabilité des sous-indicateurs."""
        requete = self.etendre(requete)
        ps = self.passages(parti, question, documents) if passages is None else passages
        p = self.deviner(requete)
        if tag:
            p = np.array([float(i == tag) for i in self.ids_si])
        d = int(p.argmax())
        ids = sorted({self.racines[r] for r in racines(requete) if r in self.racines})
        exact = np.asarray(self.M[:, ids].sum(1)).ravel()[ps]
        o = self._par_source(exact, ps)
        brut, detail, aide = P_MOTS * self._rangs(o), exact.copy(), 0
        v = self.vecteurs(requete) if self.vecteurs else np.zeros(1)
        if not ids and not v.any():              # aucun mot connu : ne rien inventer
            brut = np.zeros(self.n)
        elif self.E is not None:
            E = self.E[ps]
            sens, fiche = E @ v, E @ self.V[d]
            brut = brut + P_SENS * self._rangs(self._par_source(sens, ps))
            aide = P_FICHE * p[d] ** 2 * self._rangs(self._par_source(fiche, ps))
            detail = exact / (exact.max(initial=0) + 1e-9) + .5 * sens
        else:
            brut = np.where(o > 0, brut, 0)
        bonus = BONUS_INDIQUE if tag else BONUS
        note = (brut + aide) * (1 + bonus * (.5 * self.masque @ p + .5 * self.tags @ p)) * self.priorite
        return {"note": note, "brut": brut, "exact": o, "passages": ps, "detail": detail, "p": p}

    def extrait(self, k, q, taille=70):
        """Passage k, à partir des mots trouvés, et sa page."""
        s, p, i = self.sources[self.src[k]], int(self.z["page"][k]), int(self.z["debut"][k])
        t = dict(self._pages(s)).get(p, "").split()[i:i + FENETRE]
        a = next((j for j, w in enumerate(t) if q & set(racines(w))), 0)
        return " ".join(t[max(0, a - 15):a - 15 + taille] if a > 15 else t[:taille]), p


def tags_proposes(ix, maximum=3):
    """Pour chaque source, les sous-indicateurs les plus proches parmi ses questions : texte, titre et champs lexicaux."""
    norme = lambda x: (x - x.mean(0)) / (x.std(0) + 1e-9)
    titres = [set(racines(s["titre"])) for s in ix.sources]
    nb = Counter(m for x in ix.mots_si for m in x)
    note = norme(np.array([[sum(1 / nb[m] for m in t & x) for x in ix.mots_si] for t in titres]))
    if ix.V is not None:
        sim, par = ix.E @ ix.V.T, np.full((ix.n, len(ix.si)), -1, np.float32)
        np.maximum.at(par, ix.src, sim)
        note += norme(par) + norme(np.array([ix.vecteurs(s["titre"]) for s in ix.sources]) @ ix.V.T)
    ordre = np.argsort(-np.where(ix.masque > 0, note, -1e6), axis=1, kind="stable")
    return [[ix.ids_si[j] for j in o[:min(maximum, int(m.sum()))]] for o, m in zip(ordre, ix.masque)]
