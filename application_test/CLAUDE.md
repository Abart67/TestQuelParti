# Consignes pour Claude — Cartographie politique

Application Streamlit de positionnement politique. **Les données sont séparées du code** :
toute modification du questionnaire, des positions des partis ou des paramètres de calcul se
fait dans `donnees/`, jamais dans `app.py`.

## Carte des fichiers

| Fichier | Contenu | Qui le modifie |
|---|---|---|
| `donnees/questions.yaml` | Thèmes, questions, modalités (libellé court + détail) | Édition directe |
| `donnees/partis.csv` | Sigle, nom, couleur, leader de référence, ordre d'affichage | Édition directe |
| `donnees/positions.csv` | Une ligne par (parti, question) : modalité, confiance, justification, sources | Édition directe |
| `donnees/sources.csv` | Références citées (id, type, titre, auteur ou média, date, url) | Édition directe |
| `donnees/parametres.yaml` | Poids des thèmes, charges croisées, libellés des axes, familles, seuils du profil hybride | Édition directe |
| `donnees/validation/ches2024_france.csv` | Données CHES 2024 pour la validation externe | Ne pas modifier |
| `moteur.py` | Tous les calculs (distance, axes, familles, profil hybride) | Seulement si la méthode change |
| `app.py` | Interface Streamlit | Seulement pour l'interface |
| `NOTICE_CODAGE.md` | Notice générée | **Jamais à la main** : `python scripts/generer_notice.py` |
| `METHODOLOGIE.md` | Justification des méthodes | À mettre à jour si une méthode ou un poids change |

## Après toute modification de `donnees/`

1. `python scripts/valider.py` — aucune erreur bloquante ne doit rester. Lire le rapport :
   familles, positions des partis sur les axes, corrélations avec le CHES (alerte si rho < 0,7).
2. `python scripts/generer_notice.py` — régénère la notice.
3. Si les poids, les charges, la classification ou les positions changent beaucoup :
   `python scripts/calibrer_seuils.py`, puis reporter les seuils proposés dans
   `parametres.yaml` (section `profil_hybride`) et mettre à jour `METHODOLOGIE.md`.
4. Résumer à l'utilisateur ce qui a changé dans les résultats (familles, axes, alertes).

## Tâches courantes

**Changer la position d'un parti** (« passe LR en C sur Q8 ») : modifier la ligne
`(parti, question)` de `positions.csv` ; mettre à jour **en même temps** `justification`
(fait daté, sans jugement), `sources` (ids séparés par `;`) et `confiance` :
- `haute` : position explicite et datée de 2025-2026 ;
- `moyenne` : position plus ancienne, indirecte ou déduite d'un vote de groupe ;
- `faible` : position inférée de la ligne du parti, sans déclaration précise.
Modalité vide = parti sans position : la question est ignorée pour lui.
Position intermédiaire : `B/C` (deux lettres voisines uniquement).

**Ajouter une source** : nouvelle ligne dans `sources.csv` avec un id unique (`P..` presse,
`R..` comparateur, `L..` littérature, `M..` programme), puis la citer dans `positions.csv`.
Ordre de préférence : programme 2026-2027 > déclaration datée du dirigeant > vote du groupe >
position passée.

**Reformuler une question ou une modalité** : `questions.yaml`. Contraintes : question
≤ 120 caractères, libellé ≤ 130 caractères, une seule idée par modalité, vocabulaire courant
(détails techniques dans `detail`), formulation neutre et longueurs comparables entre
modalités. **Ne jamais inverser l'ordre des modalités** : A et la dernière lettre sont les
pôles gauche et droite de l'axe (voir `parametres.yaml`, section `axes`). Si le sens d'une
modalité change, revérifier le codage des 13 partis sur cette question.

**Changer un poids** : `poids_themes` ou `multiplicateurs_questions` dans `parametres.yaml`,
avec un commentaire qui justifie le choix (source). Puis valider et recalibrer les seuils.

**Ajouter une question** (20 au maximum) : ajouter la question dans `questions.yaml` (id
suivant, thème existant, 4 modalités ordonnées) **et** une ligne par parti dans
`positions.csv`. Vérifier le pouvoir discriminant (η² dans le rapport) et la redondance avec
les questions du même thème.

**Ajouter un parti** : ligne dans `partis.csv` (couleur contrastée avec le blanc) et une ligne
par question dans `positions.csv`. La classification peut changer : si `valider.py` signale
une famille sans ancre ou avec deux ancres, proposer à l'utilisateur un nouveau découpage
(`nb_familles`, ancres et noms dans `parametres.yaml`) avant de modifier quoi que ce soit.

**Renommer une famille ou changer une tendance** : `parametres.yaml` (`familles`, `axes`).

## Règle générale de classement des modalités

Valable pour toutes les questions. **Le classement porte avant tout sur les moyens plutôt que
sur les buts** : deux partis qui visent le même objectif (hausse des salaires, baisse de
l'immigration…) sont départagés par la façon d'y parvenir. Les quatre modalités suivent :

| Modalité | Groupe | Rapport au cadre actuel |
|---|---|---|
| A | Rupture à gauche | Changer le cadre actuel |
| B | Statu quo progressiste | Agir au sein du cadre actuel pour le réformer, recherche de compromis |
| C | Statu quo conservateur | Agir au sein du cadre actuel pour le réformer, recherche de compromis |
| D | Rupture à droite | Changer le cadre actuel |

B et C ont la même méthode (réforme dans le cadre, compromis) ; elles ne se distinguent que par
l'orientation, à gauche pour B et à droite pour C. A et D se distinguent de B et C par la
volonté de changer le cadre lui-même (règles, institutions, régime en vigueur), et non par
l'intensité de l'objectif. Les noms des groupes servent au codage : ils ne s'affichent pas dans
l'application.

## Règles de neutralité

- Décrire les positions par des faits datés et sourcés, sans qualificatif évaluatif.
- Ne pas modifier une position sans source ; si l'utilisateur en donne une, l'ajouter à
  `sources.csv`.
- **Toute nouvelle source met à jour le classement** : chaque source apportée par
  l'utilisateur ou trouvée lors d'une recherche est intégrée systématiquement, et le codage
  des partis concernés est revu en conséquence (modalité, justification, confiance dans
  `positions.csv`, ou tableau de classement d'une question en cours de conception).
- Signaler toute modification qui avantage ou désavantage systématiquement un camp (par
  exemple un poids changé sur un seul thème).

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```
L'application recharge automatiquement les données quand un fichier de `donnees/` change.
