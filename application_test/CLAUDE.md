# Consignes pour Claude — fichiers de l'application

Application Streamlit « Cartographie politique ». La méthode et les règles sur les sources sont dans `../CLAUDE.md`.
**Les données sont séparées du code** : questionnaire, positions et paramètres se modifient dans `donnees/`,
jamais dans `app.py`.

## Carte des fichiers

| Fichier | Contenu | Qui le modifie |
|---|---|---|
| `donnees/questions.yaml` | 17 questions, 67 sous-indicateurs : enjeu, synthèses, précisions, mesure test, appui, « à noter », positions A à D. Textes validés, à ne pas reformuler | Sur demande, garder la mise en forme |
| `donnees/methode.yaml` | Règles de la méthode affichées dans la notice | Sur demande |
| `donnees/positions.csv` | Une ligne par (sous-indicateur, parti) : modalite, orientation, moyens, confiance, justification, sources | Après accord, avec le module `csv` |
| `donnees/sources.csv` | Références (id, type, titre, auteur ou média, date, url, questions, partis, tags) | `ajouter_sources.py`, `tags.py` |
| `donnees/champs_lexicaux.yaml` | Mots qui signalent chaque sous-indicateur, pour la recherche seulement | Édition directe, puis `tester_recherche.py` |
| `donnees/validation/requetes_recherche.yaml` | Requêtes d'essai de la recherche | Édition directe |
| `donnees/partis.csv` | Sigle, nom, couleur, leader de référence, ordre | Édition directe |
| `donnees/parametres.yaml` | Poids des thèmes, charges croisées, libellés des axes, familles, seuils du profil hybride | Édition directe |
| `donnees/validation/ches2024_france.csv` | Données CHES 2024 pour la validation externe | Ne pas modifier |
| `notice/ideaux-types-2027.odt` | Notice : méthode, questionnaire, partis proches | **Par l'utilisateur, à la main** ; sinon générée |
| `notice/positions-partis-2027.odt` | Notice : positions, moyens, confiance, justification, sources | **Par l'utilisateur, à la main** ; sinon générée |
| `notice/reference.json` | État des données à la dernière génération, pour repérer les changements | Jamais à la main |
| `NOTICE_CODAGE.md` | Les positions en version lisible sur GitHub | Jamais à la main |
| `moteur.py` | Tous les calculs | Seulement si la méthode change |
| `app.py` | Interface | Seulement pour l'interface |
| `carte.html` | Dessin de la carte des résultats (données et calculs fournis par `app.py` et `moteur.py`) | Seulement pour l'interface |
| `METHODOLOGIE.md` | Justification des méthodes | Si une méthode ou un poids change |

## Après toute modification de `donnees/` (depuis `application_test/`)

1. `python scripts/valider.py` : aucune erreur bloquante ne doit rester. Lire familles, axes et corrélations avec
   le CHES (alerte si rho < 0,7).
2. `python scripts/notices.py generer` : régénère les deux .odt et `NOTICE_CODAGE.md`. Le script refuse si un .odt
   contient des modifications à la main non reportées : passer d'abord par « verifier ».
3. Si les poids, les charges ou beaucoup de positions changent : `python scripts/calibrer_seuils.py`, puis
   proposer les seuils à l'utilisateur et mettre à jour `METHODOLOGIE.md`.
4. `python scripts/controle.py` : contrôle final (données, notices, application), à réussir avant de pousser.
5. Résumer à l'utilisateur ce qui a changé dans les résultats (familles, axes, alertes).

## Notices modifiées à la main

- `python scripts/notices.py verifier` liste chaque changement (avant, après) sans rien écrire. Avec un chemin
  (`verifier fichier.odt`, .docx accepté), il contrôle un fichier renvoyé par l'utilisateur, même issu d'une version
  plus ancienne.
- Montrer la liste à l'utilisateur, puis `verifier --appliquer` après son accord : report dans `donnees/`, contrôle,
  régénération. Rien n'est écrit s'il reste un problème (lettre ou source inconnue, titre effacé, donnée modifiée
  entre-temps des deux côtés).
- Une position changée à la main sans justification ni source nouvelle est signalée : demander le fait daté.
- Un texte de méthode modifié ne change pas le calcul : revoir `../CLAUDE.md`, `parametres.yaml` ou `moteur.py`.

## Tâches courantes

**Changer la position d'un parti** : modifier la ligne `(sous-indicateur, parti)` ; mettre à jour **en même temps**
`orientation` (accordée à la lettre), `moyens` (−2, −1, 1, 2 ou vide), `justification` (fait daté, sans jugement),
`sources` (ids séparés par `;`) et `confiance` (`solide`, `faible` ou `non classé`). Modalité vide = parti non
classé, ignoré sur ce sous-indicateur.

**Ajouter une source** : id unique (`P..` presse, `R..` comparateur, `L..` littérature, `M..` programme), colonnes
`questions` (« Q6 ; Q7 ») et `partis` (« NE ; LR ») remplies.

**Changer un texte du questionnaire** : seulement à la demande de l'utilisateur. Question ≤ 120 caractères, réponse
≤ 150. **Ne jamais inverser l'ordre des réponses** ni renuméroter. Si le sens d'une réponse change, revérifier les
13 partis. Contrôler que l'écran tient sans défilement sur téléphone.

**Changer un poids** : `poids_themes` ou `multiplicateurs_questions` dans `parametres.yaml`, avec un commentaire qui
justifie le choix (source). Puis valider et recalibrer les seuils.

**Ajouter un parti** : ligne dans `partis.csv` et une ligne par sous-indicateur dans `positions.csv`. Si `valider.py`
signale une famille sans ancre ou avec deux ancres, proposer un nouveau découpage avant de modifier quoi que ce soit.

## Niveaux de sources

1 = recherche et expertise publique (CHES, Cevipof, COR, Cour des comptes, OFCE, IPP, Conseil d'État, Conseil
constitutionnel…) ; 2 = presse de référence et vérification des faits, d'orientations différentes ; 3 = comparateurs
(faits seulement) ; 4 = partis et programmes (faits sur le parti lui-même). Organes de parti et sites de candidats :
exclus du consensus. **Presse du groupe Bolloré** (CNews, Europe 1, JDD, Paris Match, Capital, Prisma Media) : faits
vérifiables seulement (citation datée, vote, chiffre officiel, événement établi), jamais ses qualifications ni ses
éditoriaux ; préférer une source équivalente hors du groupe.

Si un parti décrit sa mesure de façon nettement contraire à la réalité, établie par au moins deux sources
indépendantes de niveau 1 ou 2 et d'orientations différentes, suivre ce consensus et le signaler dans la justification.

## Règles de neutralité

- **Neutralité axiologique** : aucun jugement de valeur dans les questions, les positions et les explications. Un
  terme connoté n'est pas exclu dans l'absolu, mais il ne doit pas créer de déséquilibre : une position ne paraît
  jamais plus avantageuse que l'autre. Verbes du même type, une raison donnée des deux côtés ou d'aucun, arguments
  qui se répondent et sont attribués à leurs partisans. Écrire « minorités de genre » plutôt que « personnes non
  binaires ».
- Décrire les positions par des faits datés et sourcés, sans qualificatif évaluatif.
- Ne pas modifier une position sans source ; si l'utilisateur en donne une, l'ajouter à `sources.csv`.
- **Toute nouvelle source peut toucher le classement** : revoir les partis concernés et proposer la mise à jour.
- Signaler toute modification qui avantage ou désavantage systématiquement un camp.

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```
L'application recharge les données quand un fichier de `donnees/` change.
