# Objectif

Tu travailles dans le dépôt `abart67/testquelparti`, dossier `application_test/`. C'est un questionnaire de positionnement politique pour la présidentielle de 2027. Chaque question a quatre réponses, de A à D.

Tu vas reconstruire ces réponses avec une logique de **classement supervisé** :
1. on définit d'abord les quatre réponses, de façon générale, sans regarder qui défend quoi ;
2. on les fige ;
3. on y classe ensuite les partis.

Les réponses ne doivent donc jamais être taillées pour un parti. Commence par le premier exemple, Q1 Fiscalité, et par lui seul.

# Avant de commencer

- La base à jour est sur la branche `claude/youthful-sagan-lpptg4`, pas sur `main`. Récupère-la (`git fetch origin claude/youthful-sagan-lpptg4`) et pars de son contenu, sur ta propre branche de travail.
- Lis le `CLAUDE.md` à la racine. Restent valables : réponses en français simple, base avant web, inscription de chaque source trouvée dans `donnees/sources.csv`, neutralité, pas de sous-agent sans accord, modèle conseillé en bas de chaque réponse.
- **Pour ce travail, ces règles-ci remplacent celles du `CLAUDE.md`** :
  - l'échelle se définit par rapport au droit en vigueur, pas par rapport au parti le plus avancé ;
  - une réponse peut n'avoir qu'un seul parti, ou aucun : signale-le, mais ne déplace personne pour l'éviter ;
  - les classes ne viennent pas d'un calcul (Jenks, CAH, k-médoïdes), mais des définitions fixées à l'avance ;
  - la clause « position révolutionnaire » ne sert qu'à l'étape 4, jamais pour écrire les réponses.
- N'utilise pas le skill `coder-question` : son protocole est différent. Tu peux réutiliser ses scripts.
- **N'ouvre pas avant l'étape 5** les fichiers qui contiennent nos anciennes réponses ou nos anciennes notes : `donnees/questions.yaml`, `donnees/positions.csv`, `METHODOLOGIE.md`, le dossier `notice/`, et dans `donnees_alt/` tout sauf ce prompt.
- Ne modifie rien dans `donnees/`, sauf `sources.csv`. Écris ton travail dans `donnees_alt/supervise/`.

# Structure à traiter

**1. Économie** : mesure les orientations, de la plus redistributive (A) à la plus libérale (D).

- **Q1 Fiscalité**
  - Q1.1 Impôts sur la fortune, le patrimoine et l'héritage
  - Q1.2 Impôts sur les entreprises et la production
  - Q1.3 Impôt sur le revenu, y compris les revenus du capital (« flat tax » sur les dividendes, intérêts et plus-values)

Hors sujet pour Q1 : TVA, CSG, protectionnisme et taxes aux frontières.

Un indicateur = une question posée au public, avec ses quatre réponses.

# Échelle

| Réponse | Note | Sens général |
|---|---|---|
| A | −2 | Rupture avec le droit en vigueur, vers plus de redistribution |
| B | −1 | Changement mesuré vers plus de redistribution |
| C | 1 | Changement mesuré vers plus de liberté économique |
| D | 2 | Rupture avec le droit en vigueur, vers plus de liberté économique |

Il n'y a pas de 0. Pour chaque indicateur, tu diras avant tout classement si le maintien du droit actuel va en B ou en C, et pourquoi.

Deux notes par parti et par indicateur, sur cette même échelle :
- **orientation** : la direction et l'ampleur du changement voulu. C'est elle qui donne la lettre ;
- **moyens** : la force de l'outil proposé (taux, seuil, assiette, durée, suppression ou simple aménagement). Elle ne change pas la lettre.

# Étapes

Arrête-toi à la fin de chaque étape, montre le résultat et attends mon accord.

**Étape 1. Inventaire anonyme des mesures.** Pars des sources de `donnees/sources.csv` rattachées à Q1 (colonne `questions`). Écris un petit script qui extrait les passages utiles et masque les noms de partis, de candidats et de responsables. Pour chaque indicateur, donne :
- le droit en vigueur, avec le texte officiel et son lien ;
- la liste des mesures qui existent dans le débat, regroupées par type, avec taux, seuils et montants. Aucun nom, aucune mention du nombre de partis.

**Étape 2. Construction des réponses A à D.** Pour chaque indicateur :
- nomme **la dimension unique** qui est mesurée, et ce qui la fait varier ;
- écris la question (120 caractères au plus) et quatre réponses (130 caractères au plus chacune), en mots simples et neutres ;
- écris une fiche par réponse : définition, ce qui y entre, ce qui n'y entre pas, frontière avec la réponse voisine ;
- dis où va le maintien du droit actuel ;
- écris la règle à suivre quand un programme combine des mesures de sens contraire. Exemple : taxer la fortune mais alléger les héritages (Q1.1), baisser un impôt en le compensant par un autre (Q1.2), ou augmenter la « flat tax » sans toucher au barème de l'impôt sur le revenu (Q1.3). Raisonne sur l'effet d'ensemble.

Écris aussi quatre définitions générales pour Q1 dans son ensemble, de A à D.

**Étape 3. Test, puis gel.** Vérifie que :
- chaque mesure de l'inventaire entre dans une réponse et une seule ;
- les quatre réponses sont graduées sur la même dimension, avec des écarts comparables ;
- aucune réponse ne mélange deux sujets, ni l'orientation et les moyens ;
- huit programmes fictifs, dont quatre ambigus, se classent sans hésiter.

Corrige, montre-moi le résultat, puis fais un commit « réponses gelées » après mon accord. Ensuite, tu ne changes plus une réponse sans me le demander. Si je l'accepte, tu reclasses tous les partis.

**Étape 4. Classement des partis.** Ouvre maintenant `donnees/partis.csv` et classe les 13 partis, indicateur par indicateur :
- cherche d'abord dans la base : `python3 .claude/skills/coder-question/scripts/chercher_base.py <SIGLE> "<mots>"`, depuis la racine du dépôt. Le web ne sert qu'à combler un trou ;
- la source la plus récente prime. Ordre des preuves : programme publié, déclaration datée du candidat, déclaration d'un responsable, vote des élus, déduction ;
- un comparateur, un site de parti ou de candidat ou un média militant ne fonde pas seul une note, sauf si la page est le programme lui-même ;
- applique la fiche, pas l'image générale du parti ni sa place habituelle ;
- donne pour chaque case : lettre, orientation, moyens, mesure décisive, courte citation exacte, source avec son identifiant et sa date, statut (sourcée, à vérifier, imputée) et confiance ;
- aucune case vide : à défaut de source, impute une position argumentée et marque-la « imputée ».

Contrôles :
- **même réponse** : pour chaque paire de partis dans la même réponse, vérifie que leurs mesures vont dans le même sens et ont une ampleur comparable ;
- **réponses voisines** : pour chaque cas limite, donne l'argument pour chacune des deux réponses, puis tranche ;
- **second passage** : reclasse les 13 partis dans un autre ordre, sans regarder ton premier résultat, et signale les écarts.

**Étape 5. Synthèse et comparaison.**
- Score d'un parti pour Q1 = moyenne de ses notes d'orientation et de moyens sur les trois indicateurs.
- Réponse générale, avec des seuils fixes : A jusqu'à −1,5 ; B de −1,5 à 0 ; C de 0 à 1,5 ; D à partir de 1,5. Un score de 0 exactement m'est soumis.
- Affiche un tableau : partis en lignes, lettres et notes par indicateur, score, réponse générale, points fragiles.
- Ouvre alors `donnees/positions.csv` et compare avec les lettres actuelles de Q1. Explique chaque différence, sans changer ton classement pour t'en rapprocher.

# Ce que j'attends

Des réponses courtes, des tableaux lisibles, les doutes signalés clairement. Commence par l'étape 1 et arrête-toi à la fin.

# Pour la suite, à ne pas traiter maintenant

Même méthode, thème par thème, avec mon accord. Les axes marqués (?) sont à valider avec moi avant l'étape 1.

- **1. Économie**, du plus redistributif au plus libéral
  - Q2 Retraite : âge et durée ; financement ; calcul et ajustements
  - Q3 Intervention de l'État : transports ; banques et épargne ; entreprises publiques ; gestion des services
  - Q4 Travail : temps de travail ; contrats et licenciement ; négociation salariale ; assurance chômage
- **2. Sociétal et culturel**, de l'ouverture et de l'égalité des droits à la préservation de la tradition (?)
  - Q5 Immigration : entrée et séjour ; nationalité ; égalité des droits ; intégration et laïcité
  - Q6 Culture : héritage et identité ; budget ; œuvres à thèmes critiques ; langue
  - Q7 Famille et bioéthique : bioéthique ; état civil et droits LGBTQI+ ; femmes, IVG et violences ; égalité et famille
  - Q8 Médias : audiovisuel public ; concentration ; aides à la presse ; régulation
- **3. Écologie**, de la transition planifiée et contraignante à la transition laissée au marché (?)
  - Q9 Mix énergétique : nucléaire ; renouvelables ; sobriété ; énergies fossiles
  - Q10 Rôle de l'État : planification ; normes ; modes de vie ; climat et pouvoir d'achat ; qui paie
- **4. Régalien**, de la prévention et des contre-pouvoirs à l'autorité et à la sanction (?)
  - Q11 Prisons et sanctions : réponse pénale ; sévérité ; exécution ; prison ; mineurs
  - Q12 Sécurité : doctrine et moyens ; force et armement ; surveillance
  - Q13 Exécutif et justice : procureurs ; juges constitutionnels et européens ; statut des juges ; pouvoirs d'exception
  - Q16 Éducation : autorité ; sélection ; mixité et privé ; contenus
- **5. International**, de la souveraineté nationale à l'intégration internationale (?)
  - Q14 Défense : OTAN ; défense européenne ; budget de l'armée ; Ukraine
  - Q15 Union européenne : traités ; primauté du droit ; décisions ; budget
  - Q17 Commerce : accords en vigueur ; nouveaux accords ; barrières ; principe

Modèle conseillé : Opus, effort élevé
