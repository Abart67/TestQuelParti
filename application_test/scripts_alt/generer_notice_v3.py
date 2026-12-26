"""Génère notice/notice_v3.odt (modèle « une mesure, deux positions ») depuis donnees_alt/mesures_v3.yaml.

Le .odt est ensuite le document de correction de l'utilisateur : refus de l'écraser sans --force.
Usage, depuis application_test/ : python3 scripts_alt/generer_notice_v3.py [--force]
"""
import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
ALT = RACINE / "donnees_alt"
SORTIE = RACINE / "notice" / "notice_v3.odt"
SIGLES = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()
AFFICHEES, VIVIER, SEUIL = 4, 6, 5  # mesures par sous-thème, taille visée, imputations qui déclenchent l'alerte

INTRO = """
# Mode d'emploi

Cette notice décrit le nouveau questionnaire : une mesure, deux positions opposées, quatre réponses
possibles. Elle s'ajoute aux deux notices précédentes, qui ne changent pas.

**Pour proposer une modification :** corrigez directement ce document, de préférence avec le suivi des
modifications (menu Édition, Suivi des modifications, Enregistrer), puis renvoyez-le. Vos changements
seront reportés dans les fichiers du projet, avec la liste de ce qui a été repris.

Vous pouvez tout modifier : le titre d'une mesure, ses deux positions, l'explication, le code d'un
parti ou son motif. Pour ajouter une mesure, écrivez son titre et ses deux positions.

**Pour discuter :** chaque mesure se termine par une partie « Remarques », sous forme de conversation.
Écrivez à la suite de **Vous :**. Je réponds en dessous dans la version suivante, et l'échange est
conservé. Les remarques sur un sous-thème pas encore rédigé vont aussi à leur place, et celles qui
concernent tout le questionnaire vont dans « Remarques générales », juste après.

# Remarques générales

{generales}

# Le modèle en bref

|  | Nombre |
|:-----------------------------------------------|-------:|
| Sous-thèmes | {st} |
| Mesures affichées par sous-thème | {aff} |
| **Réponses demandées au répondant** | **{rep}** |
| Positions à lire (deux par mesure) | {pos} |
| Mesures visées dans la réserve (six par sous-thème) | {viv} |
| Mesures prêtes à ce jour | {pret} |
| Mesures à documenter | {doc} |

**Réponses et codes.** Le répondant choisit : tout à fait A (−2), plutôt A (−1), plutôt B (1),
tout à fait B (2). Les partis reçoivent les mêmes codes, qu'il ne voit pas.

**Calcul.** Le score d'un axe est la moyenne de toutes ses questions, ramenée entre −1 et 1 d'après les
partis les plus extrêmes. Le classement par sous-thème sert seulement à décrire. La clause
« position révolutionnaire » peut s'appliquer à LO, question par question ; elle l'est ici
pour tout l'axe économique (dans Q1, elle change une seule réponse, les impôts de production), pour
l'immigration (elle change une seule réponse, les signes religieux à l'université), pour les écarts de
salaire entre femmes et hommes et pour les cinq mesures sur les médias : code −2, comme les partis les plus à gauche.

**Lecture des codes.** ±2 : mesure forte ou rejet net. ±1 : position nuancée, partielle ou imputée.
*Imputée* : aucune source directe, position déduite. *À vérifier* : une source existe, mais elle est
ambiguë ou indirecte. Les numéros P renvoient à `donnees/sources.csv`.

# Coder le maintien d'une règle

Garder une règle n'est ni progressiste ni conservateur en soi : tout dépend de ce à quoi le parti
s'oppose. Le texte de la mesure passe d'abord : si garder la règle y figure en A ou en B, le code suit.
Sinon, et pour choisir ce côté quand on rédige, on s'arrête à la première question qui tranche.

1. **Qui veut changer la règle aujourd'hui ?** Seulement des partis qui défendent B : la garder est du
   côté A (code négatif). Seulement des partis qui défendent A : la garder est du côté B (code positif).
2. **Si les deux camps veulent la changer, que ferait le parti à la marge ?** Le code suit le côté vers
   lequel il l'ajusterait, ou l'opposé du changement qu'il refuse le plus.
3. **S'il ne le dit pas, comment a-t-il voté sur cette règle ?** Le vote donne le côté ; un vote indirect
   est marqué « imputée ».
4. **Si rien ne tranche, la mesure est mal découpée** : on la réécrit.

**Force du code.** ±2 : refus net de tout changement. ±1 : maintien nuancé, avec des ajustements.

**État actuel du débat.** Si le débat s'est déplacé, le côté se décide d'après le débat d'aujourd'hui, pas
d'après celui de l'époque où la règle a été créée. Une déclaration ancienne est relue dans ce cadre et,
si elle est la seule source, marquée « à vérifier ».

# Règles de rédaction d'une mesure

1. Choisir A oblige à refuser B.
2. Une mesure ne contient qu'une seule idée.
3. A et B sont deux actions concrètes, pas un but face à un moyen.
4. Chaque camp accepterait la phrase qui décrit sa position.
5. Celui qui veut garder la situation actuelle sait où répondre.
6. Aucun parti ne tombe du mauvais côté pour une question de vocabulaire.
7. Au moins deux partis défendent chaque position.
8. À partir de {seuil} positions imputées sur 13, Claude prévient et vous décidez : garder la mesure ou
   la placer dans « Mesures à documenter ».
9. Le code repose sur le sujet exact de la mesure. Par exemple, condamner l'esclavage ne dit rien de la
   position d'un parti sur la colonisation.
10. **Neutralité axiologique.** Le questionnaire ne porte aucun jugement de valeur, et les deux
    positions ont la même tonalité : l'une ne paraît pas plus avantageuse que l'autre. Un mot
    connoté reste possible si l'autre position a un mot de même poids. Trois contrôles : les verbes sont
    du même type ; une raison est donnée des deux côtés ou d'aucun ; les arguments du (?) se répondent et
    sont attribués aux partisans de chaque position.
11. **Vocabulaire.** Écrire « minorités de genre » plutôt que « personnes non binaires ».
"""


def sources():
    with open(RACINE / "donnees" / "sources.csv", encoding="utf-8-sig") as f:
        return {r["id"]: r["url"] for r in csv.DictReader(f)}


def signe(n):
    return str(n).replace("-", "−")


def controler(D, S):
    for q, d in D.items():
        for m in d["mesures"] + d.get("reserve", []) if q.startswith("Q") else []:
            p = m["partis"]
            assert list(p) == SIGLES and len(m["court"]) == 2, m["titre"]
            assert all(v[0] in (-2, -1, 1, 2) for v in p.values()), m["titre"]
            assert all(abs(v[0]) == 1 for v in p.values() if v[1] == "imputée"), m["titre"]
            if (n := sum(v[1] == "imputée" for v in p.values())) >= SEUIL:
                print(f"À ARBITRER : {q}, « {m['titre']} », {n} positions imputées sur {len(p)}")
            assert min(sum(v[0] < 0 for v in p.values()), sum(v[0] > 0 for v in p.values())) >= 2, m["titre"]
            assert all(i in S for v in p.values() for i in v[3].split(";")), m["titre"]


def liens(t, S):
    return re.sub(r"\bP\d{2,}\b", lambda m: f"[{m[0]}]({S[m[0]]})" if S.get(m[0]) else m[0], t)


def remarques(liste, S):
    """Conversation d'une mesure, terminée par une réplique vide à remplir par l'utilisateur."""
    return "\n".join([f"**{a} ({d}) :** {liens(t, S)}\n" for a, d, t in liste or []] + ["**Vous :** …\n"])


def mesure(n, m, S):
    L = [f"\n### {n}. {m['titre']}\n", f"**Position A :** {m['A']}\n", f"**Position B :** {m['B']}\n",
         f"*Version courte pour le téléphone :* {m['court'][0]} / {m['court'][1]}\n",
         "**Texte du bouton (?)**\n", f"- Ce que cela veut dire : {m['sens']}",
         f"- Aujourd'hui : {m['aujourdhui']}", f"- Les partisans de A disent : {m['pourA']}", f"- Les partisans de B disent : {m['pourB']}\n",
         "**Position des partis**\n", "| Parti | Code | Motif | Sources |",
         "|:------|:----:|:--------------------------------------------------|:------------|"]
    for p, (c, statut, motif, src) in m["partis"].items():
        s = f"*({statut})* " if statut else ""
        L.append(f"| {p} | {signe(c)} | {s}{motif} | {liens(src.replace(';', ', '), S)} |")
    return L + ["\n**Remarques**\n", remarques(m.get("remarques"), S)]


def markdown():
    S = sources()
    D = yaml.safe_load((ALT / "mesures_v3.yaml").read_text(encoding="utf-8"))
    controler(D, S)
    qy = yaml.safe_load((RACINE / "donnees" / "questions.yaml").read_text(encoding="utf-8"))
    nom = {q["id"]: q["titre"] for q in qy["questions"]}
    pret = sum(len(d["mesures"]) for q, d in D.items() if q.startswith("Q"))
    st = len(nom)
    L = ["---", 'title: "Cartographie politique : notice du nouveau questionnaire (version 3)"', "lang: fr-FR",
         "toc-title: Table des matières", "---",
         INTRO.format(st=st, aff=AFFICHEES, rep=st * AFFICHEES, pos=2 * st * AFFICHEES, viv=st * VIVIER,
                      pret=pret, doc=len(D["documenter"]), seuil=SEUIL,
                      generales=remarques(D.get("remarques_generales"), S))]
    for t in qy["themes"]:
        L.append(f"\n# {t['nom']}\n")
        for q in [q for q in qy["questions"] if q["theme"] == t["id"]]:
            L.append(f"\n## {q['id']}. {q['titre']}\n")
            if q["id"] in D:
                ms = D[q["id"]]["mesures"]
                L.append(f"*{len(ms)} mesures prêtes. Le répondant en voit {AFFICHEES}.*\n")
                if D[q["id"]].get("note"):
                    L.append(f"*{D[q['id']]['note']}*\n")
                for n, m in enumerate(ms, 1):
                    L += mesure(f"{q['id']}.{n}", m, S)
                if D[q["id"]].get("reserve"):
                    titres = ", ".join(m["titre"] for m in D[q["id"]]["reserve"])
                    L.append(f"\n*En réserve, codées mais non affichées : {titres}.*\n")
            else:
                L.append(f"*À rédiger.* Sujets de départ, repris de l'ancienne version : {D['a_rediger'][q['id']]}.\n")
                L += ["**Remarques**\n", remarques(D.get("remarques_a_rediger", {}).get(q["id"]), S)]
    L.append("\n# Mesures à documenter\n")
    L.append("Ces mesures ne sont pas posées au répondant. Elles reviendront dans le questionnaire quand "
             "assez de partis auront une position connue.\n")
    for m in D["documenter"]:
        L += [f"\n## {m['titre']} ({nom[m['sous_theme']]})\n", f"**Position A :** {m['A']}\n",
              f"**Position B :** {m['B']}\n", f"**Pourquoi elle attend :** {m['raison']}\n",
              f"**Contexte :** {liens(m['contexte'], S)}\n", f"**Déjà connu :** {liens(m['connus'], S)}\n",
              f"**Positions à trouver :** {m['manquants']}\n", f"**Où chercher :** {m['chercher']}\n",
              "**Remarques**\n", remarques(m.get("remarques"), S)]
    return "\n".join(L)


def main():
    if SORTIE.exists() and "--force" not in sys.argv:
        print(f"{SORTIE} existe déjà (il contient peut-être vos corrections) : --force pour l'écraser.")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        md = Path(tmp) / "n.md"
        md.write_text(markdown(), encoding="utf-8")
        subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(SORTIE)], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("remplir_table.py")), str(SORTIE)], check=True)
    print(SORTIE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
