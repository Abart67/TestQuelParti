# Consignes pour Claude — Cartographie politique

Application Streamlit de positionnement politique. **Les données sont séparées du code** :
toute modification du questionnaire, des positions des partis ou des paramètres de calcul se
fait dans `donnees/`, jamais dans `app.py`.

## Carte des fichiers

| Fichier | Contenu | Qui le modifie |
|---|---|---|
| `donnees/questions.yaml` | Thèmes, 17 questions, 67 sous-indicateurs (mesure, quatre positions), précisions : questionnaire validé, à ne pas reformuler | Édition directe |
| `donnees/partis.csv` | Sigle, nom, couleur, leader de référence, ordre d'affichage | Édition directe |
| `donnees/positions.csv` | Une ligne par (sous-indicateur, parti) : modalité, orientation, moyens, confiance, justification, sources | Édition directe |
| `donnees/sources.csv` | Références citées (id, type, titre, auteur ou média, date, url, questions, partis) | Édition directe |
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
1. présenter les indicateurs (indicateur principal, indicateurs thématiques, sens des pôles et
   leviers de la note d'objectif, cadre de référence daté) et **demander leur confirmation** avant tout codage ;
2. **renvoyer un tableau des positions codées** des 13 partis : M / O pour chaque indicateur
   (« — » si les sources ne disent rien), M̄, Ō, S, modalité retenue, confiance, cas limites.

**Changer la position d'un parti** (« passe LR en C sur Q8 ») : modifier la ligne
`(sous-indicateur, parti)` de `positions.csv` ; mettre à jour **en même temps** `orientation` et `moyens`
(−2, −1, 1 ou 2), `justification` (fait daté, sans jugement), `sources` (ids séparés par `;`) et
`confiance` : `solide` (source directe de 2025 ou 2026), `faible` (déduite, plus ancienne ou
indirecte), `non classé` (modalité vide).
Modalité vide = parti non classé : le sous-indicateur est ignoré pour lui.

**Ajouter une source** : nouvelle ligne dans `sources.csv` avec un id unique (`P..` presse,
`R..` comparateur, `L..` littérature, `M..` programme), en remplissant `questions` (ex. « Q6 ; Q7 »)
et `partis` (sigles, ex. « NE ; LR »), puis la citer dans `positions.csv`. Écrire avec le module
`csv` (titres avec virgules entre guillemets).
Ordre de préférence : programme 2026-2027 > déclaration datée du dirigeant > vote du groupe >
position passée.

**Reformuler une question ou une modalité** : `questions.yaml`. Contraintes : question
≤ 120 caractères, libellé ≤ 150 caractères, une seule idée par modalité, vocabulaire courant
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

## Règle générale de classement des modalités (ancienne méthode)

**Dépassée** depuis le questionnaire validé du 28 décembre 2026 : la méthode en vigueur est dans
`../CLAUDE.md`, « État du projet ». Le texte ci-dessous est conservé pour l'historique, sauf les
sections « Sources » et « Règles de neutralité », toujours valables.

Valable pour toutes les questions, avec **4 modalités graduées** (A et D sont les pôles de l'axe
du thème). Les noms des groupes servent au codage et ne s'affichent pas dans l'application.

| Modalité | Groupe | Logique |
|---|---|---|
| A | Rupture à gauche | Basculement complet du cadre vers le pôle A |
| B | Réforme progressiste | Rééquilibrage institutionnel ou conventionnel vers le pôle A, dans le cadre |
| C | Statu quo conservateur | Conservation du cadre actuel, avec des inflexions limitées dans un sens ou dans l'autre |
| D | Rupture à droite | Changement structurel du cadre vers le pôle D |

### Échelle de la version alternative

Tout nouveau codage utilise l'échelle **−2, −1, 1, 2**, identique aux quatre réponses montrées au
répondant (A = −2, B = −1, C = 1, D = 2), pour la position et pour les moyens : définitions dans
`METHODOLOGIE.md` § 1.4, notes dans `donnees_alt/notes_echelle.csv` (`scripts_alt/coder_echelle.py`).
Le mécanisme ci-dessous (M, O, S, seuils) ne vaut que pour l'application actuelle.

### Mécanisme (une question à la fois)

1. **Indicateurs thématiques** : 3 à 5 domaines de la question, présentés à l'utilisateur et
   confirmés avant tout codage (voir « Travailler sur une question »).
2. **Cadre de référence** : droit en vigueur à la date du codage (Légifrance), établi par les
   textes, jamais par un parti. C'est le **0** de l'échelle d'objectif.
3. **Deux notes par parti et par indicateur** :
   - **Méthode M (0 à 3)**, radicalité institutionnelle de l'outil : 0 aucun changement
     législatif ; 1 ajustement ciblé ; 2 refonte législative large ; 3 rupture
     constitutionnelle, abrogation totale ou interdiction directe.
   - **Objectif O (−3 à +3)**, direction et ampleur du basculement voulu sur l'axe de la question
     (+ vers le pôle A, − vers le pôle D ; Q4 : + pouvoir du travailleur, − pouvoir de
     l'employeur). Paliers : ±1 ajustement paramétrique (un curseur bouge, l'architecture reste) ;
     ±2 rééquilibrage structurel (les règles du jeu changent sans supprimer le camp adverse) ;
     ±3 basculement de paradigme (un mécanisme central est supprimé). Le 0 est absolu (droit en
     vigueur) ; le ±3 est **relatif** : calibré sur les propositions les plus radicales
     effectivement défendues par les partis en présence.
   - **O mesure la radicalité des représentations idéologiques et des valeurs** ; M mesure
     l'outil. Les déclarations et prises de position des responsables (discours, tribunes,
     réseaux sociaux) renseignent et précisent O même sans mesure : une déclaration sans
     proposition donne 0 / ±1. Un programme publié prime sur une déclaration contraire.
   - Chaque question précise ce que mesurent les pôles et les leviers concrets de O (Q4 : coût de
     sortie de l'emploi, niveau de fixation de la norme, contrôle des décisions économiques et de
     la rupture).
4. **Moyennes** M̄ et Ō sur les indicateurs renseignés (« — » : les sources ne disent rien,
   indicateur ignoré pour ce parti). **Pondération** : chaque indicateur a un poids (1 par défaut,
   fixé par l'utilisateur question par question, par exemple 1 ; 1 ; 0,75) ; M̄ et Ō sont alors
   des moyennes pondérées, Σ(poids × note) / Σ(poids des indicateurs renseignés). Les poids
   valent pour tous les partis d'une question et sont inscrits dans son exemple de
   `METHODOLOGIE.md`.
5. **Note globale S = (Ō + ajustement) × (1 + M̄ / 3)**, de −6 à +6 : l'objectif donne la direction
   et l'ampleur, la méthode l'amplifie (jusqu'à doubler pour des outils de rupture). Un objectif nul donne
   S = 0 (statu quo) quel que soit l'outil.
   **Ajustement d'arbitrage** (indicateur générique de chaque question, hors des moyennes) : de −1 à
   +1, **0 par défaut**, ajouté à Ō sur décision explicite de l'utilisateur ; tout ajustement non
   nul est justifié dans `positions.csv` (« Ajustement : −0,5 (motif) »).
   **Clause « position révolutionnaire »** (indicateur binaire R, hors des moyennes) : R = 1 pour
   un parti qui subordonne la mesure au renversement du système économique (à ce jour LO), 0 pour
   les autres. Son score est porté au maximum des autres partis du côté du pôle gauche, **sans
   jamais le dépasser** ; à égalité, il est classé le plus à gauche. Application question par
   question, sur décision de l'utilisateur ; `rev` dans le fichier de notes de `calcul.py`
   (`pole_gauche: D` si le pôle gauche est D). Voir `METHODOLOGIE.md` § 1.4.
6. **Affectation en deux niveaux (le second s'ajoute au premier, il ne le remplace pas)** :
   - **Niveau 1, absolu : seuils fixes sur S**, identiques pour toutes les questions
     (calibrés sur Q4, décembre 2026) : A si S ≥ +4 ; B si +1,5 ≤ S < +4 ; C si −2,25 < S < +1,5 ;
     D si S ≤ −2,25. Un parti garde sa modalité quand les autres partis bougent.
   - **Niveau 2, relatif : aucune modalité vide.** Si le niveau 1 laisse une modalité sans parti,
     on prend la modalité voisine qui compte le plus de partis, on la coupe à son plus grand
     écart de S entre partis voisins, et le groupe situé du côté de la modalité vide y passe. Le
     classement par S reste respecté (jamais un parti de S plus élevé dans une modalité plus à
     droite) et la modalité C garde le parti le plus proche de S = 0. Tout parti déplacé par le
     niveau 2 est un cas limite relatif, signalé à l'utilisateur avec une confiance au plus
     « moyenne ».
   - **Pas de singleton** : aucune modalité ne garde un seul parti. Chercher les partis les plus
     proches (médoïde, distance sur les notes M/O pondérées), comparer plusieurs algorithmes de
     classification (Jenks sur S, hiérarchique, k-médoïdes avec au moins deux partis par groupe)
     et **toujours soumettre les découpages possibles à l'utilisateur**. Voir
     `METHODOLOGIE.md` § 1.4.
   - **Classification à chaque classement** : même sans singleton, proposer en plus des seuils
     les découpages de Jenks sur S, hiérarchique (Ward, moyen, complet) et k-médoïdes sur les
     vecteurs M/O pondérés, avec un test de sensibilité aux poids ; l'utilisateur choisit.
7. **Stabilité** :
   - cas limite : parti à moins de 0,25 d'un seuil du niveau 1, ou déplacé par le niveau 2 ;
     confiance au plus « moyenne », à signaler ;
   - un parti ne change de modalité que sur une nouvelle source ;
   - une seule lettre par parti : pas de position intermédiaire.

Repères indicatifs (Q4, décembre 2026) : A pour Ō = +3 et M̄ de 2,25 à 3 ; B pour Ō de +1,5 à +2
et M̄ de 1,25 à 2 ; C pour Ō de −1,25 à +0,5 et M̄ de 0 à 0,75 ; D pour Ō de −2 à −2,5 et M̄ de
1,5 à 2.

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
- **Exclus du consensus** : organes de presse liés à un parti et sites de candidats (faits sur
  le parti lui-même seulement).
- **Presse du groupe Bolloré** (CNews, Europe 1, JDD, Paris Match, Capital, titres de Prisma
  Media), sanctionnée par le régulateur ou dont l'ingérence de l'actionnaire est documentée :
  retenue pour les **faits vérifiables** qu'elle rapporte (citation datée entre guillemets d'un
  responsable, entretien, vote, chiffre officiel, événement établi), comme une source de
  niveau 2 ; **jamais** pour ses qualifications, analyses, éditoriaux ou titres. Pour un même
  fait, leur préférer une source équivalente hors du groupe quand elle existe.

## Règles de neutralité

- **Neutralité axiologique** : aucun jugement de valeur dans les questions, les positions et les
  explications. Un terme connoté (positif ou négatif) n'est pas exclu dans l'absolu, mais il ne
  doit pas créer de déséquilibre : une position ne paraît jamais plus avantageuse que l'autre.
  Contrôler que les verbes sont du même type, qu'une raison est donnée des deux côtés ou d'aucun,
  et que les arguments se répondent et sont attribués à leurs partisans.
  Écrire « minorités de genre » plutôt que « personnes non binaires ».
- Décrire les positions par des faits datés et sourcés, sans qualificatif évaluatif.
- Ne pas modifier une position sans source ; si l'utilisateur en donne une, l'ajouter à
  `sources.csv`.
- **Toute nouvelle source met à jour le classement** : chaque source apportée par
  l'utilisateur ou trouvée lors d'une recherche est intégrée systématiquement, et le codage
  des partis concernés est revu en conséquence (modalité, justification, confiance dans
  `positions.csv`, ou tableau de classement d'une question en cours de conception).
- Les règles sur les sources (base cumulative, sources trouvées, références sans lien) sont des
  **instructions globales** : voir `../CLAUDE.md` à la racine du dépôt.
- Signaler toute modification qui avantage ou désavantage systématiquement un camp (par
  exemple un poids changé sur un seul thème).

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```
L'application recharge automatiquement les données quand un fichier de `donnees/` change.
