# -*- coding: utf-8 -*-
"""
Cartographie politique : application Streamlit (conçue d'abord pour le mobile).

Les données (questions, positions des partis, poids, familles, seuils) sont dans donnees/
et les calculs dans moteur.py. Ce fichier ne contient que l'interface.
"""
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from scipy.cluster.hierarchy import dendrogram

import moteur as m

st.set_page_config(
    page_title="Cartographie politique",
    page_icon="⚖️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).parent
DOSSIER = ROOT / "donnees"
VOUS_COLOR = "#e11d74"
PAGES = ["Accueil", "Questionnaire", "Résultats", "Profil des partis", "Méthodologie"]


# ------------------------------------------------------------
# Données (rechargées automatiquement si un fichier de donnees/ change)
# ------------------------------------------------------------
def _signature():
    return tuple(sorted((p.name, p.stat().st_mtime) for p in DOSSIER.glob("*.*")))


@st.cache_resource(show_spinner=False)
def charger(signature):
    d = m.charger(DOSSIER)
    err, _ = m.valider(d)
    if err:
        return d, err, None, None, None
    familles = m.classification(d)
    axes = m.axes_partis(d)
    return d, [], familles, axes, (m.acp_partis(d), m.bornes_axes(d))


D, ERREURS, FAMILLES, AXES_PARTIS, _reperes = charger(_signature())

if ERREURS:
    st.title("Données invalides")
    st.error("Les fichiers du dossier donnees/ contiennent des erreurs. Lancez `python scripts/valider.py`.")
    for e in ERREURS:
        st.write("•", e)
    st.stop()

ACP, BORNES = _reperes  # carte et extrémités des thèmes : toujours calculées sur les partis et toutes les questions
QUESTIONS = D.questions
QCODES = D.qids  # une position à prendre par question (S1.1…)
SUJETS = list(dict.fromkeys(q["sujet"] for q in QUESTIONS))
PARTY_ORDER = D.sigles
NAMES = D.partis["nom"].to_dict()
COLORS = D.partis["couleur"].to_dict()
# Choix proposé dans le sas : questionnaire complet, ou une question tirée au hasard par sujet
MODES = {
    "complet": {"titre": "Questionnaire complet", "n": len(QCODES), "minutes": 15, "bouton": "Commencer le complet",
                "texte": f"Toutes les questions des {len(SUJETS)} sujets, pour le résultat le plus précis."},
    "reduit": {"titre": "Questionnaire réduit", "n": len(SUJETS), "minutes": 4, "bouton": "Commencer le réduit",
               "texte": "Une question par sujet, tirée au hasard, pour un résultat moins précis."},
}
FAMILY_LIST = list(dict.fromkeys(FAMILLES.tolist()))
FAMILY_DESC = {f["nom"]: f.get("description", "") for f in D.params["classification"]["familles"]}
AXES = [
    {"id": t["id"], "theme": t["nom"], **D.params["axes"][t["id"]]}
    for t in D.themes
]


# ------------------------------------------------------------
# Styles (mobile d'abord)
# ------------------------------------------------------------
CSS = """
<style>
.block-container{max-width:640px;padding:1.2rem 1rem 3rem;}
h1{font-size:1.7rem !important;line-height:1.2 !important;}
/* Taille standard des paragraphes, hors cartes, légendes, tableaux et boutons */
:root{--txt:clamp(16px,4.8vw,18px);}
[data-testid="stMain"] [data-testid="stMarkdown"]:not([data-testid="stExpander"] *) [data-testid="stMarkdownContainer"] > :is(p,ul,ol):not([class]),
[data-testid="stMain"] [data-testid="stMarkdown"]:not([data-testid="stExpander"] *) [data-testid="stMarkdownContainer"] > :is(ul,ol) li,
[data-testid="stMain"] [data-testid="stAlertContainer"] p{font-size:var(--txt);line-height:1.52;}
.avis{background:#f0f2f6;border-radius:8px;padding:10px 12px;font-size:.9rem;line-height:1.45;margin-bottom:1rem;}
.subtitle{color:#5a6275;font-size:.95rem;margin-top:-.6rem;margin-bottom:1.1rem;}
.family-card{background:#eefaf2;border:1px solid #ccebd7;border-radius:14px;padding:14px 16px;margin-bottom:1.2rem;}
.family-card.hybride{background:#fff7ed;border-color:#fed7aa;}
.family-kicker{font-size:.8rem;font-weight:700;color:#166534;margin-bottom:4px;}
.hybride .family-kicker{color:#9a3412;}
.family-name{font-size:1.35rem;font-weight:800;color:#14532d;margin-bottom:6px;}
.hybride .family-name{color:#7c2d12;}
.family-desc{font-size:.9rem;line-height:1.45;color:#243b2e;margin:0;}
.hybride .family-desc{color:#431407;}
/* Résultats : le nom de la famille s'ouvre sur ses partis et son résumé */
.fam-res{border:0;margin:-6px 0 8px;}
.fam-res summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:44px;border-radius:8px;}
.fam-res summary::-webkit-details-marker{display:none;}
.fam-res summary:focus-visible{outline:2px solid #166534;outline-offset:2px;}
.fam-res .family-name{display:flex;flex-wrap:wrap;gap:0 .5em;line-height:1.25;margin:0;}
.fam-res .family-pills{margin:4px 0 10px;}
.fam-res .family-desc{font-size:.95rem;margin:0 0 14px;}
.fam-rond{width:32px;height:32px;border-radius:50%;display:grid;place-items:center;flex:none;color:#14532d;background:rgba(20,83,45,.13);}
.hybride .fam-rond{color:#7c2d12;background:rgba(124,45,18,.13);}
.fam-chev{width:9px;height:9px;border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-2px) rotate(45deg);}
.fam-res[open] .fam-chev{transform:translateY(2px) rotate(225deg);}
.fam-tend{font-size:.9rem;line-height:1.55;color:#14532d;}
.hybride .fam-tend{color:#7c2d12;}
.fam-tend-liste{display:grid;grid-template-columns:max-content max-content;gap:0 14px;}
.fam-tend-liste b{text-align:right;font-weight:600;font-variant-numeric:tabular-nums;}
.kpi-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:1rem;}
.kpi-card{background:#fff;border:1px solid #e5e8f0;border-radius:12px;padding:10px;}
.kpi-top{display:flex;align-items:center;gap:6px;margin-bottom:4px;flex-wrap:wrap;}
.kpi-pill{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:22px;padding:0 7px;border-radius:999px;color:#fff;font-size:.75rem;font-weight:700;}
.kpi-score{font-size:1.1rem;font-weight:800;color:#111827;}
.kpi-label{font-size:.8rem;color:#6b7280;line-height:1.25;}
.st-key-quiz [data-testid="stElementContainer"]:has([data-testid="stRadio"]),.st-key-quiz [data-testid="stRadio"],.st-key-quiz [data-testid="stRadio"] > div,.st-key-quiz [data-testid="stRadio"] [role="radiogroup"]{width:100% !important;}
.st-key-quiz [data-testid="stRadio"] [role="radiogroup"] > div{display:flex;width:100%;align-self:stretch;}
/* Règle : dans une question, toutes les cartes de réponse ont la même taille ; leur texte est centré verticalement */
.st-key-quiz [data-testid="stRadio"] [role="radiogroup"]{display:grid !important;grid-auto-rows:1fr;align-items:stretch !important;gap:8px;}
/* Contours : gris soutenu pour les réponses (contraste de 3:1 avec le fond blanc, norme WCAG 1.4.11),
   gris plus léger pour les déroulants, afin de les distinguer des réponses */
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{display:flex;align-items:center !important;flex:1 1 auto;align-self:stretch;box-sizing:border-box;border:1px solid #8a94a6;border-radius:12px;padding:10px 12px;margin-bottom:0;width:100% !important;background:#fff;color:#111827;cursor:pointer;transition:border-color .15s,background-color .15s;}
[data-testid="stExpander"] details{border:1px solid #cfd5de !important;border-radius:12px !important;}
.q-titre{font-size:.9rem;color:#1f2937;line-height:1.3;}
.q-text{font-weight:700;line-height:1.35;margin:.1rem 0 0;}
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"] p{color:#111827;font-size:.95rem;line-height:1.4;}
/* Pas de bouton radio : la carte entière se sélectionne, la réponse choisie est en surbrillance */
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"] > div{gap:0 !important;}
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]){display:none !important;}
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]:has(input:checked){border-color:#e11d74;background:#fdf2f8;box-shadow:0 0 0 1px #e11d74;}
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]:has(input:focus-visible){outline:2px solid #e11d74;outline-offset:2px;}
@media (hover:hover){
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]:hover{border-color:#4b5563;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]:has(input:checked):hover{border-color:#e11d74;}
}
/* Mobile : police réduite au minimum confortable (14 px) */
@media (max-width:640px){
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{padding:8px 10px;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"] p{font-size:14px;line-height:1.35;}
}
/* Très petits écrans (320 px) : marges réduites pour tenir en 3 lignes */
@media (max-width:359px){
  .block-container{padding-left:.4rem;padding-right:.4rem;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{padding:7px 6px;}
}
.st-key-quiz_nav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap !important;gap:.5rem !important;}
.st-key-quiz_nav [data-testid="stColumn"],.st-key-quiz_nav [data-testid="column"]{min-width:0 !important;flex:1 1 0 !important;width:auto !important;}
.details-list{font-size:.9rem;line-height:1.45;color:#1f2937;}
.details-list p{margin:0 0 .6rem;}
.family-pills{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0 0;}
.family-pills-label{font-size:.85rem;color:#243b2e;margin-right:2px;}
.family-tend{font-size:.9rem;color:#14532d;margin:8px 0 0;}
.pc-vous{background:#e11d74 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='white'%3E%3Ccircle cx='12' cy='8' r='4.2'/%3E%3Cpath d='M4 21c0-4.4 3.6-7.5 8-7.5s8 3.1 8 7.5z'/%3E%3C/svg%3E") center/14px 14px no-repeat;}
.pc-axis{background:#fff;border:1px solid #e5e8f0;border-radius:12px;padding:12px;margin-bottom:12px;color:#111827;}
.pc-axis-title{font-size:15px;font-weight:700;margin-bottom:6px;}
.pc-axis-row{display:grid;grid-template-columns:auto minmax(0,1fr) auto;grid-template-areas:"l s r";align-items:center;gap:8px;}
.pc-pole{font-size:13px;color:#5a6275;line-height:1.25;max-width:104px;}
.pc-pole.l{grid-area:l;} .pc-pole.r{grid-area:r;text-align:right;}
.pc-stage{grid-area:s;position:relative;margin:0 24px;}
.pc-track{position:relative;height:6px;border-radius:999px;background:#dce2ec;}
.pc-dot{position:absolute;top:50%;height:22px;padding:0 7px;box-sizing:border-box;border-radius:999px;border:2px solid #fff;color:#fff;font-size:11px;font-weight:700;line-height:1;display:inline-flex;align-items:center;justify-content:center;transform:translate(-50%,-50%);box-shadow:0 2px 5px rgba(0,0,0,.18);white-space:nowrap;}
.pc-dot.pc-vous{z-index:5;width:30px;padding:0;}
.pc-detail{margin-top:8px;font-size:12px;color:#374151;}
.pc-detail summary{cursor:pointer;color:#5a6275;}
.pc-items{display:flex;flex-wrap:wrap;gap:6px 10px;margin-top:8px;}
.pc-item{display:inline-flex;align-items:center;gap:4px;font-size:12px;}
.pc-chip{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:20px;padding:0 6px;border-radius:999px;color:#fff;font-size:11px;font-weight:700;}
.pc-chip.pc-vous{width:30px;padding:0;}
@media (max-width:479px){
  .pc-axis-row{grid-template-columns:1fr 1fr;grid-template-areas:"s s" "l r";row-gap:4px;}
  .pc-pole{max-width:none;}
  .pc-stage{margin:0 26px;}
}
.pc-bars{background:#fff;border:1px solid #e5e8f0;border-radius:12px;padding:6px 12px;color:#111827;}
.pc-bar-row{display:grid;grid-template-columns:46px minmax(0,1fr) 48px;align-items:center;gap:10px;padding:7px 0;}
.pc-bar-row + .pc-bar-row{border-top:1px solid #f0f2f7;}
.pc-bar-row .kpi-pill{width:100%;}
.pc-bar-name{font-size:13px;color:#374151;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:3px;}
.pc-bar-track{height:10px;border-radius:999px;background:#eef1f6;overflow:hidden;}
.pc-bar-fill{height:100%;border-radius:999px;}
.pc-bar-val{font-size:14px;font-weight:800;text-align:right;}
.legend-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:8px 16px;margin-bottom:.5rem;}
.legend-item{display:flex;align-items:center;gap:10px;font-size:.92rem;}
.legend-item .kpi-pill{min-width:46px;}
[role="dialog"] .legend-grid{gap:5px 16px;margin-bottom:0;}  /* carte des partis : les 13 tiennent sur un petit écran */
@media (max-width:768px){.st-key-vtest_block{display:none !important;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------
# État de session et callbacks
# ------------------------------------------------------------
def init_state():
    ss = st.session_state
    ss.setdefault("nav", "Accueil")
    ss.setdefault("answers", {})
    ss.setdefault("mode", None)    # "complet" ou "reduit" ; None tant qu'aucun questionnaire n'est choisi
    ss.setdefault("qids", [])      # questions posées : le tirage du réduit est fait une fois, au départ
    ss.setdefault("sas", False)    # sas demandé depuis l'accueil alors qu'un questionnaire est en cours
    ss.setdefault("q_idx", 0)
    ss.setdefault("validated", False)
    ss.setdefault("results", None)
    ss.setdefault("warn", False)
    ss.setdefault("scroll_top", False)
    ss.setdefault("scroll_n", 0)
    ss.setdefault("profile_party", PARTY_ORDER[0])
    ss.setdefault("profile_q", 0)


init_state()


def flag_scroll():
    st.session_state.sas = False
    st.session_state.scroll_top = True


def goto(page):
    st.session_state.nav = page
    st.session_state.scroll_top = True


def ouvrir_sas():
    st.session_state.sas = True
    goto("Questionnaire")


def vider_reponses():
    ss = st.session_state
    for c in QCODES:
        ss.pop(f"w_{c}", None)
    ss.answers = {}
    ss.pop("ordres", None)  # nouvel ordre aléatoire des modalités
    ss.q_idx = 0
    ss.validated = False
    ss.results = None
    ss.warn = False


def commencer(mode):
    vider_reponses()
    ss = st.session_state
    ss.mode = mode
    ss.qids = list(QCODES) if mode == "complet" else m.tirer_questions(D)
    reprendre()


def reprendre():
    st.session_state.sas = False
    goto("Questionnaire")


def save_answer(code):
    st.session_state.answers[code] = st.session_state[f"w_{code}"]
    st.session_state.warn = False


def next_q():
    ss = st.session_state
    if ss.qids[ss.q_idx] not in ss.answers:
        ss.warn = True
        return
    ss.warn = False
    ss.q_idx += 1
    ss.scroll_top = True


def prev_q():
    st.session_state.warn = False
    st.session_state.q_idx = max(0, st.session_state.q_idx - 1)
    st.session_state.scroll_top = True


def compute_results(answers, qids):
    """Le répondant est calculé sur les questions posées ; les partis, les bornes et les familles, sur toutes."""
    d = m.restreindre(D, qids)
    v = m.vecteur_reponses(d, answers)
    axes = m.axes_repondant(d, v, BORNES)
    r = m.rattacher(d, v, FAMILLES, (AXES_PARTIS - axes).abs().mean(axis=1))
    prox = pd.DataFrame({"distance": r["distances"]}).loc[r["ordre"]]  # du plus proche au moins proche
    prox["proximite"] = (100 * (1 - prox["distance"])).round().astype(int)
    return {"prox": prox, "rattachement": r, "parts": m.appartenance(r["distances_familles"]), "axes_vous": axes,
            "reduit": len(d.qids) < len(QCODES)}


def validate():
    ss = st.session_state
    if not all(c in ss.answers for c in ss.qids):
        ss.warn = True
        return
    ss.results = compute_results(ss.answers, ss.qids)
    ss.validated = True
    ss.warn = False
    goto("Résultats")


def reset_quiz():
    vider_reponses()
    st.session_state.mode = None  # retour au sas : nouveau choix, et nouveau tirage pour le réduit
    st.session_state.qids = []
    goto("Questionnaire")


def reset_profile_q():
    st.session_state.profile_q = 0


def profile_next():
    st.session_state.profile_q = min(len(QUESTIONS) - 1, st.session_state.profile_q + 1)
    st.session_state.scroll_top = True


def profile_prev():
    st.session_state.profile_q = max(0, st.session_state.profile_q - 1)
    st.session_state.scroll_top = True


def ordre_modalites(code):
    """Ordre d'affichage des modalités d'une question : aléatoire, tiré une fois par session.

    Côté données et calculs, les modalités gardent leur lettre (A = pôle gauche … dernière lettre
    = pôle droit) ; côté utilisateur, ni lettre ni ordre ne sont visibles."""
    ordres = st.session_state.setdefault("ordres", {})
    lettres = list(D.question(code)["modalites"])
    if sorted(ordres.get(code, [])) != sorted(lettres):
        random.shuffle(lettres)
        ordres[code] = lettres
    return ordres[code]


def option_label(q, lettre):
    return q["modalites"][lettre]["libelle"]


def texte_code(q, code):
    """Code de position (« B », « B/C », « — ») -> libellé(s) de la ou des modalités, sans lettre."""
    if not code or code == "—":
        return "—"
    lettres = code.split("/")
    if len(lettres) == 1:
        return f"« {q['modalites'][lettres[0]]['libelle']} »"
    return "entre " + " et ".join(f"« {q['modalites'][l]['libelle']} »" for l in lettres)


def embed_html(html, height):
    """Affiche du HTML/JS dans une iframe (components.html, ou st.iframe si components.html a disparu)."""
    try:
        components.html(html, height=height, scrolling=False)
    except (AttributeError, TypeError):
        st.iframe(html, height=height if height == 0 else "content")


def scroll_to_top():
    st.session_state.scroll_n += 1
    embed_html(
        """<script>
        (function(){
          var doc = window.parent.document;
          function go(){
            ['[data-testid="stMain"]','section.main','[data-testid="stAppViewContainer"]','.main'].forEach(function(s){
              var el = doc.querySelector(s);
              if (el) { el.scrollTop = 0; if (el.scrollTo) el.scrollTo({top: 0}); }
            });
            window.parent.scrollTo(0, 0);
          }
          go(); setTimeout(go, 100); setTimeout(go, 350); setTimeout(go, 800);
        })();
        </script><!-- %d -->""" % st.session_state.scroll_n,
        0,
    )


# ------------------------------------------------------------
# Composants visuels (HTML natif : la hauteur suit le contenu)
# ------------------------------------------------------------
AXIS_TRACK_W = 240.0  # largeur de piste supposée (px), prudente, pour décider de l'empilement
AXIS_STEP = 26        # décalage vertical (px) d'un niveau d'empilement


def _fmt(v):
    return f"{v:+.2f}".replace(".", ",")


def encre(sig):
    """Texte d'une étiquette de parti : foncé sur une couleur très claire (jaune), blanc sinon."""
    r, v, b = (int(COLORS[sig][i:i + 2], 16) for i in (1, 3, 5))
    return "#1f2937" if 0.2126 * r + 0.7152 * v + 0.0722 * b > 190 else "#fff"


def fond(sig):
    return f"background:{COLORS[sig]};color:{encre(sig)}"


def pill(sig):
    return f'<span class="kpi-pill" style="{fond(sig)}" title="{NAMES[sig]}">{sig}</span>'


def axes_html(sigles, vous=None, detail=False):
    """Axes normalisés : les partis les plus extrêmes sont à -1 et +1. `detail` ajoute le déroulant des scores."""
    cards = []
    for a in AXES:
        pts = []
        if vous is not None:
            pts.append({"sigle": None, "nom": "Vous", "score": float(vous[a["id"]]), "w": 30})
        for s in sigles:
            sc = AXES_PARTIS.loc[s, a["id"]]
            if pd.isna(sc):
                continue
            pts.append({"sigle": s, "nom": NAMES[s], "score": float(sc), "w": 18 + 7.4 * len(s)})
        placed, dots, up, down = [], [], 0, 0
        for p in pts:  # « Vous » est placé en premier : il reste sur l'axe
            pct = (float(np.clip(p["score"], -1, 1)) + 1) / 2 * 100
            x = pct / 100 * AXIS_TRACK_W
            level = 0
            while any(o["level"] == level and abs(o["x"] - x) < (o["w"] + p["w"]) / 2 + 3 for o in placed):
                level += 1
            placed.append({"x": x, "w": p["w"], "level": level})
            off = 0
            if level:
                rank = (level + 1) // 2
                if level % 2:
                    up, off = max(up, rank), -rank * AXIS_STEP
                else:
                    down, off = max(down, rank), rank * AXIS_STEP
            title = f'{p["nom"]} : {_fmt(p["score"])}'
            if p["sigle"] is None:
                dots.append(f'<span class="pc-dot pc-vous" style="left:{pct:.2f}%;margin-top:{off}px" title="{title}"></span>')
            else:
                dots.append(f'<span class="pc-dot" style="left:{pct:.2f}%;margin-top:{off}px;'
                            f'{fond(p["sigle"])}" title="{title}">{p["sigle"]}</span>')

        def chip(p):
            if p["sigle"] is None:
                return '<span class="pc-chip pc-vous"></span>'
            return f'<span class="pc-chip" style="{fond(p["sigle"])}">{p["sigle"]}</span>'

        scores = ""
        if detail:
            scores = "".join(f'<span class="pc-item">{chip(p)}<b>{_fmt(p["score"])}</b></span>'
                             for p in sorted(pts, key=lambda p: p["score"]))
            scores = ('<details class="pc-detail"><summary>Détail des scores (de -1 à +1)</summary>'
                      f'<div class="pc-items">{scores}</div></details>')
        cards.append(
            '<div class="pc-axis">'
            f'<div class="pc-axis-title">{a["theme"]}</div>'
            '<div class="pc-axis-row">'
            f'<div class="pc-pole l">{a["gauche"]}</div>'
            f'<div class="pc-stage" style="padding:{14 + up * AXIS_STEP}px 0 {14 + down * AXIS_STEP}px">'
            f'<div class="pc-track">{"".join(dots)}</div></div>'
            f'<div class="pc-pole r">{a["droite"]}</div></div>'
            f'{scores}</div>'
        )
    return "".join(cards)


def show_axes(sigles, vous=None, detail=False):
    st.markdown(axes_html(sigles, vous, detail), unsafe_allow_html=True)


def bars_html(prox):
    """Classement de proximité en barres horizontales, du plus proche au moins proche."""
    rows = "".join(
        f'<div class="pc-bar-row">{pill(s)}<div><div class="pc-bar-name">{NAMES[s]}</div>'
        f'<div class="pc-bar-track"><div class="pc-bar-fill" '
        f'style="width:{int(prox.loc[s, "proximite"])}%;background:{COLORS[s]}"></div></div></div>'
        f'<div class="pc-bar-val">{int(prox.loc[s, "proximite"])} %</div></div>'
        for s in prox.index
    )
    return f'<div class="pc-bars">{rows}</div>'


def family_card_html(kicker, family, intro, tend):
    """Encart de la page « Profil des partis »."""
    members = "".join(pill(s) for s in FAMILLES[FAMILLES == family].index)
    html = (f'<div class="family-card"><div class="family-kicker">{kicker}</div>'
            f'<div class="family-name">{family} 🧭</div><p class="family-desc">{intro}</p>'
            f'<div class="family-pills"><span class="family-pills-label">Partis de la famille :</span>{members}</div>')
    if tend:
        html += f'<p class="family-tend"><b>Tendance</b> : {", ".join(tend)}</p>'
    return html + "</div>"


def result_card_html(parts, hybride):
    """Encart des résultats : famille principale et pourcentage (le nom s'ouvre sur les partis et le résumé),
    puis les autres familles par pourcentage décroissant."""
    famille = parts.index[0]
    membres = "".join(pill(s) for s in FAMILLES[FAMILLES == famille].index)
    autres = "".join(f"<span>{f}</span><b>{p} %</b>" for f, p in parts.iloc[1:].items())
    return (f'<div class="family-card{" hybride" if hybride else ""}">'
            f'<div class="family-kicker">Votre famille politique{" (profil hybride)" if hybride else ""}</div>'
            f'<details class="fam-res"><summary><span class="family-name"><span>{famille}</span>'
            f'<span>{parts.iloc[0]} %</span></span><span class="fam-rond"><span class="fam-chev"></span></span></summary>'
            f'<div class="family-pills">{membres}</div><p class="family-desc">{FAMILY_DESC.get(famille, "")}</p></details>'
            f'<div class="fam-tend"><b>Tendances</b><div class="fam-tend-liste">{autres}</div></div></div>')


def carte_html(res):
    """Carte des partis (carte.html) : le répondant est projeté, il ne modifie pas les composantes."""
    cfg = D.params["classification"]["familles"]
    noms = [f["nom"] for f in cfg]
    x, y = m.projeter(ACP, res["axes_vous"])
    donnees = {
        "bouts": D.params["carte"],
        "familles": [{"nom": f["nom"], "desc": f.get("description", "").strip(), "couleur": f["couleur"],
                      "part": int(res["parts"][f["nom"]])} for f in cfg],
        "partis": [{"s": s, "nom": NAMES[s], "tete": D.partis.loc[s, "leader_reference"], "couleur": COLORS[s],
                    "encre": encre(s), "fam": noms.index(FAMILLES[s]), "x": round(float(ACP["partis"].loc[s, "x"]), 4),
                    "y": round(float(ACP["partis"].loc[s, "y"]), 4), "prox": int(res["prox"].loc[s, "proximite"])}
                   for s in PARTY_ORDER],
        "vous": {"x": round(float(x), 4), "y": round(float(y), 4), "fam": noms.index(res["rattachement"]["famille"]),
                 "proche": NAMES[res["rattachement"]["parti_proche"]]},
    }
    return (ROOT / "carte.html").read_text(encoding="utf-8").replace(
        "/*DONNEES*/", json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/"))


def kpi_cards(prox, n=3):
    top = prox.head(n)
    cards = "".join(
        f'<div class="kpi-card" title="{NAMES[s]}"><div class="kpi-top">'
        f'<span class="kpi-pill" style="{fond(s)}">{s}</span>'
        f'<span class="kpi-score">{int(r.proximite)} %</span></div>'
        f'<div class="kpi-label">Proximité</div></div>'
        for s, r in top.iterrows()
    )
    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)


def entete_position(q):
    """Sujet et question, puis mesure sur laquelle prendre position."""
    st.markdown(f'<div class="q-titre">{q["titre_court"]}</div><p class="q-text">{q["question"]}</p>',
                unsafe_allow_html=True)


@st.dialog("Plus de précisions")
def precisions(q):
    """Fenêtre superposée : l'écran de la question garde sa hauteur."""
    st.markdown(f"**{q['titre_court']}**")
    html = "".join(f"<p><b>{q['modalites'][l]['libelle']}</b><br><i>{q['precisions'][l]['titre']}.</i> "
                   f"{q['precisions'][l]['texte']}</p>" for l in ordre_modalites(q["id"]))
    st.markdown(f'<div class="details-list">{html}</div>', unsafe_allow_html=True)


@st.dialog("Les partis et leurs abréviations")
def legende_partis():
    """Carte superposée à la page : la page de choix garde sa hauteur."""
    items = "".join(f'<div class="legend-item">{pill(s)}<span>{NAMES[s]}</span></div>' for s in PARTY_ORDER)
    st.markdown(f'<div class="legend-grid">{items}</div>', unsafe_allow_html=True)


def entete_question(q):
    """Questionnaire : thème et sujet sur une ligne, puis nom de la question et mesure."""
    st.markdown(f'<div class="q-titre">{D.nom_theme(q["theme"])} · {q["titre"]}</div>'
                f'<p class="q-text">{q["nom"]} · {q["question"]}</p>', unsafe_allow_html=True)


# Accueil, sas et questions : tout tient dans la hauteur visible, sans défilement. Les tailles suivent la largeur et la
# hauteur de l'écran (svh : barre d'adresse affichée). Mesure sur neuf téléphones : `node scripts/mesurer_ecrans.js`.
CSS_ECRAN = """
<style>
.block-container{padding-top:3.6rem;padding-bottom:.5rem;}
[data-testid="stElementContainer"]:has(style),[data-testid="stElementContainer"]:has(iframe){position:absolute;height:0;width:0;}
</style>
"""

CSS_ACCUEIL = CSS_ECRAN + """
<style>
:root{--txt:15px;}
@supports (height:1svh){:root{--txt:clamp(13.5px,min(4.8vw,2.65svh),18px);}}
[data-testid="stMain"] [data-testid="stVerticalBlock"]{gap:calc(var(--txt)*.85);}
[data-testid="stMain"] h1{font-size:calc(var(--txt)*1.55) !important;padding:0 !important;}
[data-testid="stMain"] [data-testid="stMarkdownContainer"]{margin-bottom:0;}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] > p:not([class]){margin-bottom:0;}
[data-testid="stMain"] [data-testid="stAlertContainer"]{padding:calc(var(--txt)*.75) calc(var(--txt)*.9);}
[data-testid="stMain"] [data-testid="stButton"] button{min-height:44px;height:calc(var(--txt)*2.7);}
[data-testid="stMain"] [data-testid="stButton"] button p{font-size:calc(var(--txt)*.95);}
[data-testid="stMain"] [class*="st-key-offre_"]{gap:calc(var(--txt)*.55);border-radius:14px;padding:calc(var(--txt)*.65) calc(var(--txt)*.9) calc(var(--txt)*.8);}
.offre-titre{font-size:calc(var(--txt)*1.2);font-weight:600;line-height:1.25;}
.offre-texte{font-size:calc(var(--txt)*.92);line-height:1.42;}
@media (max-width:640px){[data-testid="stMain"] [data-testid="stHorizontalBlock"]{gap:calc(var(--txt)*.7);}}
</style>
"""

# Sas : écarts resserrés sur les écrans peu hauts, pour garder sans défilement les deux cartes et le bouton des partis.
CSS_SAS = CSS_ACCUEIL + """
<style>
.st-key-btn_partis button{min-height:40px !important;height:calc(var(--txt)*2.5) !important;}
@media (max-height:700px){
  [data-testid="stMain"] [data-testid="stVerticalBlock"]{gap:calc(var(--txt)*.65);}
  [data-testid="stMain"] [class*="st-key-offre_"]{padding:calc(var(--txt)*.45) calc(var(--txt)*.8) calc(var(--txt)*.55);gap:calc(var(--txt)*.4);}
}
</style>
"""

CSS_QUIZ = CSS_ECRAN + """
<style>
:root{--rep:14px;--ligne:1.45;--marge:.5;}
@supports (height:1svh){:root{--rep:clamp(13px,min(4.35vw,2.5svh),18px);}}
@media (max-height:600px),(max-width:359px){:root{--ligne:1.36;--marge:.34;}}
.st-key-quiz [data-testid="stMarkdownContainer"]:has(.q-text){margin-bottom:0 !important;}
[data-testid="stMain"] [data-testid="stVerticalBlock"]{gap:.5rem;}
.st-key-quiz .q-titre{font-size:min(4.6vw,18px);white-space:nowrap;margin-bottom:4px;}
.st-key-quiz .q-text{font-size:calc(var(--rep) + 1px);margin-bottom:.35rem !important;}
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{padding:calc(var(--rep)*var(--marge)) 12px;}
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"] p{font-size:var(--rep);line-height:var(--ligne);}
.st-key-quiz_nav button{min-height:44px;}
[data-testid="stMain"] [data-testid="stProgress"] p{font-size:15px;}
.st-key-quiz_nav button p{font-size:min(4.2vw,16px);}
@media (max-width:640px){
  .st-key-quiz [data-testid="stRadio"] [role="radiogroup"]{gap:6px;}
}
</style>
"""


# ------------------------------------------------------------
# Pages
# ------------------------------------------------------------
def page_home():
    st.markdown(CSS_ACCUEIL, unsafe_allow_html=True)
    st.title("Cartographie politique")
    st.write("Prenez position sur 5 grands thèmes (économie, culture, institutions, écologie et international) par rapport aux "
             f"{len(PARTY_ORDER)} principaux partis en lice pour la présidentielle de 2027, et découvrez vos proximités avec tel ou "
             "tel parti et telle ou telle famille politique.")
    st.button("Commencer", type="primary", width="stretch", on_click=ouvrir_sas, key="btn_start")
    st.info("**Navigation** : touchez l'icône **»** (chevron) en haut à gauche de l'écran pour ouvrir la barre "
            "latérale et passer d'une page à l'autre.")


def page_sas():
    """Entre l'accueil et les questions : consigne, puis choix du questionnaire."""
    ss = st.session_state
    st.markdown(CSS_SAS, unsafe_allow_html=True)
    st.title("Choisir un questionnaire")
    st.write("Il n'y a pas de bonne ou de mauvaise réponse : choisissez la proposition la plus proche de votre opinion, "
             "même si elle ne la résume pas parfaitement.")
    for colonne, (mode, c) in zip(st.columns(2), MODES.items()):
        with colonne.container(border=True, key=f"offre_{mode}"):
            st.markdown(f'<div class="offre-titre" role="heading" aria-level="2">{c["titre"]}</div><div class="offre-texte">'
                        f'<b>{c["n"]} questions, environ {c["minutes"]} minutes</b><br>{c["texte"]}</div>', unsafe_allow_html=True)
            if ss.mode == mode and ss.answers:
                st.button(f"Reprendre à la question {min(ss.q_idx + 1, c['n'])} sur {c['n']}", type="primary", width="stretch",
                          on_click=reprendre, key=f"btn_{mode}")
            else:
                st.button(c["bouton"], type="primary", width="stretch", on_click=commencer, args=(mode,), key=f"btn_{mode}")
    if st.button("Les partis et leurs abréviations", width="stretch", key="btn_partis"):
        legende_partis()


def page_questionnaire():
    ss = st.session_state
    if ss.validated:
        st.title("Questionnaire validé")
        st.success("Vos réponses ont été validées.")
        st.button("Voir mes résultats", type="primary", width="stretch", on_click=goto, args=("Résultats",))
        st.button("Recommencer le questionnaire", width="stretch", on_click=reset_quiz)
        return

    if ss.sas or ss.mode is None:
        page_sas()
        return

    n, i = len(ss.qids), ss.q_idx
    st.markdown(CSS_QUIZ, unsafe_allow_html=True)

    if i >= n:  # écran de validation finale
        st.progress(1.0, text=f"{n} questions sur {n}")
        st.subheader("Valider vos réponses")
        missing = [c for c in ss.qids if c not in ss.answers]
        if missing:
            st.warning("Il reste des questions sans réponse : " + ", ".join(D.question(c)["titre_court"] for c in missing) + ".")
        else:
            st.write(f"Vous avez pris position sur les {n} questions. Une fois vos réponses validées, vos résultats s'affichent.")
            st.warning("Souhaitez-vous valider définitivement vos réponses ?")
        with st.container(key="quiz_nav"):
            c1, c2 = st.columns(2)
            c1.button("← Revenir", width="stretch", on_click=prev_q, key="btn_back")
            c2.button("Valider", type="primary", width="stretch", on_click=validate,
                      disabled=bool(missing), key="btn_validate")
        return

    code = ss.qids[i]
    q = D.question(code)
    st.progress(i / n, text=f"Question {i + 1} sur {n}")
    with st.container(key="quiz"):
        entete_question(q)
        if f"w_{code}" not in ss and code in ss.answers:
            ss[f"w_{code}"] = ss.answers[code]
        st.radio(
            "Votre position", ordre_modalites(code), index=None, key=f"w_{code}",
            format_func=lambda l, q=q: option_label(q, l),
            on_change=save_answer, args=(code,), label_visibility="collapsed",
        )
    if ss.warn:
        st.toast("Merci de sélectionner une réponse pour passer à la question suivante.")
        ss.warn = False
    with st.container(key="quiz_nav"):
        c1, c3, c2 = st.columns(3)
        if c3.button("Précisions", width="stretch", key="btn_precisions"):
            precisions(q)
        c1.button("← Retour", width="stretch", disabled=(i == 0), on_click=prev_q, key="btn_prev")
        c2.button("Suivante →" if i < n - 1 else "Terminer", type="primary", width="stretch",
                  on_click=next_q, key="btn_next")


def page_results():
    ss = st.session_state
    if not ss.validated or ss.results is None:
        st.title("Vos résultats")
        st.warning("Vous n'avez pas encore validé le questionnaire.")
        st.button("Répondre au questionnaire", type="primary", width="stretch", on_click=goto, args=("Questionnaire",))
        return
    res = ss.results
    prox = res["prox"]
    r = res["rattachement"]
    st.title("Votre profil politique")
    st.markdown('<div class="subtitle">Résultats de votre test de positionnement</div>', unsafe_allow_html=True)
    if res["reduit"]:
        st.markdown(f'<div class="avis">Questionnaire réduit : {len(SUJETS)} questions sur {len(QUESTIONS)}, une par sujet, tirées au '
                    'hasard. Un autre tirage peut donner un résultat différent.</div>', unsafe_allow_html=True)

    st.markdown(result_card_html(res["parts"], r["hybride"]), unsafe_allow_html=True)
    st.subheader("Partis les plus proches")
    kpi_cards(prox)

    tab_axes, tab_prox, tab_carte = st.tabs(["Thèmes", "Toutes les proximités", "Carte"])
    with tab_axes:
        st.caption("Sur chaque thème, les partis les plus éloignés l'un de l'autre définissent les deux extrémités."
                   + (f" Les partis sont placés d'après les {len(QUESTIONS)} questions, vous d'après une question par sujet "
                      "(deux seulement pour l'écologie)." if res["reduit"] else ""))
        show_axes(PARTY_ORDER, vous=res["axes_vous"])
    with tab_prox:
        st.caption("Du parti le plus proche au moins proche (indice de proximité, de 0 à 100 %)."
                   + (f" Vos réponses sont comparées à celles des partis sur les {len(SUJETS)} questions posées." if res["reduit"] else ""))
        st.markdown(bars_html(prox), unsafe_allow_html=True)
    with tab_carte:
        st.caption("Plus deux partis sont proches sur la carte, plus leurs positions se ressemblent. Survolez ou touchez "
                   "un parti, une famille ou votre icône.")
        embed_html(carte_html(res), 398)
        h, v = (100 * p for p in ACP["parts"])
        st.caption(f"Ces deux axes résument {h + v:.0f} % des différences entre partis sur les 5 thèmes. L'axe horizontal "
                   f"({h:.0f} %) réunit quatre thèmes sur cinq ; l'axe vertical ({v:.0f} %) correspond à l'international. "
                   f"Votre icône est projetée après coup : elle ne modifie pas les axes, calculés sur les {len(PARTY_ORDER)} partis.")

    st.button("Refaire le questionnaire", width="stretch", on_click=reset_quiz)


def page_profile():
    ss = st.session_state
    st.title("Profil des partis")
    st.selectbox("Choisir un parti", PARTY_ORDER, key="profile_party", on_change=reset_profile_q,
                 format_func=lambda s: f"{NAMES[s]} ({s})")
    sig = ss.profile_party
    fam = FAMILLES[sig]
    st.markdown(
        family_card_html("Famille politique du parti", fam, f"{NAMES[sig]} fait partie de la famille « {fam} ».",
                         m.tendances(D, AXES_PARTIS.loc[sig], fam, FAMILLES, exclure=sig)),
        unsafe_allow_html=True,
    )
    has_res = ss.validated and ss.results is not None
    if has_res:
        st.markdown(f"Proximité avec vous : **{int(ss.results['prox'].loc[sig, 'proximite'])} %**")
    with st.expander("Position du parti sur les 5 thèmes"):
        show_axes([sig], vous=ss.results["axes_vous"] if has_res else None, detail=True)
    with st.expander("Tableau comparatif des positions par question"):
        comp = pd.DataFrame({
            "Question": [D.question(c)["titre_court"] for c in QCODES],
            NAMES[sig]: [texte_code(D.question(c), m.libelle_code(D.rangs.loc[sig, c])) for c in QCODES],
            "Vous": [texte_code(D.question(c), ss.answers.get(c, "—")) if has_res else "—" for c in QCODES],
        })
        st.table(comp.set_index("Question"))

    n = len(QUESTIONS)
    i = ss.profile_q
    q = QUESTIONS[i]
    code = q["id"]
    value = D.rangs.loc[sig, code]
    ligne = D.positions_long[(D.positions_long["parti"] == sig) & (D.positions_long["question"] == code)].iloc[0]
    st.progress((i + 1) / n, text=f"Question {i + 1} sur {n}")
    with st.container(key="quiz"):
        entete_position(q)
        if pd.isna(value):
            st.info("Ce parti n'est pas classé sur cette question.")
        else:
            letter = m.LETTRES[int(np.floor(value + 0.5))]
            key = f"p_{sig}_{code}"
            if key not in ss:
                ss[key] = letter
            st.radio("Position du parti", ordre_modalites(code), index=None, key=key, disabled=True,
                     format_func=lambda l, q=q: option_label(q, l), label_visibility="collapsed")
            if abs(value - round(value)) > 1e-9:
                st.caption(f"Position intermédiaire : {texte_code(q, m.libelle_code(value))}.")
    st.caption(f"Pourquoi ce codage ? {ligne['justification']}. (position {ligne['confiance']})")
    if st.button("Plus de précisions sur les réponses", key="pf_precisions"):
        precisions(q)
    if has_res and ss.answers.get(code):
        st.caption(f"Votre réponse : {texte_code(q, ss.answers[code])}")
    with st.container(key="quiz_nav"):
        c1, c2 = st.columns(2)
        c1.button("← Précédente", width="stretch", disabled=(i == 0), on_click=profile_prev, key="pf_prev")
        c2.button("Suivante →", type="primary", width="stretch", disabled=(i == n - 1),
                  on_click=profile_next, key="pf_next")


def plotly_static(fig, height):
    """Interactivité de survol uniquement : ni zoom, ni déplacement, ni barre d'outils."""
    fig.update_layout(dragmode=False, height=height, margin=dict(l=40, r=10, t=30, b=10),
                      plot_bgcolor="white", paper_bgcolor="white")
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    st.plotly_chart(fig, width="stretch",
                    config={"displayModeBar": False, "scrollZoom": False, "doubleClick": False, "showTips": False})


def page_methodology():
    p = D.params
    st.title("Méthodologie et limites")

    st.subheader("Questions et réponses")
    st.write(f"Le questionnaire compte 5 thèmes, divisés en {len(SUJETS)} sujets, et {len(QUESTIONS)} questions sur "
             "lesquelles vous prenez chaque fois une position. Les quatre réponses vont d'un pôle à l'autre du thème, "
             "sans case neutre. Le thème international va du retrait à l'intégration. Les positions des "
             "partis sont codées à partir de leurs programmes et déclarations (notice de codage sourcée dans le dépôt).")

    st.subheader("Indice de proximité")
    st.markdown(
        """
Les quatre réponses à une question valent −2, −1, 1 et 2. La note d'un parti compte pour trois quarts l'orientation qu'il
défend et pour un quart la force des moyens qu'il propose. L'échelle est ensuite ramenée entre 0 et 1. La proximité entre vous ($x$) et un parti ($p$) repose sur une distance de
Manhattan pondérée :

$$d(x,p)=\\frac{\\sum_q w_q\\,|x_q-p_q|}{\\sum_q w_q} \\qquad \\text{proximité} = 100\\times(1-d)$$

Les questions sur lesquelles un parti n'est pas classé sont ignorées pour ce parti.
"""
    )
    pt = pd.DataFrame({"Thème": [D.nom_theme(t) for t in p["poids_themes"]],
                       "Poids": list(p["poids_themes"].values())})
    st.markdown("**Poids des thèmes**")
    st.dataframe(pt, hide_index=True, width="stretch")
    st.caption("Le poids d'un thème est réparti entre ses sujets, puis entre les questions de chaque sujet. Il reflète la hiérarchie des préoccupations des "
               "électeurs mesurée par les enquêtes d'opinion de 2026 : le social, l'immigration et la sécurité "
               "devancent l'environnement et l'international.")

    st.subheader("Thèmes")
    st.write("Votre position sur un thème est la moyenne de vos réponses à ses sujets. Certains sujets comptent aussi, "
             "avec un poids réduit, sur un autre thème : par exemple, l'immigration compte pour "
             "moitié sur le thème international, car elle relève du clivage entre souveraineté nationale "
             "et ouverture (« clivage transnational », Hooghe et Marks). Les scores sont ensuite normalisés : les deux "
             "partis les plus éloignés définissent les extrémités -1 et +1, votre position est donc relative aux partis.")

    st.subheader("Familles de partis")
    fam_cfg = p["classification"]
    meth = {"ward": "Ward", "average": "lien moyen", "complete": "lien complet"}[fam_cfg["methode"]]
    base = ("leurs positions sur les 5 thèmes, chaque thème comptant autant" if fam_cfg.get("base") == "themes"
            else "leurs réponses à chaque question")
    st.write(f"Les partis sont regroupés en {fam_cfg['nb_familles']} familles par classification ascendante "
             f"hiérarchique (méthode de {meth}), d'après {base}. Vous êtes rattaché à la famille du parti dont vous êtes le plus proche : "
             "votre famille est donc toujours celle de votre premier parti.")
    st.write("Le pourcentage d'appartenance répartit 100 % entre les familles : chacune pèse selon l'inverse du carré de la "
             "distance qui vous sépare de son parti le plus proche (degré d'appartenance des k-médoïdes flous).")
    Z, _ = m._linkage(D)
    ddata = dendrogram(Z, no_plot=True)
    fig = go.Figure()
    for xs, ys in zip(ddata["icoord"], ddata["dcoord"]):
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#64748b", width=2),
                                 showlegend=False, hovertemplate="Hauteur : %{y:.2f}<extra></extra>"))
    leaves = [PARTY_ORDER[k] for k in ddata["leaves"]]
    fig.update_layout(title=dict(text=f"Classification des partis ({meth})", font=dict(size=14)))
    fig.update_xaxes(tickmode="array", tickvals=[5 + 10 * k for k in range(len(leaves))], ticktext=leaves,
                     tickangle=-90, tickfont=dict(size=11), showgrid=False)
    fig.update_yaxes(title_text="Distance d'agrégation")
    plotly_static(fig, 380)
    st.dataframe(pd.DataFrame({"Famille": FAMILY_LIST,
                               "Partis": [", ".join(FAMILLES[FAMILLES == f].index) for f in FAMILY_LIST]}),
                 hide_index=True, width="stretch")

    st.subheader("Profil hybride")
    s = p["profil_hybride"]
    st.write(f"Le résultat ajoute « profil hybride » au-dessus de votre famille dans deux cas : quand la deuxième famille "
             f"est presque aussi proche que la première (écart inférieur à {s['ecart_min']:.2f} sur l'échelle de "
             f"distance de 0 à 1), ou quand même le parti le plus proche est éloigné (proximité inférieure à "
             f"{100 * (1 - s['distance_max']):.0f} %). Ces seuils ont été calibrés par simulation : ils reconnaissent "
             "la grande majorité des profils proches d'un parti et signalent la plupart des profils qui combinent des "
             "positions de familles éloignées.")

    st.subheader("Tendances")
    st.write("Dans vos résultats, les tendances sont vos pourcentages d'appartenance aux autres familles. Dans le profil d'un "
             "parti, la tendance signale un thème sur lequel il a un score plus élevé que tous les autres partis de sa "
             "famille, ou plus bas que tous.")

    st.subheader("Carte")
    st.write("La carte est une analyse en composantes principales des partis sur les 5 thèmes, chaque thème comptant autant. Elle "
             "garde les deux composantes principales. Vous y êtes projeté sans modifier le calcul. Le cercle de corrélation "
             "est agrandi pour entourer les partis : c'est un repère, pas une mesure. Les étiquettes trop proches sont "
             "écartées de quelques pixels. La carte résume les 5 thèmes, alors que votre famille se calcule sur toutes les questions : "
             "si votre profil est hybride, votre icône peut donc être plus près d'une autre famille.")

    st.subheader("Thèmes qui distinguent les familles")
    eta = pd.DataFrame({
        "Thème": [a["theme"] for a in AXES],
        "η²": [round(m.eta_carre(AXES_PARTIS[a["id"]], FAMILLES), 3) for a in AXES],
    }).sort_values("η²", ascending=False)
    st.dataframe(eta, hide_index=True, width="stretch")
    st.caption("η² mesure la part des différences entre partis, sur un thème, qui s'explique par leur famille "
               "(0 : aucune ; 1 : totale).")
    with st.expander("Détail par question"):
        eq = pd.DataFrame({
            "Question": [q["titre_court"] for q in QUESTIONS],
            "η²": [round(m.eta_carre(D.valeurs[q["id"]], FAMILLES), 3) for q in QUESTIONS],
        }).sort_values("η²", ascending=False)
        st.dataframe(eq, hide_index=True, width="stretch")

    with st.container(key="vtest_block"):
        vdf = m.vtests(D, FAMILLES)
        st.markdown("**Modalités surreprésentées ou sous-représentées (V-tests)**")
        shown = vdf[vdf["V-test"].abs() >= 1.96].copy()
        shown["abs"] = shown["V-test"].abs()
        shown = shown.sort_values(["Famille", "abs"], ascending=[True, False]).drop(columns="abs")
        st.dataframe(shown, hide_index=True, width="stretch")
        st.caption("Seuls les écarts dont |V| ≥ 1,96 sont affichés. Les familles comptent 3 ou 4 partis : les V-tests "
                   "décrivent les profils sans constituer une inférence statistique.")

    st.subheader("Limites")
    st.markdown(
        """
- L'écart entre les deux réponses centrales compte double : ce choix marque la frontière entre les deux côtés de l'axe.
- Le codage des partis interprète des programmes et déclarations qui évoluent ; chaque position est dite « solide »
  (source directe de 2025 ou 2026) ou « faible » (déduite, plus ancienne ou indirecte).
- Avec 13 partis, les positions sont très corrélées d'une question à l'autre : un répondant aux opinions mêlées
  peut se retrouver proche des partis du centre, d'où le signalement « Profil hybride ».
- Les poids des thèmes et les seuils sont des choix documentés, à réviser avec les réponses des utilisateurs.
- Le test mesure une proximité d'opinions ; il ne prédit pas un vote.
"""
    )


# ------------------------------------------------------------
# Navigation
# ------------------------------------------------------------
with st.sidebar:
    st.title("⚖️ Cartographie politique")
    st.radio("Navigation", PAGES, key="nav", on_change=flag_scroll)
    st.caption(f"Votre positionnement face à {len(PARTY_ORDER)} partis politiques.")

{"Accueil": page_home, "Questionnaire": page_questionnaire, "Résultats": page_results,
 "Profil des partis": page_profile, "Méthodologie": page_methodology}[st.session_state.nav]()

if st.session_state.scroll_top:
    scroll_to_top()
    st.session_state.scroll_top = False
