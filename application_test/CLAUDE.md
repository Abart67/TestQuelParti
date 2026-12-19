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

**Travailler sur une question** (révision, recodage, nouvelle question), à chaque fois :
1. présenter les indicateurs (indicateur principal, sous-indicateurs regroupés, sous-indicateur
   qui fixe le côté, cadre de référence daté) et **demander leur confirmation** avant tout codage ;
2. **renvoyer un tableau des positions codées** des 13 partis : code A à D par sous-indicateur
   (« — » si les sources ne disent rien), M, O, R, modalité retenue, confiance, cas limites.

**Changer la position d'un parti** (« passe LR en C sur Q8 ») : modifier la ligne
`(parti, question)` de `positions.csv` ; mettre à jour **en même temps** `justification`
(fait daté, sans jugement), `sources` (ids séparés par `;`) et `confiance` :
- `haute` : position explicite et datée de 2025-2026 ;
- `moyenne` : position plus ancienne, indirecte ou déduite d'un vote de groupe ;
- `faible` : position inférée de la ligne du parti, sans déclaration précise.
Modalité vide = parti sans position : la question est ignorée pour lui.
Pas de position intermédiaire pour un nouveau codage (une seule lettre, voir la règle générale de
classement) ; les `B/C` existants sont supprimés lors de la revue de leur question.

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
sur les buts** : deux partis qui visent le même objectif sont départagés par la façon d'y
parvenir. Les noms des groupes servent au codage et ne s'affichent pas dans l'application.

| Modalité | Groupe | Rapport au cadre actuel |
|---|---|---|
| A | Rupture à gauche | Changer le cadre actuel |
| B | Statu quo progressiste | Agir au sein du cadre actuel pour le réformer, recherche de compromis |
| C | Statu quo conservateur | Agir au sein du cadre actuel pour le réformer, recherche de compromis |
| D | Rupture à droite | Changer le cadre actuel |

B et C ont la même méthode et ne diffèrent que par l'orientation (gauche pour B, droite pour C).

### Mécanisme (une question à la fois)

1. **Cadre de référence** : règles, institutions et traités en vigueur à la date du codage
   (Légifrance), décrits dans la justification de la question. Il est établi par les textes,
   jamais par un parti.
2. **Côté** : sens de l'objectif par rapport au cadre (vers le pôle A = gauche, vers le pôle
   D = droite). Si la question a un sous-indicateur principal (Q4 : hausse ou baisse des
   cotisations), il décide ; sinon, la majorité des mesures du parti.
3. **Méthode M (absolue, 0 à 3)** : 0 maintenir ; 1 ajuster des paramètres (taux, seuils,
   durées, exonérations) ; 2 réformer une institution en gardant sa structure, abroger une
   réforme récente, ou passer par la négociation et le compromis ; 3 changer le cadre
   (interdiction générale, création ou suppression d'un système, hiérarchie des normes
   changée, révision de la Constitution, sortie ou dérogation à un traité).
   Un parti a plusieurs mesures : **M = médiane** de ses mesures sur la question ; en cas
   d'égalité entre deux crans, la mesure du sous-indicateur principal départage.
4. **Objectif O (relatif, 0 à 3, de chaque côté)** : 0 = le cadre actuel ; 3 = l'objectif le plus
   éloigné du cadre parmi les partis de ce côté ; 1 et 2 = tiers de l'intervalle.
5. **Note R = 2 × M + O** (0 à 9). Les moyens comptent double.
6. **Coupure rupture / statu quo, de chaque côté** : au plus grand écart de R entre deux partis
   voisins, si la coupure tombe entre 5 et 8 ; sans écart net dans cette bande, coupure à 7
   (R ≥ 7 = rupture). Égalité de deux écarts : la coupure la plus proche de 7. Deux partis à
   égalité de R restent dans le même groupe.
7. **Contrôle de structure** : chacune des 4 modalités compte au moins un parti. Si un côté
   compte moins de deux partis, la ligne B/C passe à la médiane des 13 partis au lieu du cadre ;
   le signaler dans la justification.
8. **Stabilité** :
   - un parti change de groupe seulement si son R franchit la coupure d'au moins un point, ou
     sur une nouvelle source ;
   - R à un point de la coupure = cas limite, confiance au plus « moyenne », à signaler à
     l'utilisateur ;
   - une seule lettre par parti : pas de position intermédiaire.

### Sources

- **Notes M et O** : sources habituelles (programmes, déclarations datées, comparateurs,
  presse), dans l'ordre de préférence de la section « Ajouter une source ».
- **Correction par le consensus, à la marge** : seulement si un parti décrit sa mesure ou le
  cadre de façon nettement contraire à la réalité objective (exemple fictif : présenter la
  sortie des 35 heures comme un simple ajustement). Déclenchement : écart d'au moins deux crans
  sur M ou O entre l'auto-description et au moins deux sources de niveau 1 ou 2, indépendantes,
  d'orientations différentes et convergentes. Effet : la note s'aligne sur ce consensus,
  la justification le signale, confiance « moyenne ». Un écart d'un cran ne déclenche rien.
- **Niveaux** : 1 = recherche et expertise publique (CHES, Manifesto Project, Cevipof, articles
  universitaires, COR, Cour des comptes, OFCE, IPP, Conseil d'État, Conseil constitutionnel,
  constitutionnalistes) ; 2 = presse de référence et vérification des faits, d'orientations
  différentes (AFP, Le Monde, Le Figaro, Les Échos, Libération, La Croix, L'Opinion, franceinfo,
  Public Sénat, LCP…) ; 3 = comparateurs (faits seulement) ; 4 = partis et programmes (faits
  sur le parti lui-même).
- **Exclus du consensus** : médias sanctionnés par le régulateur pour manquement au pluralisme
  ou dont l'ingérence de l'actionnaire est documentée, quelle que soit leur orientation (à ce
  jour : groupe Bolloré, dont CNews, Europe 1, JDD, Paris Match, titres de Prisma Media comme
  Capital), et organes de presse liés à un parti. Pour les faits, leur préférer une source
  équivalente quand elle existe.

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
