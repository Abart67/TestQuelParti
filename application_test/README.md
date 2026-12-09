# Cartographie politique

Application Streamlit de positionnement politique, pensée d'abord pour le mobile. Le répondant
remplit un questionnaire de 15 questions (une à la fois, modalités A à E) et obtient sa famille
politique, ses partis les plus proches, sa position sur 5 axes et un radar de proximité avec 13 partis.

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Fichiers à placer à côté de `app.py`

| Fichier | Rôle |
|---|---|
| `positions_partis.csv` | **Codage des 13 partis sur les 15 questions** (voir format ci-dessous). Obligatoire. |
| `matrice_distances.csv` | Distances de Manhattan entre partis (15 questions), ordre des partis du radar. |
| `classes_partis.csv` | Famille politique de chaque parti (CAH réalisée en amont). |
| `scores_normalises_axes.csv` | Scores des partis sur les 5 axes (échelle 1 à 5). |

Les CSV peuvent être en UTF-8 ou en Windows-1252, avec virgule décimale.

### Format de `positions_partis.csv`

Une ligne par parti (nom avec sigle entre parenthèses, comme dans `matrice_distances.csv`, ou sigle seul),
une colonne par question. Seul le numéro compte dans l'en-tête : `Q1`, `Q1_Fiscalite`… `Q15_Institutions_democratie` sont tous acceptés. Valeurs acceptées : une lettre `A` à `E` (`A` à `D` pour les questions
à quatre modalités), une position intermédiaire `B/C`, ou un nombre (`2.5`).

```csv
Parti,Q1,Q2,Q3,Q4,Q5,Q6,Q7,Q8,Q9,Q10,Q11,Q12,Q13,Q14,Q15
Lutte ouvrière (LO),A,A,A,A,A,A,A,A,A,A,A,A,A,A,A
...
```

## Logique de calcul

- **Distance** : somme des écarts absolus entre les codes (A = 1, B = 2, ...) sur les 15 questions, comme dans
  `matrice_distances.csv`. **Indice de proximité** = 100 × (1 − distance / distance maximale), la distance maximale
  étant 54 avec ce questionnaire (9 questions à 5 modalités, 6 à 4 modalités).
- **Famille du répondant** : lien complet. La distance du répondant à une famille est sa distance au parti le plus
  éloigné de cette famille ; la famille retenue est celle où cette distance est minimale.
- **Axes** : les questions sont regroupées par axe, chaque code étant ramené sur une échelle de 1 à 5, puis moyenné :
  Économie et Social (Q1-Q4), Sociétal et Culturel (Q5-Q8), Écologie (Q9), Régalien (Q10, Q11, Q12, Q15),
  International (Q13, Q14). Ce regroupement reproduit exactement `scores_normalises_axes.csv` avec votre fichier de positions (écart nul).
  Il est défini dans le dictionnaire `AXES` en tête de `app.py`, avec les libellés des pôles `gauche` / `droite`
  (à relire : ils sont de moi).
- **Contrôle de cohérence** : ouvrir l'application avec `?debug=1` ; en bas de l'onglet Méthodologie s'affiche l'écart
  maximal entre les distances recalculées à partir de `positions_partis.csv` et `matrice_distances.csv`
  (0 si le codage est cohérent avec la matrice : c'est le cas avec votre fichier, 0,00 sur les 78 paires).

## Ce qui a changé

- **Accueil** : présentation, aide à la navigation (chevron en haut à gauche), bouton « Commencer le questionnaire »
  visible sans défilement, puis légende des 13 partis (pastille d'abréviation et nom).
- **Questionnaire** : modalités descriptives A à E, une question à la fois, boutons radio, Précédente / Suivante,
  réponse obligatoire pour avancer, pas de « ne sais pas », écran de validation finale puis redirection vers Résultats.
- **Résultats** : encart vert de la famille (pastilles des partis de la famille et « tendance »), trois partis les plus
  proches, onglet « Axes par thème » et onglet « Toutes les proximités » (classement en barres horizontales, du plus
  proche au moins proche). Le radar et l'ACP sont supprimés.
- **Axes par thème** : désormais en HTML natif Streamlit (plus d'iframe). Les graphiques en iframe avaient une hauteur
  fixée par Streamlit alors que leur contenu s'agrandissait avec l'empilement des pastilles, d'où la superposition avec
  la suite de la page sur mobile. La pastille « Vous » n'affiche plus que l'icône. Sous chaque axe, un déroulant
  « Détail des scores » liste les scores de chaque parti (il remplace l'affichage au toucher d'une pastille).
- **Tendance** : sur chaque axe, si le score du répondant (ou du parti, comparé aux *autres* partis de sa famille) dépasse
  le plus haut score de la famille ou passe sous le plus bas, l'adjectif correspondant est ajouté. Les adjectifs sont
  définis par axe dans `AXES` (`tend_bas`, `tend_haut`) et modifiables.
- **Profil des partis** (ex-« Références ») : encart de famille du parti, position sur les 5 axes (inchangée), tableau
  comparatif par question dans un déroulant (colonnes : Question abrégée, nom du parti, Vous), puis consultation question
  par question.
- **Méthodologie** : indice de proximité, classement de proximité, familles (dendrogramme, lien moyen), tendance, η² par
  thème, V-tests (masqués sur mobile par une règle CSS pour les écrans de 768 px ou moins).
- **Mobile** : barre latérale repliée par défaut, mise en page centrée, boutons Précédente / Suivante côte à côte,
  remontée automatique en haut de page après validation et à chaque changement de question ou d'onglet.
- **Graphiques Plotly** (dendrogramme) : zoom, déplacement et barre d'outils désactivés, survol conservé.

## Bug des deux clics (version PC)

Cause probable : le bouton de navigation recevait un `index` recalculé à chaque exécution et la page était réécrite
dans `st.session_state` après coup, et le questionnaire dépendait d'un `st.rerun()`. Les widgets sont désormais liés
à une clé stable et tous les changements d'état passent par des callbacks (`on_change`, `on_click`).
Je n'ai pas pu reproduire le bug dans un navigateur : à confirmer sur votre version PC.

## Limites

Voir l'onglet Méthodologie. Le codage des partis reste une interprétation de leurs programmes et déclarations.
