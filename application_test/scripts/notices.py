# -*- coding: utf-8 -*-
"""
Notices .odt modifiables à la main, et contrôle de ce qui y a changé.

    python scripts/notices.py generer              # crée les deux notices à partir de donnees/
    python scripts/notices.py verifier             # liste les changements faits à la main (n'écrit rien)
    python scripts/notices.py verifier --appliquer # les reporte dans donnees/, contrôle, régénère les notices
    python scripts/notices.py verifier fichier.odt # même contrôle sur un fichier reçu (.odt ou .docx)

notice/ideaux-types-2027.odt      méthode, 17 sujets (S1), 67 questions (S1.1), partis proches
notice/positions-partis-2027.odt  position, moyens, confiance, justification et sources des 13 partis
notice/reference.json             état des données à la dernière génération : le contrôle compare l'odt à cet
                                  état, puis aux données, pour ne pas écraser une modification plus récente.
Code de sortie : 0 aucun changement, 1 erreur ou conflit, 2 changements trouvés (non appliqués).
"""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))
import textes  # noqa: E402

DOSSIER = RACINE / "notice"
IDEAUX = DOSSIER / "ideaux-types-2027.odt"
POSITIONS = DOSSIER / "positions-partis-2027.odt"
REFERENCE = DOSSIER / "reference.json"
POS_CSV = RACINE / "donnees" / "positions.csv"
VALEUR = {"A": "-2", "B": "-1", "C": "1", "D": "2", "": ""}
NOTE = {"A": "A (−2)", "B": "B (−1)", "C": "C (1)", "D": "D (2)"}
CHAMPS = ("modalite", "moyens", "confiance", "justification", "sources")
NOMS = {"modalite": "position", "a_noter": "à noter", "appui": "mesure d'appui", "mesure": "mesure test",
        "enjeu": "déterminant commun", "nom": "nom", "titre": "titre"}
LIENS = {"S1": "Fiscalité", "S3": "État", "S7": "Famille", "S8": "Médias", "S9": "Énergie"}


def lire_csv(nom):
    with open(RACINE / "donnees" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def net(s):
    """Espaces normalisés (espaces insécables et retours à la ligne compris)."""
    return re.sub(r"\s+", " ", s or "").strip()


# ------------------------------------------------------------------ état des données : {clé: texte}
def etat_donnees():
    e = {f"methode|{r['nom']}": net(r["texte"]) for r in textes.lire(textes.METHODE)["regles"]}
    for s in textes.lire(textes.QUESTIONS)["sujets"]:
        e[f"{s['id']}|titre"], e[f"{s['id']}|enjeu"] = net(s["titre"]), net(s["enjeu"])
        for x in "ABCD":
            e[f"{s['id']}|{x}|type"] = net(s["precisions"][x]["titre"])
            e[f"{s['id']}|{x}|synthese"] = net(s["syntheses"][x])
            e[f"{s['id']}|{x}|detail"] = net(s["precisions"][x]["texte"])
        for i in s["questions"]:
            for c in ("nom", "mesure", "appui", "a_noter"):
                e[f"{i['id']}|{c}"] = net(i.get(c))
            for x in "ABCD":
                e[f"{i['id']}|{x}"] = net(i["positions"][x])
    for r in lire_csv("positions.csv"):
        for c in CHAMPS:
            e[f"{r['question']}|{r['parti']}|{c}"] = net(r[c])
        e[f"{r['question']}|{r['parti']}|sources"] = ";".join(re.findall(r"[A-Z]+\d+", r["sources"]))
    return e


def empreinte(e):
    return hashlib.sha256(json.dumps(e, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10]


# ------------------------------------------------------------------ écriture odt
NS = {"office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
      "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0",
      "fo": "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0", "xlink": "http://www.w3.org/1999/xlink",
      "svg": "urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0", "dc": "http://purl.org/dc/elements/1.1/",
      "manifest": "urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"}
XMLNS = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items() if k != "manifest")


def b(s):
    return f'<text:span text:style-name="Gras">{escape(s)}</text:span>'


def p(contenu, style="Corps"):
    return f'<text:p text:style-name="{style}">{contenu}</text:p>'


def lien(url, texte):
    return f'<text:a xlink:type="simple" xlink:href="{escape(url, {chr(34): "&quot;"})}">{escape(texte)}</text:a>'


def titre(niveau, texte, ancre=None):
    a = f'<text:bookmark text:name="{ancre}"/>' if ancre else ""
    return f'<text:h text:style-name="Heading_20_{niveau}" text:outline-level="{niveau}">{a}{escape(texte)}</text:h>'


class Tableaux:
    """Fabrique les tableaux ; `styles` rassemble les largeurs de colonnes à déclarer."""

    def __init__(self):
        self.styles, self.n = [], 0

    def __call__(self, entetes, lignes, largeurs, nom=None):
        self.n += 1
        t = nom or f"T{self.n}"
        self.styles.append(f'<style:style style:name="{t}" style:family="table"><style:table-properties style:width="{sum(largeurs):.2f}cm" '
                           'table:align="left" fo:margin-top="0.15cm" fo:margin-bottom="0.3cm"/></style:style>')
        o = [f'<table:table table:name="{t}" table:style-name="{t}">']
        for k, larg in enumerate(largeurs):
            self.styles.append(f'<style:style style:name="{t}.{k}" style:family="table-column">'
                               f'<style:table-column-properties style:column-width="{larg}cm"/></style:style>')
            o.append(f'<table:table-column table:style-name="{t}.{k}"/>')
        o.append("<table:table-header-rows>" + self._ligne([escape(x) for x in entetes], "CelluleTitre", "CelluleTitre")
                 + "</table:table-header-rows>")
        o += [self._ligne(x, "Cellule", "Cellule") for x in lignes]
        return "".join(o) + "</table:table>"

    @staticmethod
    def _ligne(cellules, cs, ps):
        return ('<table:table-row table:style-name="Ligne">' + "".join(
            f'<table:table-cell table:style-name="{cs}" office:value-type="string">{p(c, ps)}</table:table-cell>'
            for c in cellules) + "</table:table-row>")


def styles_xml(paysage):
    larg, haut = ("29.7cm", "21cm") if paysage else ("21cm", "29.7cm")

    def para(nom, texte, par="", parent="Standard", affiche=None):
        return (f'<style:style style:name="{nom}" style:display-name="{affiche or nom}" style:family="paragraph" style:parent-style-name="{parent}">'
                f'<style:paragraph-properties {par}/><style:text-properties {texte}/></style:style>')
    taille = lambda n: f'fo:font-size="{n}pt" style:font-size-asian="{n}pt" style:font-size-complex="{n}pt"'  # noqa: E731
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles {XMLNS} office:version="1.3"><office:font-face-decls>
<style:font-face style:name="Titres" svg:font-family="'Liberation Serif', Georgia, serif"/>
<style:font-face style:name="Texte" svg:font-family="'Liberation Sans', Arial, sans-serif"/></office:font-face-decls><office:styles>
<style:default-style style:family="paragraph"><style:text-properties style:font-name="Texte" {taille(10)} fo:language="fr" fo:country="FR" fo:color="#1f2328"/></style:default-style>
<style:style style:name="Standard" style:family="paragraph" style:class="text"/>
{para("Heading_20_1", 'style:font-name="Titres" ' + taille(18), 'fo:margin-top="0.7cm" fo:margin-bottom="0.2cm" fo:keep-with-next="always"', affiche="Heading 1")}
{para("Heading_20_2", 'style:font-name="Titres" ' + taille(14), 'fo:margin-top="0.6cm" fo:margin-bottom="0.15cm" fo:keep-with-next="always"', affiche="Heading 2")}
{para("Heading_20_3", 'fo:font-weight="bold" ' + taille(10.5), 'fo:margin-top="0.45cm" fo:margin-bottom="0.1cm" fo:keep-with-next="always"', affiche="Heading 3")}
{para("Title", 'style:font-name="Titres" ' + taille(24), 'fo:margin-bottom="0.2cm"')}
{para("Corps", "", 'fo:margin-bottom="0.15cm" fo:line-height="125%"')}
{para("Suivi", "", 'fo:margin-bottom="0.1cm" fo:line-height="125%" fo:keep-with-next="always"')}
{para("Rappel", 'fo:color="#57606a" ' + taille(8.5), 'fo:margin-bottom="0.03cm" fo:keep-with-next="always"')}
{para("Cellule", taille(9))}
{para("CelluleTitre", 'fo:font-weight="bold" fo:color="#4b5563" ' + taille(8.5), 'fo:keep-with-next="always"')}
{para("Pied", 'fo:color="#57606a" ' + taille(8), 'fo:text-align="end"')}
<style:style style:name="Gras" style:family="text"><style:text-properties fo:font-weight="bold"/></style:style>
</office:styles><office:automatic-styles><style:page-layout style:name="Page"><style:page-layout-properties fo:page-width="{larg}" fo:page-height="{haut}" style:print-orientation="{'landscape' if paysage else 'portrait'}" fo:margin-top="1.8cm" fo:margin-bottom="1.4cm" fo:margin-left="1.8cm" fo:margin-right="1.8cm"/><style:footer-style><style:header-footer-properties fo:min-height="0.6cm" fo:margin-top="0.3cm"/></style:footer-style></style:page-layout></office:automatic-styles>
<office:master-styles><style:master-page style:name="Standard" style:page-layout-name="Page"><style:footer>{p('<text:page-number text:select-page="current"/> / <text:page-count/>', "Pied")}</style:footer></style:master-page></office:master-styles></office:document-styles>'''


def ecrire_odt(chemin, corps, tab, paysage=False):
    fixe = ('<style:style style:name="Ligne" style:family="table-row"><style:table-row-properties fo:keep-together="always"/></style:style>'
            '<style:style style:name="Cellule" style:family="table-cell"><style:table-cell-properties fo:padding="0.12cm" fo:border="0.5pt solid #d0d7de"/></style:style>'
            '<style:style style:name="CelluleTitre" style:family="table-cell"><style:table-cell-properties fo:padding="0.12cm" fo:border="0.5pt solid #d0d7de" fo:background-color="#e7ebef"/></style:style>')
    contenu = (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {XMLNS} office:version="1.3"><office:automatic-styles>{fixe}'
               + "".join(tab.styles) + "</office:automatic-styles><office:body><office:text>\n" + "\n".join(corps)
               + "\n</office:text></office:body></office:document-content>")
    manifeste = (f'<?xml version="1.0" encoding="UTF-8"?>\n<manifest:manifest xmlns:manifest="{NS["manifest"]}" manifest:version="1.3">'
                 '<manifest:file-entry manifest:full-path="/" manifest:version="1.3" manifest:media-type="application/vnd.oasis.opendocument.text"/>'
                 '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
                 '<manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/></manifest:manifest>')
    ET.fromstring(contenu.encode())
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED) as z:
        for nom, donnees, mode in (("mimetype", "application/vnd.oasis.opendocument.text", zipfile.ZIP_STORED),
                                   ("META-INF/manifest.xml", manifeste, None), ("styles.xml", styles_xml(paysage), None),
                                   ("content.xml", contenu, None)):
            info = zipfile.ZipInfo(nom, (2026, 1, 1, 0, 0, 0))   # date fixe : fichier identique si rien ne change
            z.writestr(info, donnees, compress_type=mode if mode is not None else zipfile.ZIP_DEFLATED)


# ------------------------------------------------------------------ contenu des notices
def ids_source(ids, sources):
    return ", ".join(lien(sources[s]["url"], s) if s in sources and sources[s]["url"].startswith("http") else escape(s) for s in ids)


def lettre_sujet(vals):
    m = sum(vals) / len(vals)
    return "B/C" if abs(m) < 1e-9 else "A" if m <= -1.5 else "B" if m < 0 else "C" if m < 1.5 else "D"


def nombre(x):
    return f"{x:.2f}".replace(".", ",").replace("-", "−")


class Contexte:
    def __init__(self):
        q = textes.lire(textes.QUESTIONS)
        self.themes, self.sujets = q["themes"], q["sujets"]
        self.partis = sorted(lire_csv("partis.csv"), key=lambda r: int(r["ordre"]))
        self.sigles = [r["sigle"] for r in self.partis]
        self.pos = {(r["question"], r["parti"]): r for r in lire_csv("positions.csv")}
        self.sources = {r["id"]: r for r in lire_csv("sources.csv")}
        self.regles = textes.lire(textes.METHODE)["regles"]
        self.poids = float(re.search(r"^poids_moyens:\s*([\d.]+)", (RACINE / "donnees/parametres.yaml").read_text(encoding="utf-8"), re.M)[1])

    def par_theme(self):
        for t in self.themes:
            yield t, [s for s in self.sujets if s["theme"] == t["id"]]

    def note(self, r):
        o = float(r["orientation"])
        return o if r["moyens"] == "" else (1 - self.poids) * o + self.poids * float(r["moyens"])


def tete(c, nom, intro, version):
    o = [p(escape(nom), "Title"), p(f"{b('Version.')} {version}"), p(intro)]
    o.append(p(b("Accès direct"), "Suivi"))
    for t, sujets in c.par_theme():
        o.append(p(escape(t["nom"]) + " : " + " · ".join(lien("#" + s["id"], f"{s['id']} {LIENS.get(s['id'], s['titre'])}") for s in sujets)))
    return o


def notice_ideaux(c, version):
    tab, larg = Tableaux(), [1.6, 11.4, 4.4]
    o = tete(c, "Idéaux-types politiques 2027",
             f"Les {len(c.sujets)} sujets regroupent {len(c.pos) // len(c.partis)} questions, chacune avec une mesure test et quatre "
             "positions idéal-typiques. Les textes et les partis proches se modifient ici à la main ; garder les numéros (S1, S1.1), les "
             "lettres et les intitulés en gras, qui servent à relire le fichier. Les sources se modifient dans la notice des positions.", version)
    o.append(titre(1, "Méthode"))
    o.append(tab(["Élément", "Règle"], [[b(r["nom"]), escape(r["texte"])] for r in c.regles], [4.4, 13.0]))
    o.append(p(b("Abréviations.") + " " + escape(" ; ".join(f"{r['sigle']} : {r['nom']}" for r in c.partis) + ".")))
    o.append(p(b("Base de travail.") + f" {len(c.sources)} références inscrites dans la base du projet. Les programmes n'ont pas tous été lus en entier."))
    for t, sujets in c.par_theme():
        o.append(titre(1, t["nom"]))
        for su in sujets:
            o += [titre(2, f"{su['id']}. {su['titre']}", su["id"]), p(b("Déterminant commun.") + " " + escape(su["enjeu"]), "Suivi")]
            o.append(tab(["Note", "Idéal-type", "Synthèse"],
                         [[NOTE[x], b(su["precisions"][x]["titre"]), escape(su["syntheses"][x])] for x in "ABCD"], [1.6, 4.4, 11.4]))
            o.append(p(b("Détail"), "Suivi"))
            o += [p(b(f"{x}.") + " " + escape(su["precisions"][x]["texte"])) for x in "ABCD"]
            for i in su["questions"]:
                o += [titre(3, f"{i['id']} {i['nom']}"), p(b("Mesure test.") + " " + escape(i["mesure"]), "Suivi")]
                if i.get("appui"):
                    o.append(p(b("Appui.") + " " + escape(i["appui"]), "Suivi"))
                lignes, ids = [], []
                for x in "ABCD":
                    pr = [(s, c.pos[i["id"], s]) for s in c.sigles if c.pos[i["id"], s]["modalite"] == x]
                    lignes.append([NOTE[x], escape(i["positions"][x]),
                                   ", ".join(f"({s})" if r["confiance"] == "faible" else s for s, r in pr) or "–"])
                    ids += [s for _, r in pr for s in r["sources"].split(";") if s]
                o.append(tab(["Note", "Position idéal-typique", "Partis proches"], lignes, larg))
                if i.get("a_noter"):
                    o.append(p(b("À noter.") + " " + escape(i["a_noter"])))
                if ids:
                    o.append(p(b("Sources.") + " " + ids_source(list(dict.fromkeys(ids)), c.sources) + "."))
    o.append(titre(1, "Confiance"))
    o.append(p("Entre parenthèses dans les fiches : position de confiance faible."))
    lignes = []
    for s in c.sigles:
        n = [c.pos[k]["confiance"] for k in c.pos if k[1] == s]
        part = n.count("solide") / len(n)
        lignes.append([b(s), f"{'Bonne' if part >= .7 else 'Moyenne' if part >= .5 else 'Faible'} ({part:.0%})".replace("%", " %"),
                       str(n.count("solide")), str(n.count("faible")), str(n.count("non classé"))])
    o.append(tab(["Parti", "Confiance", "Solides", "Faibles", "Non classés"], lignes, [2.4, 4.4, 3.2, 3.2, 3.2]))
    ecrire_odt(IDEAUX, o, tab)


def notice_positions(c, version):
    tab = Tableaux()
    o = tete(c, "Positions des partis 2027",
             "Une ligne par parti et par question. Se modifient ici à la main : position (A, B, C, D ou – si non classé), moyens "
             "(−2, −1, 1, 2 ou –), confiance (Solide, Faible ou Non classé), justification et sources (numéros séparés par des virgules). "
             "Garder les numéros des questions et les sigles, qui servent à relire le fichier.", version)
    o.append(titre(1, "Résumé par sujet"))
    o.append(p("Lettre d'après la moyenne des orientations, et position sur l'axe de −2 à 2 (orientation et moyens). Tableau calculé : ne pas le modifier."))
    lignes = []
    for su in c.sujets:
        ligne = [b(su["id"]) + " " + escape(LIENS.get(su["id"], su["titre"]))]
        for s in c.sigles:
            rs = [r for r in (c.pos[i["id"], s] for i in su["questions"]) if r["modalite"]]
            ligne.append(f"{b(lettre_sujet([float(r['orientation']) for r in rs]))}<text:line-break/>{nombre(sum(map(c.note, rs)) / len(rs))}" if rs else "–")
        lignes.append(ligne)
    o.append(tab(["Sujet"] + c.sigles, lignes, [4.3] + [1.67] * 13, "Resume"))
    for t, sujets in c.par_theme():
        o.append(titre(1, t["nom"]))
        for su in sujets:
            o.append(titre(2, f"{su['id']}. {su['titre']}", su["id"]))
            for i in su["questions"]:
                o += [titre(3, f"{i['id']} {i['nom']}"), p(b("Mesure test.") + " " + escape(i["mesure"]), "Rappel")]
                o += [p(b(NOTE[x]) + " " + escape(i["positions"][x]), "Rappel") for x in "ABCD"]
                lignes = []
                for s in c.sigles:
                    r = c.pos[i["id"], s]
                    lignes.append([b(s), r["modalite"] or "–", r["moyens"].replace("-", "−") or "–", r["confiance"].capitalize(),
                                   escape(net(r["justification"])), ids_source([x.strip() for x in r["sources"].split(";") if x.strip()], c.sources) or "–"])
                o.append(tab(["Parti", "Position", "Moyens", "Confiance", "Justification", "Sources"], lignes, [1.6, 1.9, 1.9, 2.3, 12.9, 5.4]))
    ecrire_odt(POSITIONS, o, tab, paysage=True)


# ------------------------------------------------------------------ lecture odt
def T(balise):
    a, n = balise.split(":")
    return f"{{{NS[a]}}}{n}"


IGNORE = {T("office:annotation"), T("text:tracked-changes"), T("text:note"), T("text:table-of-content")}


def texte(el):
    if el.tag in IGNORE:
        return ""
    if el.tag in (T("text:s"), T("text:tab"), T("text:line-break")):
        return " "
    s = el.text or ""
    for x in el:
        s += texte(x) + (" " if x.tag in (T("text:p"), T("text:h")) else "") + (x.tail or "")
    return s


def blocs(el):
    for x in el:
        if x.tag in (T("text:p"), T("text:h")):
            yield net(texte(x)), None
        elif x.tag == T("table:table"):
            yield None, [[net(texte(c)) for c in ligne if c.tag == T("table:table-cell")] for ligne in x.iter(T("table:table-row"))]
        elif x.tag not in IGNORE:
            yield from blocs(x)


def vide(s):
    return "" if s in ("–", "—", "-", "−") else s


def code(k):
    """Les notices antérieures au 30/12/2026 notaient Q1 et Q1.1 ce qui s'appelle maintenant S1 et S1.1."""
    return re.sub(r"^Q(?=\d)", "S", k)


def lire_odt(chemin):
    """Renvoie (type, version, {clé: texte}, problèmes)."""
    chemin = Path(chemin)
    if chemin.suffix.lower() != ".odt":
        dossier = tempfile.mkdtemp()
        subprocess.run(["soffice", "--headless", "--convert-to", "odt", "--outdir", dossier, str(chemin)], check=True, capture_output=True)
        chemin = Path(dossier) / (chemin.stem + ".odt")
    with zipfile.ZipFile(chemin) as z:
        corps = ET.fromstring(z.read("content.xml")).find(f"{T('office:body')}/{T('office:text')}")
    e, pb, version, su, i, genre = {}, [], None, None, None, None
    labels = {"Déterminant commun.": "enjeu", "Mesure test.": "mesure", "Appui.": "appui", "À noter.": "a_noter"}

    def poser(cle, val):
        if cle in e and e[cle] != val:
            pb.append(f"{cle.replace('|', ' ')} : présent deux fois")
        e[cle] = val

    for ligne, tableau in blocs(corps):
        if tableau is None:
            if m := re.match(r"Version\. .*?([0-9a-f]{10})", ligne):
                version = m[1]
            elif m := re.match(r"([SQ]\d+\.\d+) +(.*)", ligne):
                i = code(m[1])
                poser(f"{i}|nom", m[2])
                e.setdefault(f"{i}|appui", ""), e.setdefault(f"{i}|a_noter", "")
            elif m := re.match(r"([SQ]\d+)\. +(.*)", ligne):
                su, i = code(m[1]), None
                poser(f"{su}|titre", m[2])
            elif i and (m := re.match(r"([A-D]) \(.?\d\) +(.*)", ligne)):
                poser(f"{i}|{m[1]}", m[2])
            elif su and not i and (m := re.match(r"([A-D])\. +(.*)", ligne)):
                poser(f"{su}|{m[1]}|detail", m[2])
            else:
                for lab, champ in labels.items():
                    if ligne.startswith(lab) and (i if champ != "enjeu" else su):
                        cle = f"{su if champ == 'enjeu' else i}|{champ}"
                        e.pop(cle, None) if e.get(cle) == "" else None
                        poser(cle, ligne[len(lab):].strip())
            continue
        if not tableau:
            continue
        entetes, lignes = tableau[0], tableau[1:]
        if entetes[:2] == ["Élément", "Règle"]:
            genre = "ideaux"
            for x in lignes:
                poser(f"methode|{x[0]}", x[1])
        elif "Synthèse" in entetes and su:
            for x in lignes:
                poser(f"{su}|{x[0][:1]}|type", x[1]), poser(f"{su}|{x[0][:1]}|synthese", x[2])
        elif "Partis proches" in entetes and i:
            for x in lignes:
                poser(f"{i}|{x[0][:1]}", x[1])
                for s in re.findall(r"[A-Z]+", x[2]):
                    poser(f"{i}|{s}|modalite", x[0][:1])
        elif "Justification" in entetes and i:
            genre = "positions"
            for x in lignes:
                if len(x) < 6:
                    pb.append(f"{i} : ligne illisible ({' / '.join(x)[:60]})")
                    continue
                s = x[0]
                poser(f"{i}|{s}|modalite", vide(x[1]).upper()), poser(f"{i}|{s}|moyens", vide(x[2]).replace("−", "-").replace("–", "-").replace("+", ""))
                poser(f"{i}|{s}|confiance", x[3].lower()), poser(f"{i}|{s}|justification", x[4])
                ids = re.findall(r"[A-Z]+\d+", x[5])
                if reste := re.sub(r"[A-Z]+\d+|[\s,;.–—−-]", "", x[5]):
                    pb.append(f"{i} {s} : sources illisibles (« {reste[:40]} »)")
                poser(f"{i}|{s}|sources", ";".join(ids))
    return genre, version, e, pb


# ------------------------------------------------------------------ contrôle
def trouver_reference(version):
    """État de référence correspondant à la version du fichier : actuel, sinon dans l'historique git."""
    if REFERENCE.exists():
        r = json.loads(REFERENCE.read_text(encoding="utf-8"))
        if r["version"] == version:
            return {code(k): x for k, x in r["etat"].items()}
    chemin = REFERENCE.relative_to(RACINE).as_posix()
    commits = subprocess.run(["git", "log", "--format=%H", "--", chemin], cwd=RACINE, capture_output=True, text=True).stdout.split()
    for h in commits:
        s = subprocess.run(["git", "show", f"{h}:./{chemin}"], cwd=RACINE, capture_output=True, text=True).stdout
        if s and json.loads(s)["version"] == version:
            return {code(k): x for k, x in json.loads(s)["etat"].items()}
    return None


def attendu(genre, ref):
    """Clés que le fichier doit contenir."""
    if genre == "positions":
        champs = {k for k in ref if k.count("|") == 2 and k.split("|")[2] in CHAMPS}
        return champs | {k for k in ref if k.endswith(("|nom", "|titre", "|mesure"))} | {
            k for k in ref if re.fullmatch(r"S\d+\.\d+\|[A-D]", k)}
    return {k for k in ref if not (k.count("|") == 2 and k.split("|")[2] in CHAMPS)} | {k for k in ref if k.endswith("|modalite")}


def comparer(chemin):
    genre, version, e, pb = lire_odt(chemin)
    if genre is None:
        return [], [f"{Path(chemin).name} : ce n'est pas une notice reconnue"]
    ref = trouver_reference(version)
    if ref is None:
        return [], [f"{Path(chemin).name} : version « {version} » inconnue, impossible de comparer"]
    ch = []
    voulu = attendu(genre, ref)
    for n in dict.fromkeys(k.split("|")[0] for k in voulu if not k.startswith("methode|")):   # titre effacé ou renuméroté
        if not any(k.startswith(n + "|") for k in e):
            pb.append(f"{n} : titre introuvable dans le fichier, le numéro « {n} » a été effacé ou modifié")
            voulu = {k for k in voulu if not k.startswith(n + "|")}
    for k in ref:
        if k not in voulu:
            continue
        if k in e:
            if e[k] != ref[k]:
                ch.append((k, ref[k], e[k]))
        elif k.endswith("|modalite") and genre == "ideaux":
            if ref[k]:
                pb.append(f"{k.replace('|modalite', '').replace('|', ' ')} : parti absent du tableau « Partis proches »")
        else:
            pb.append(f"{k.replace('|', ' ')} : introuvable dans le fichier")
    pb += [f"{k.replace('|', ' ')} : élément inconnu (numéro, sigle ou règle modifié ?)" for k in e
           if k not in ref and not (genre == "positions" and k.endswith(("|appui", "|a_noter")))]
    return ch, pb


def valider_changements(ch, sources):
    pb, notes = [], []
    par = {}
    for k, av, ap in ch:
        *_, champ = k.split("|")
        nom = k.replace("|", " ")
        if champ == "modalite" and ap not in VALEUR:
            pb.append(f"{nom} : « {ap} » (attendu A, B, C, D ou –)")
        elif champ == "moyens" and ap not in VALEUR.values():
            pb.append(f"{nom} : « {ap} » (attendu −2, −1, 1, 2 ou –)")
        elif champ == "confiance" and ap not in ("solide", "faible", "non classé"):
            pb.append(f"{nom} : « {ap} » (attendu Solide, Faible ou Non classé)")
        elif champ == "sources":
            inconnues = [s for s in ap.split(";") if s and s not in sources]
            pb += [f"{nom} : source {s} absente de sources.csv" for s in inconnues]
        elif champ not in ("appui", "a_noter", "justification", "moyens", "modalite") and not ap:
            pb.append(f"{nom} : texte vide")
        if k.startswith("methode|"):
            notes.append(f"{nom} : règle modifiée. Le texte sera reporté, mais le calcul et CLAUDE.md sont à revoir avec Claude.")
        if k.count("|") == 2 and champ in CHAMPS:
            par.setdefault(k.rsplit("|", 1)[0], set()).add(champ)
    for k, champs in par.items():
        if "modalite" in champs and not champs & {"justification", "sources"}:
            notes.append(f"{k.replace('|', ' ')} : position changée sans nouvelle justification ni source")
    return pb, notes


def appliquer(ch):
    pos = {}
    q, m = textes.lire(textes.QUESTIONS), textes.lire(textes.METHODE)
    sujets = {s["id"]: s for s in q["sujets"]}
    questions = {i["id"]: i for s in q["sujets"] for i in s["questions"]}
    regles = {r["nom"]: r for r in m["regles"]}
    tq = tm = False
    for k, _, ap in ch:
        c = k.split("|")
        if c[0] == "methode":
            regles[c[1]]["texte"], tm = ap, True
        elif c[-1] in CHAMPS:
            pos.setdefault((c[0], c[1]), {})[c[2]] = ap
        else:
            tq = True
            if len(c) == 3:
                x = sujets[c[0]]
                if c[2] == "synthese":
                    x["syntheses"][c[1]] = ap
                else:
                    x["precisions"][c[1]][{"type": "titre", "detail": "texte"}[c[2]]] = ap
            elif c[1] in "ABCD":
                questions[c[0]]["positions"][c[1]] = ap
            else:
                (questions if "." in c[0] else sujets)[c[0]][c[1]] = ap
    if tq:
        textes.ecrire(textes.QUESTIONS, q)
    if tm:
        textes.ecrire(textes.METHODE, m)
    if pos:
        lignes = lire_csv("positions.csv")
        for r in lignes:
            if v := pos.get((r["question"], r["parti"])):
                r.update(v)
                if "modalite" in v:
                    r["orientation"] = VALEUR[v["modalite"]]
        f = io.StringIO()
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), lineterminator="\r\n")
        w.writeheader(), w.writerows(lignes)
        POS_CSV.write_text(f.getvalue(), encoding="utf-8", newline="")


def montrer(k, av, ap):
    c = k.split("|")
    qui = " ".join(c[:-1]) if c[0] != "methode" else "Méthode"
    if len(c) == 2 and c[1] in "ABCD":
        return f"  {c[0]}, réponse {c[1]}\n      avant : {av}\n      après : {ap}"
    quoi = NOMS.get(c[-1], c[-1])
    if c[-1] in ("modalite", "moyens", "confiance"):
        return f"  {qui}, {quoi} : {av or '–'} → {ap or '–'}"
    return f"  {qui}, {quoi}\n      avant : {av or '–'}\n      après : {ap or '–'}"


def verifier(fichiers, app):
    ch, pb, d = {}, [], etat_donnees()
    for f in fichiers:
        if not Path(f).exists():
            pb.append(f"{f} : fichier absent (lancer « generer »)")
            continue
        c, x = comparer(f)
        pb += x
        for k, av, ap in c:
            if k in ch and ch[k][1] != ap:
                pb.append(f"{k.replace('|', ' ')} : deux valeurs différentes selon la notice (« {ch[k][1]} » et « {ap} »)")
            ch[k] = (av, ap)
    faits = [(k, av, ap) for k, (av, ap) in ch.items() if d.get(k) != ap]
    for k, av, ap in faits:
        if d.get(k) != av:
            pb.append(f"{k.replace('|', ' ')} : modifié aussi dans donnees/ depuis (« {d.get(k)} »), à trancher")
    erreurs, notes = valider_changements(faits, {r["id"] for r in lire_csv("sources.csv")})
    pb += erreurs
    print(f"CHANGEMENTS FAITS À LA MAIN ({len(faits)})")
    for x in faits:
        print(montrer(*x))
    if notes:
        print(f"\nÀ SAVOIR ({len(notes)})", *("  ! " + n for n in notes), sep="\n")
    if pb:
        print(f"\nPROBLÈMES ({len(pb)}), rien n'est appliqué tant qu'ils restent", *("  ✗ " + n for n in pb), sep="\n")
        return 1
    if not faits:
        perime = REFERENCE.exists() and json.loads(REFERENCE.read_text(encoding="utf-8"))["version"] != empreinte(d)
        print("\nLes données ont changé depuis la génération : lancer « generer »." if perime else "\nNotices et données identiques.")
        return 0
    if not app:
        print("\nRien n'est écrit. Pour reporter ces changements dans donnees/ : ajouter --appliquer")
        return 2
    sauve = {f: f.read_bytes() for f in (POS_CSV, textes.QUESTIONS, textes.METHODE)}
    try:
        appliquer(faits)
        r = subprocess.run([sys.executable, str(RACINE / "scripts/valider.py"), "--court"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stdout + r.stderr)
    except BaseException:
        for f, o in sauve.items():
            f.write_bytes(o)
        print("\nContrôle en échec : données remises dans leur état d'avant.")
        raise
    print(f"\n{len(faits)} changement(s) reporté(s) dans donnees/.")
    generer(True)
    return 0


def generer(forcer=False):
    if not forcer:
        for f in (IDEAUX, POSITIONS):
            if f.exists():
                c, x = comparer(f)
                if c or x:
                    raise SystemExit(f"{f.name} contient des modifications à la main non reportées : lancer « verifier » d'abord "
                                     "(ou « generer --forcer » pour les abandonner).")
    DOSSIER.mkdir(exist_ok=True)
    e = etat_donnees()
    v = empreinte(e)
    texte_v = f"{date.today():%d/%m/%Y}, {v}"
    if REFERENCE.exists() and IDEAUX.exists() and POSITIONS.exists() and (r := json.loads(REFERENCE.read_text(encoding="utf-8")))["version"] == v:
        texte_v = r["mention"]
    c = Contexte()
    notice_ideaux(c, texte_v), notice_positions(c, texte_v)
    REFERENCE.write_text(json.dumps({"version": v, "mention": texte_v, "etat": e}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(RACINE / "scripts/generer_notice.py")], check=True)
    print(f"Notices générées dans notice/ (version {texte_v}).")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=("generer", "verifier"))
    a.add_argument("fichiers", nargs="*")
    a.add_argument("--appliquer", action="store_true")
    a.add_argument("--forcer", action="store_true")
    a = a.parse_args()
    if a.action == "generer":
        generer(a.forcer)
        return 0
    return verifier(a.fichiers or [IDEAUX, POSITIONS], a.appliquer)


if __name__ == "__main__":
    sys.exit(main())
