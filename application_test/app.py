# -*- coding: utf-8 -*-
"""
Cartographie politique : application Streamlit (conçue d'abord pour le mobile).

Les données (questions, positions des partis, poids, familles, seuils) sont dans donnees/
et les calculs dans moteur.py. Ce fichier ne contient que l'interface.
"""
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
        return d, err, None, None
    familles = m.classification(d)
    axes = m.axes_partis(d)
    return d, [], familles, axes


D, ERREURS, FAMILLES, AXES_PARTIS = charger(_signature())

if ERREURS:
    st.title("Données invalides")
    st.error("Les fichiers du dossier donnees/ contiennent des erreurs. Lancez `python scripts/valider.py`.")
    for e in ERREURS:
        st.write("•", e)
    st.stop()

QUESTIONS = D.questions
QCODES = D.qids  # sous-indicateurs : une position à prendre sur chacun
GROUPES = list(dict.fromkeys(q["groupe"] for q in QUESTIONS))
PARTY_ORDER = D.sigles
NAMES = D.partis["nom"].to_dict()
COLORS = D.partis["couleur"].to_dict()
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
.subtitle{color:#5a6275;font-size:.95rem;margin-top:-.6rem;margin-bottom:1.1rem;}
.family-card{background:#eefaf2;border:1px solid #ccebd7;border-radius:14px;padding:14px 16px;margin-bottom:1.2rem;}
.family-card.hybride{background:#fff7ed;border-color:#fed7aa;}
.family-kicker{font-size:.72rem;font-weight:700;letter-spacing:.06em;color:#166534;text-transform:uppercase;margin-bottom:4px;}
.hybride .family-kicker{color:#9a3412;}
.family-name{font-size:1.35rem;font-weight:800;color:#14532d;margin-bottom:6px;}
.hybride .family-name{color:#7c2d12;}
.family-desc{font-size:.9rem;line-height:1.45;color:#243b2e;margin:0;}
.hybride .family-desc{color:#431407;}
.kpi-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:1rem;}
.kpi-card{background:#fff;border:1px solid #e5e8f0;border-radius:12px;padding:10px;}
.kpi-top{display:flex;align-items:center;gap:6px;margin-bottom:4px;flex-wrap:wrap;}
.kpi-pill{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:22px;padding:0 7px;border-radius:999px;color:#fff;font-size:.72rem;font-weight:700;}
.kpi-score{font-size:1.1rem;font-weight:800;color:#111827;}
.kpi-label{font-size:.72rem;color:#6b7280;line-height:1.25;}
.st-key-quiz [data-testid="stElementContainer"]:has([data-testid="stRadio"]),.st-key-quiz [data-testid="stRadio"],.st-key-quiz [data-testid="stRadio"] > div,.st-key-quiz [data-testid="stRadio"] [role="radiogroup"]{width:100% !important;}
.st-key-quiz [data-testid="stRadio"] [role="radiogroup"] > div{display:flex;width:100%;align-self:stretch;}
/* Contours : gris soutenu pour les réponses (contraste de 3:1 avec le fond blanc, norme WCAG 1.4.11),
   gris plus léger pour les déroulants, afin de les distinguer des réponses */
.st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{flex:1 1 auto;align-self:stretch;box-sizing:border-box;border:1px solid #8a94a6;border-radius:12px;padding:10px 12px;margin-bottom:8px;width:100% !important;background:#fff;color:#111827;cursor:pointer;transition:border-color .15s,background-color .15s;}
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
/* Mobile : police réduite au minimum confortable (14 px), cartes de même hauteur dans une question */
@media (max-width:640px){
  .st-key-quiz [data-testid="stRadio"] [role="radiogroup"]{display:grid !important;grid-auto-rows:1fr;align-items:stretch !important;gap:8px;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{margin-bottom:0;padding:8px 10px;}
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
.pc-axis-title{font-size:14px;font-weight:700;margin-bottom:6px;}
.pc-axis-row{display:grid;grid-template-columns:auto minmax(0,1fr) auto;grid-template-areas:"l s r";align-items:center;gap:8px;}
.pc-pole{font-size:11px;color:#5a6275;line-height:1.25;max-width:92px;}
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
.pc-bar-name{font-size:12px;color:#374151;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:3px;}
.pc-bar-track{height:10px;border-radius:999px;background:#eef1f6;overflow:hidden;}
.pc-bar-fill{height:100%;border-radius:999px;}
.pc-bar-val{font-size:14px;font-weight:800;text-align:right;}
.legend-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:8px 16px;margin-bottom:.5rem;}
.legend-item{display:flex;align-items:center;gap:10px;font-size:.92rem;}
.legend-item .kpi-pill{min-width:46px;}
.accord{font-size:.9rem;line-height:1.4;margin:0 0 .5rem;}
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
    st.session_state.scroll_top = True


def goto(page):
    st.session_state.nav = page
    st.session_state.scroll_top = True


def save_answer(code):
    st.session_state.answers[code] = st.session_state[f"w_{code}"]
    st.session_state.warn = False


def next_q():
    ss = st.session_state
    if QCODES[ss.q_idx] not in ss.answers:
        ss.warn = True
        return
    ss.warn = False
    ss.q_idx += 1
    ss.scroll_top = True


def prev_q():
    st.session_state.warn = False
    st.session_state.q_idx = max(0, st.session_state.q_idx - 1)
    st.session_state.scroll_top = True


def compute_results(answers):
    v = m.vecteur_reponses(D, answers)
    r = m.rattacher(D, v, FAMILLES)
    prox = pd.DataFrame({"distance": r["distances"]})
    prox["proximite"] = (100 * (1 - prox["distance"])).round().astype(int)
    return {"v": v, "prox": prox, "rattachement": r, "axes_vous": m.axes_repondant(D, v)}


def validate():
    ss = st.session_state
    if not all(c in ss.answers for c in QCODES):
        ss.warn = True
        return
    ss.results = compute_results(ss.answers)
    ss.validated = True
    ss.warn = False
    goto("Résultats")


def reset_quiz():
    ss = st.session_state
    for c in QCODES:
        ss.pop(f"w_{c}", None)
    ss.answers = {}
    ss.pop("ordres", None)  # nouvel ordre aléatoire des modalités
    ss.q_idx = 0
    ss.validated = False
    ss.results = None
    ss.warn = False
    goto("Questionnaire")


def open_profile():
    ss = st.session_state
    if ss.get("explore_sel"):
        ss.profile_party = ss.explore_sel
        ss.profile_q = 0
        ss.explore_sel = None
        goto("Profil des partis")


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


def pill(sig):
    return f'<span class="kpi-pill" style="background:{COLORS[sig]}" title="{NAMES[sig]}">{sig}</span>'


def axes_html(sigles, vous=None):
    """Axes normalisés : les partis les plus extrêmes sont à -1 et +1."""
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
                            f'background:{COLORS[p["sigle"]]}" title="{title}">{p["sigle"]}</span>')

        def chip(p):
            if p["sigle"] is None:
                return '<span class="pc-chip pc-vous"></span>'
            return f'<span class="pc-chip" style="background:{COLORS[p["sigle"]]}">{p["sigle"]}</span>'

        detail = "".join(f'<span class="pc-item">{chip(p)}<b>{_fmt(p["score"])}</b></span>'
                         for p in sorted(pts, key=lambda p: p["score"]))
        cards.append(
            '<div class="pc-axis">'
            f'<div class="pc-axis-title">{a["theme"]}</div>'
            '<div class="pc-axis-row">'
            f'<div class="pc-pole l">{a["gauche"]}</div>'
            f'<div class="pc-stage" style="padding:{14 + up * AXIS_STEP}px 0 {14 + down * AXIS_STEP}px">'
            f'<div class="pc-track">{"".join(dots)}</div></div>'
            f'<div class="pc-pole r">{a["droite"]}</div></div>'
            f'<details class="pc-detail"><summary>Détail des scores (de -1 à +1)</summary>'
            f'<div class="pc-items">{detail}</div></details>'
            '</div>'
        )
    return "".join(cards)


def show_axes(sigles, vous=None):
    st.markdown(axes_html(sigles, vous), unsafe_allow_html=True)


def bars_html(prox):
    """Classement de proximité en barres horizontales, du plus proche au moins proche."""
    order = prox.assign(i=range(len(prox))).sort_values(["distance", "i"]).index
    rows = "".join(
        f'<div class="pc-bar-row">{pill(s)}<div><div class="pc-bar-name">{NAMES[s]}</div>'
        f'<div class="pc-bar-track"><div class="pc-bar-fill" '
        f'style="width:{int(prox.loc[s, "proximite"])}%;background:{COLORS[s]}"></div></div></div>'
        f'<div class="pc-bar-val">{int(prox.loc[s, "proximite"])} %</div></div>'
        for s in order
    )
    return f'<div class="pc-bars">{rows}</div>'


def family_card_html(kicker, family, intro, tend, hybride=False, familles_proches=None):
    cls = "family-card hybride" if hybride else "family-card"
    name = "Profil hybride" if hybride else family
    html = (f'<div class="{cls}"><div class="family-kicker">{kicker}</div>'
            f'<div class="family-name">{name} 🧭</div><p class="family-desc">{intro}</p>')
    for f in (familles_proches or [family]):
        members = FAMILLES[FAMILLES == f].index
        label = f"{f} :" if hybride else "Partis de la famille :"
        html += (f'<div class="family-pills"><span class="family-pills-label">{label}</span>'
                 f'{"".join(pill(s) for s in members)}</div>')
    if tend:
        html += f'<p class="family-tend"><b>Tendance</b> : {", ".join(tend)}</p>'
    return html + "</div>"


def kpi_cards(prox, n=3):
    top = prox.sort_values("distance").head(n)
    cards = "".join(
        f'<div class="kpi-card" title="{NAMES[s]}"><div class="kpi-top">'
        f'<span class="kpi-pill" style="background:{COLORS[s]}">{s}</span>'
        f'<span class="kpi-score">{int(r.proximite)} %</span></div>'
        f'<div class="kpi-label">Proximité</div></div>'
        for s, r in top.iterrows()
    )
    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)


def entete_position(q):
    """Question et sous-indicateur, puis mesure sur laquelle prendre position."""
    st.markdown(f'<div class="q-titre">{q["titre_court"]}</div><p class="q-text">{q["question"]}</p>',
                unsafe_allow_html=True)


@st.dialog("Plus de précisions")
def precisions(q):
    """Fenêtre superposée : l'écran de la question garde sa hauteur."""
    st.markdown(f"**{q['titre_court']}**")
    html = "".join(f"<p><b>{q['modalites'][l]['libelle']}</b><br><i>{q['precisions'][l]['titre']}.</i> "
                   f"{q['precisions'][l]['texte']}</p>" for l in ordre_modalites(q["id"]))
    st.markdown(f'<div class="details-list">{html}</div>', unsafe_allow_html=True)


# Écrans du questionnaire : tout tient dans la hauteur de l'écran, sans défilement.
CSS_QUIZ = """
<style>
.block-container{padding-top:3.6rem;padding-bottom:.5rem;}
.st-key-quiz [data-testid="stMarkdownContainer"]:has(.q-text){margin-bottom:0 !important;}
.q-text{margin-bottom:.35rem !important;}
[data-testid="stMain"] [data-testid="stVerticalBlock"]{gap:.5rem;}
[data-testid="stElementContainer"]:has(style),[data-testid="stElementContainer"]:has(iframe){position:absolute;height:0;}
@media (max-height:700px),(max-width:640px){
  .st-key-quiz [data-testid="stRadio"] [role="radiogroup"]{gap:6px;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{padding:6px 10px;margin-bottom:0;}
}
@media (max-height:600px),(max-width:359px){
  .q-text{font-size:.9rem;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"]{padding:4px 8px;}
  .st-key-quiz [data-testid="stRadio"] label[data-testid="stRadioOption"] p{font-size:13px;line-height:1.28;}
}
</style>
"""


# ------------------------------------------------------------
# Pages
# ------------------------------------------------------------
def page_home():
    st.title("Cartographie politique")
    st.write(f"Prenez position sur {len(QUESTIONS)} sujets, regroupés en {len(GROUPES)} questions (environ 15 minutes), pour situer vos opinions par rapport à "
             f"{len(PARTY_ORDER)} partis : votre famille politique, les partis les plus proches de vous et votre "
             "position sur 5 grands thèmes.")
    st.write("Il n'y a pas de bonne ou de mauvaise réponse : choisissez la proposition la plus proche de votre opinion, "
             "même si elle ne la résume pas parfaitement.")
    st.info("**Navigation** : touchez l'icône **»** (chevron) en haut à gauche de l'écran pour ouvrir la barre "
            "latérale et passer d'une page à l'autre.")
    st.button("Commencer le questionnaire", type="primary", width="stretch", on_click=goto,
              args=("Questionnaire",), key="btn_start")
    st.subheader("Les partis et leurs abréviations")
    items = "".join(f'<div class="legend-item">{pill(s)}<span>{NAMES[s]}</span></div>' for s in PARTY_ORDER)
    st.markdown(f'<div class="legend-grid">{items}</div>', unsafe_allow_html=True)
    st.caption("Ce test est indicatif : il mesure une proximité d'opinions, il ne prédit pas un vote.")


def page_questionnaire():
    ss = st.session_state
    n = len(QUESTIONS)
    if ss.validated:
        st.title("Questionnaire validé")
        st.success("Vos réponses ont été validées.")
        st.button("Voir mes résultats", type="primary", width="stretch", on_click=goto, args=("Résultats",))
        st.button("Recommencer le questionnaire", width="stretch", on_click=reset_quiz)
        return

    i = ss.q_idx
    st.markdown(CSS_QUIZ, unsafe_allow_html=True)

    if i >= n:  # écran de validation finale
        st.progress(1.0, text=f"{n} sujets sur {n}")
        st.subheader("Valider vos réponses")
        missing = [c for c in QCODES if c not in ss.answers]
        if missing:
            st.warning("Il reste des sujets sans réponse : " + ", ".join(D.question(c)["titre_court"] for c in missing) + ".")
        else:
            st.write(f"Vous avez pris position sur les {n} sujets. Une fois vos réponses validées, vos résultats s'affichent.")
            st.warning("Souhaitez-vous valider définitivement vos réponses ?")
        with st.container(key="quiz_nav"):
            c1, c2 = st.columns(2)
            c1.button("← Revenir", width="stretch", on_click=prev_q, key="btn_back")
            c2.button("Valider", type="primary", width="stretch", on_click=validate,
                      disabled=bool(missing), key="btn_validate")
        return

    q = QUESTIONS[i]
    code = q["id"]
    st.progress(i / n, text=f"Sujet {i + 1} sur {n} · {D.nom_theme(q['theme'])}")
    with st.container(key="quiz"):
        entete_position(q)
        if f"w_{code}" not in ss and code in ss.answers:
            ss[f"w_{code}"] = ss.answers[code]
        st.radio(
            "Votre position", ordre_modalites(code), index=None, key=f"w_{code}",
            format_func=lambda l, q=q: option_label(q, l),
            on_change=save_answer, args=(code,), label_visibility="collapsed",
        )
    if ss.warn:
        st.toast("Merci de sélectionner une réponse pour passer au sujet suivant.")
        ss.warn = False
    with st.container(key="quiz_nav"):
        c1, c3, c2 = st.columns(3)
        if c3.button("Précisions", width="stretch", key="btn_precisions"):
            precisions(q)
        c1.button("← Retour", width="stretch", disabled=(i == 0), on_click=prev_q, key="btn_prev")
        c2.button("Suivante →" if i < n - 1 else "Terminer", type="primary", width="stretch",
                  on_click=next_q, key="btn_next")


def accords_html(v, parti, n=3):
    e = m.ecarts_question(D, v, parti)
    ans = st.session_state.answers

    def ligne(qid):
        q = D.question(qid)
        pos = texte_code(q, m.libelle_code(D.rangs.loc[parti, qid]))
        rep_ = texte_code(q, ans[qid])
        return (f'<p class="accord"><b>{q["titre_court"]}</b> : vous avez répondu <b>{rep_}</b> ; '
                f'position de {parti} : <b>{pos}</b>.</p>')

    proches = e.sort_values(kind="stable").head(n).index
    loin = e[e > 0].sort_values(ascending=False, kind="stable").head(n).index
    html = "<p><b>Vos principaux points d'accord</b></p>" + "".join(ligne(q) for q in proches)
    if len(loin):
        html += "<p><b>Vos principaux désaccords</b></p>" + "".join(ligne(q) for q in loin)
    return html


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

    if r["hybride"]:
        if r["raison"] == "eloignement":
            intro = ("Vos réponses combinent des positions que les partis associent rarement : aucune famille ne vous "
                     f"correspond nettement (proximité maximale : {100 * (1 - r['distance_min']):.0f} %). "
                     "Les familles les plus proches sont :")
        else:
            intro = "Vous êtes presque à égale distance de deux familles politiques :"
        st.markdown(family_card_html("Votre famille politique", r["famille"], intro, [], hybride=True,
                                     familles_proches=[r["famille"], r["famille_2"]]), unsafe_allow_html=True)
    else:
        fam = r["famille"]
        st.markdown(
            family_card_html("Votre famille politique", fam,
                             f"Vos réponses vous rapprochent de la famille « {fam} ». {FAMILY_DESC.get(fam, '')}",
                             m.tendances(D, res["axes_vous"], fam, FAMILLES)),
            unsafe_allow_html=True,
        )
    st.subheader("Partis les plus proches")
    kpi_cards(prox)

    tab_axes, tab_prox = st.tabs(["Axes par thème", "Toutes les proximités"])
    with tab_axes:
        st.caption("Sur chaque axe, les partis les plus éloignés l'un de l'autre définissent les deux extrémités.")
        show_axes(PARTY_ORDER, vous=res["axes_vous"])
    with tab_prox:
        st.caption("Du parti le plus proche au moins proche (indice de proximité, de 0 à 100 %).")
        st.markdown(bars_html(prox), unsafe_allow_html=True)

    proche = r["parti_proche"]
    with st.expander(f"Ce qui vous rapproche et vous éloigne de {NAMES[proche]}"):
        st.markdown(accords_html(res["v"], proche), unsafe_allow_html=True)

    st.divider()
    st.subheader("Explorer une référence")
    st.write("Sélectionnez un parti pour ouvrir sa page de profil détaillée.")
    st.selectbox("Parti", PARTY_ORDER, index=None, key="explore_sel", placeholder="Choisir un parti…",
                 format_func=lambda s: f"{NAMES[s]} ({s})", on_change=open_profile, label_visibility="collapsed")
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
    with st.expander("Position du parti sur les 5 axes"):
        show_axes([sig], vous=ss.results["axes_vous"] if has_res else None)
    with st.expander("Tableau comparatif des positions par sujet"):
        comp = pd.DataFrame({
            "Sujet": [D.question(c)["titre_court"] for c in QCODES],
            NAMES[sig]: [texte_code(D.question(c), m.libelle_code(D.rangs.loc[sig, c])) for c in QCODES],
            "Vous": [texte_code(D.question(c), ss.answers.get(c, "—")) if has_res else "—" for c in QCODES],
        })
        st.table(comp.set_index("Sujet"))

    n = len(QUESTIONS)
    i = ss.profile_q
    q = QUESTIONS[i]
    code = q["id"]
    value = D.rangs.loc[sig, code]
    ligne = D.positions_long[(D.positions_long["parti"] == sig) & (D.positions_long["question"] == code)].iloc[0]
    st.progress((i + 1) / n, text=f"Sujet {i + 1} sur {n}")
    with st.container(key="quiz"):
        entete_position(q)
        if pd.isna(value):
            st.info("Ce parti n'est pas classé sur ce sujet.")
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
    st.write(f"Le questionnaire compte {len(GROUPES)} questions réparties en 5 thèmes, et {len(QUESTIONS)} sujets sur "
             "lesquels vous prenez chacun une position. Les quatre réponses vont d'un pôle à l'autre de l'axe du thème, "
             "sans case neutre. Pour l'international, l'axe va du retrait à l'intégration. Les positions des "
             "partis sont codées à partir de leurs programmes et déclarations (notice de codage sourcée dans le dépôt).")

    st.subheader("Indice de proximité")
    st.markdown(
        """
Les quatre réponses à un sujet valent −2, −1, 1 et 2. La note d'un parti compte pour trois quarts l'orientation qu'il
défend et pour un quart la force des moyens qu'il propose. L'échelle est ensuite ramenée entre 0 et 1. La proximité entre vous ($x$) et un parti ($p$) repose sur une distance de
Manhattan pondérée :

$$d(x,p)=\\frac{\\sum_q w_q\\,|x_q-p_q|}{\\sum_q w_q} \\qquad \\text{proximité} = 100\\times(1-d)$$

Les sujets sur lesquels un parti n'est pas classé sont ignorés pour ce parti.
"""
    )
    pt = pd.DataFrame({"Thème": [D.nom_theme(t) for t in p["poids_themes"]],
                       "Poids": list(p["poids_themes"].values())})
    st.markdown("**Poids des thèmes**")
    st.dataframe(pt, hide_index=True, width="stretch")
    st.caption("Le poids d'un thème est réparti entre ses questions, puis entre les sujets de chaque question. Il reflète la hiérarchie des préoccupations des "
               "électeurs mesurée par les enquêtes d'opinion de 2026 : le social, l'immigration et la sécurité "
               "devancent l'environnement et l'international.")

    st.subheader("Axes par thème")
    st.write("Chaque axe est la moyenne de vos réponses aux questions du thème. Certaines questions comptent aussi, "
             "avec un poids réduit, sur un autre axe : l'immigration et la primauté du droit national comptent pour "
             "moitié sur l'axe international, car elles relèvent toutes deux du clivage entre souveraineté nationale "
             "et ouverture (« clivage transnational », Hooghe et Marks). Les axes sont ensuite normalisés : les deux "
             "partis les plus éloignés définissent les extrémités -1 et +1, votre position est donc relative aux partis.")

    st.subheader("Familles de partis")
    fam_cfg = p["classification"]
    meth = {"ward": "Ward", "average": "lien moyen", "complete": "lien complet"}[fam_cfg["methode"]]
    base = ("leurs positions sur les 5 axes, chaque axe comptant autant" if fam_cfg.get("base") == "axes"
            else "leurs réponses à chaque sujet")
    st.write(f"Les partis sont regroupés en {fam_cfg['nb_familles']} familles par classification ascendante "
             f"hiérarchique (méthode de {meth}), d'après {base}. Vous êtes rattaché à la famille du parti dont vous êtes le plus proche : "
             "votre famille est donc toujours celle de votre premier parti.")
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
    st.write(f"Le résultat affiche « Profil hybride » au lieu d'une famille dans deux cas : quand la deuxième famille "
             f"est presque aussi proche que la première (écart inférieur à {s['ecart_min']:.2f} sur l'échelle de "
             f"distance de 0 à 1), ou quand même le parti le plus proche est éloigné (proximité inférieure à "
             f"{100 * (1 - s['distance_max']):.0f} %). Ces seuils ont été calibrés par simulation : ils reconnaissent "
             "la grande majorité des profils proches d'un parti et signalent la plupart des profils qui combinent des "
             "positions de familles éloignées.")

    st.subheader("Tendance")
    st.write("La tendance signale un thème sur lequel vous (ou un parti, comparé aux autres partis de sa famille) "
             "avez un score plus élevé que tous les partis de la famille, ou plus bas que tous.")

    st.subheader("Thèmes qui distinguent les familles")
    eta = pd.DataFrame({
        "Thème": [a["theme"] for a in AXES],
        "η²": [round(m.eta_carre(AXES_PARTIS[a["id"]], FAMILLES), 3) for a in AXES],
    }).sort_values("η²", ascending=False)
    st.dataframe(eta, hide_index=True, width="stretch")
    st.caption("η² mesure la part des différences entre partis, sur un thème, qui s'explique par leur famille "
               "(0 : aucune ; 1 : totale).")
    with st.expander("Détail par sujet"):
        eq = pd.DataFrame({
            "Sujet": [q["titre_court"] for q in QUESTIONS],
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
