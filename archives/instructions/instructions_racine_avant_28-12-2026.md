# Instructions globales (tout le dépôt, toutes les sessions)

Ces règles valent pour tout travail dans ce dépôt, quelle que soit la question ou le fichier
traité. Les consignes propres à l'application sont dans `application_test/CLAUDE.md`.
`application_test/donnees/sources.csv` tient lieu de mémoire entre les sessions : il est
consulté avant toute recherche.

## État du projet (à lire en premier, 28 décembre 2026)

- **Un seul questionnaire fait foi** : « Idéaux-types politiques 2027 », validé par l'utilisateur
  (17 questions, 67 sous-indicateurs). **Le répondant prend une position par sous-indicateur**, parmi
  quatre (A à D) : les positions idéal-typiques sont les réponses, les « précisions » les expliquent.
  Il est dans `application_test/donnees/questions.yaml` ; les notes des 13 partis, sous-indicateur par
  sous-indicateur, sont dans `donnees/positions.csv` (lettre, orientation, moyens, confiance). Ne reformuler ni les questions ni les réponses. L'ancien questionnaire est
  supprimé ; `donnees_alt/`, `scripts_alt/` et `notice/` sont des travaux antérieurs, sans autorité.
- **Calcul** : par sous-indicateur, note = 0,75 × orientation + 0,25 × moyens, avec A = −2, B = −1,
  C = 1, D = 2. L'orientation seule donne la lettre. L'application compare le répondant et les partis sur les
  67 sous-indicateurs ; chaque question pèse autant dans son thème. Résumé par question, hors
  application : lettre d'après la moyenne des orientations : A jusqu'à −1,5 ; B jusqu'à 0 ; C
  jusqu'à 1,5 ; D à partir de 1,5 ; une moyenne nulle s'écrit B/C. L'ancien calcul M, O, S ne
  s'applique plus.
- **Moyens** : ±2 pour un outil de rupture (interdire, supprimer, nationaliser, changer la
  Constitution, seuil très élevé) ; ±1 pour un outil mesuré (seuil, incitation, vote, règle maintenue).
- **Confiance d'un sous-indicateur** : « Solide » = source directe de 2025 ou 2026 ; « Faible » =
  déduite, plus ancienne ou indirecte. Par question ou par parti : haute à partir de 70 % de solides,
  moyenne de 50 à 69 %, faible en dessous.
- **Affichage** : sur téléphone, chaque écran du questionnaire tient sans défilement ; ni lettre ni
  ordre A à D visibles.
- **International** (Q14, Q15, Q17) : de A à D, on va du retrait à l'intégration, pas de la gauche à
  la droite.
- **Clause révolutionnaire (28 décembre 2026)** : 18 cases vides de LO alignées sur la plus à gauche des
  positions de LFI et du PCF (Faible) ; écologie exclue : LO reste non classée sur Q9.1, Q9.2 et Q9.4.
- **Arbitrages de l'utilisateur** : RN en D sur la doctrine de police (Q12, Faible) ; RN en D sur
  l'éducation à la sexualité (Q16) et en A sur les nouveaux accords commerciaux (Q17) ;
  sur les procureurs (Q13.1, Faible), DLF en D et NE en C.
- **En discussion, pas encore adopté** : arbre de décision par questions binaires (essai sur Q12),
  règles de preuve associées, relèvements de confiance du PCF.
- **À reprendre** : 41 liens morts, 30 adresses en double.
- En cas de contradiction avec une règle plus bas (échelle, classification, M et O), cette section
  prime.

## Règles permanentes

- **Base de sources cumulative** : toute source donnée par l'utilisateur est ajoutée à
  `sources.csv`, même si elle ne sert pas tout de suite, pour constituer une base de
  connaissance réutilisable. Si seule l'adresse du site est donnée, l'inscrire avec la mention
  « (page exacte à préciser) » dans le titre, à remplacer par le lien exact dès qu'il est connu.
  Les sources exclues du consensus (organes de parti, sites liés à un candidat) sont aussi
  inscrites, mais ne fondent pas seules une note. La presse du groupe Bolloré est inscrite et
  retenue pour les faits vérifiables qu'elle rapporte (déclarations datées citées, votes, chiffres
  officiels, événements établis), jamais pour ses qualifications, analyses ou éditoriaux.
- **Sources collées au fil de l'eau** : chaque lien donné par l'utilisateur est inscrit, même sans
  rapport avec le dernier message. Claude le lit (ou lit ce qui en est accessible) et vérifie à
  chaque fois s'il modifie une note, une modalité, un cadre de référence ou une question déjà
  codée ; il le signale, et propose la mise à jour.
- **Sources trouvées par Claude** : toute source pertinente trouvée lors d'une recherche (web,
  comparateurs, documents officiels) est inscrite définitivement dans `sources.csv` dans le même
  tour, sans attendre l'écriture de la question, puis commitée et poussée sur la branche de
  travail. Les résultats sans rapport avec le sujet sont écartés.
- **Références sans lien** : quand l'utilisateur cite un texte sans lien (article de code, loi,
  décret, arrêté, convention, décision du Conseil constitutionnel ou du Conseil d'État), Claude
  cherche le texte officiel, de préférence sur Légifrance (version consolidée en vigueur), et
  l'inscrit dans `sources.csv` (type `document`) avec son lien exact. Si le texte cité est
  inexact ou dépassé, Claude le signale avec la référence correcte.
- **Déclarations élargies et positions imputées** : les déclarations des membres d'un parti
  (élus, porte-parole, responsables) comptent comme sources, pas seulement celles du candidat,
  y compris leurs prises de parole sur les réseaux sociaux (X, Facebook, Instagram, YouTube,
  TikTok…), inscrites dans `sources.csv` avec le lien exact du message et sa date. Les réseaux
  sociaux sont une source prioritaire pour relever les prises de position et fonder une
  imputation : les consulter (directement ou via la presse qui les cite) pour chaque parti dont
  la position manque ;
  un programme publié prime sur une déclaration contraire. Quand rien n'est publié, une note
  peut être imputée par déduction logique ou par corrélation vraisemblable avec les autres
  positions sourcées du parti. Elle est justifiée par écrit, marquée « imputée », et la
  confiance du parti sur la question est au plus « moyenne » (« faible » si plus de la moitié
  des indicateurs sont imputés). Une imputation cède dès qu'une source directe la contredit.
  Détail dans `application_test/METHODOLOGIE.md` § 1.4.

- **Toujours une position** : chaque parti reçoit une modalité, par ordre de priorité : programme
  sourcé, puis prises de position publiques, sinon imputation argumentée (vote du groupe
  parlementaire, déduction, corrélation), avec un niveau de confiance. Les scrutins publics
  (open data de l'Assemblée et du Sénat, CLAIR.vote) servent à imputer quand les sources manquent.
- **Aucun trou** : une case vide n'est jamais laissée ni rapportée comme « sans position ». Dans
  l'ordre : relancer une recherche dans toute la base (`sources.csv`, tous thèmes, et relire les
  pages inscrites), puis chercher sur le web (programmes, déclarations, votes), enfin, en dernier
  recours, imputer une position probable, argumentée et marquée « imputée ».
- **Pas de singleton** : aucune modalité ne garde un seul parti ; chercher le médoïde, comparer
  des algorithmes de classification et soumettre les alternatives à l'utilisateur
  (`application_test/METHODOLOGIE.md` § 1.4).
- **Clause « position révolutionnaire »** : pour chaque question, proposer un indicateur binaire
  R (1 pour LO quand ses sources subordonnent la mesure au renversement du capitalisme, 0 pour les
  autres partis). Le score de LO est alors porté au maximum de gauche des autres partis, sans le
  dépasser, et LO est classée la plus à gauche à égalité. Application sur décision de
  l'utilisateur, question par question (`application_test/METHODOLOGIE.md` § 1.4).
  Version 3 : décidée pour tout l'axe économique (Q1 à Q4), l'immigration (Q5), les écarts de salaire
  entre femmes et hommes (Q7) et les médias (Q8).
- **Classification à chaque classement** : pour chaque question, proposer en plus des seuils les
  découpages de Jenks sur S, de la classification hiérarchique et des k-médoïdes, avec un test de
  sensibilité aux poids ; l'utilisateur choisit.
- **Reclasser quand une position bouge** : pour chaque sous-thème, dès que le code d'un parti change
  (nouvelle source, imputation levée, arbitrage), refaire la classification selon les règles
  (4 classes au plus, pas de singleton, variance intra-classe minimale, comparaison avec les
  k-médoïdes et la classification hiérarchique, stabilité), puis afficher le classement des
  13 partis à côté de l'actuel (`positions.csv`), en signalant les partis qui changent de classe et
  les cas fragiles. Version 3 : `application_test/scripts_alt/classer_sous_themes.py`. Ce
  classement est descriptif : il ne modifie pas `positions.csv` sans accord.
- **Échelle de notation −2, −1, 1, 2 (version alternative)** : c'est celle des quatre réponses montrées
  au répondant (A = −2, B = −1, C = 1, D = 2). −2 : rupture à gauche avec le cadre actuel, ou position
  la plus à gauche ; −1 : statu quo progressiste, ou changement modéré s'il existe une position plus à
  gauche ; 1 : statu quo conservateur, ou changement modéré s'il existe une position plus à droite ;
  2 : rupture à droite, ou position la plus à droite. Pas de 0. Les **moyens** (l'outil proposé) sont
  notés sur la même échelle, sans changer la réponse attribuée. L'ancienne notation M (0 à 3) / O (−3 à
  +3) ne sert plus qu'à l'application actuelle (`application_test/METHODOLOGIE.md` § 1.4).
- **Coder le maintien d'une règle (version 3)** : une mesure n'est ni progressiste ni conservatrice en
  soi ; le signe dépend de ce à quoi le parti s'oppose. Le texte de la mesure prime (maintien écrit en A
  ou en B). Sinon, et pour choisir ce côté à la rédaction, s'arrêter à la première question qui
  tranche : (1) qui veut changer la règle aujourd'hui : seulement le camp B, maintien côté A (−) ;
  seulement le camp A, maintien côté B (+) ; (2) les deux : côté vers lequel le parti l'ajusterait, ou
  opposé du changement qu'il refuse le plus ; (3) son vote sur la règle (« imputée » s'il est
  indirect) ; (4) sinon, réécrire la mesure. Un maintien vaut ±1, ou ±2 si aucun
  parti ne va plus loin de ce côté. **Toujours prendre l'état actuel du débat** : s'il s'est déplacé, relire les
  déclarations anciennes dans ce cadre ; seules, elles donnent un code « à vérifier ». Ne jamais
  déduire le signe du profil général du parti. Écrire « côté A » ou « côté B », pas « progressiste »
  ou « conservateur ».
- **Ordre des preuves pour imputer** : programme publié, déclaration datée du candidat, déclaration
  d'un responsable, votes des élus (Assemblée, Sénat, Parlement européen via HowTheyVote.eu),
  déduction, corrélation ; une source hors consensus ne fonde jamais seule une note
  (`application_test/METHODOLOGIE.md` § 1.4).
- **Règle stricte pour changer une lettre** : ne proposer un changement de lettre que si une source de
  2025 ou 2026 correspond clairement au texte d'une autre modalité. Les autres cas (mesure à cheval sur
  deux modalités, preuve plus ancienne, vote seul) sont seulement signalés et la lettre en place est
  gardée. Dans tous les cas, l'utilisateur arbitre.
- **Impact des nouvelles sources** : à chaque source ajoutée, signaler brièvement les autres
  questions touchées (« impact sur Q5, Q15 ») et le changement de note éventuel.
- **Choix du modèle** : avant chaque étape ou tâche, proposer le modèle et l'effort adaptés, avec
  la commande à taper (`/model`) : Opus, effort élevé, pour la conception, le codage M/O,
  l'arbitrage des sources et les simulations ; Sonnet, effort moyen, pour l'extraction mécanique,
  l'inscription de sources, la mise en forme et l'écriture de fichiers selon un gabarit validé ;
  Haiku, effort faible, pour les vérifications simples et les relectures de format.
- **Modèle conseillé en bas de chaque retour** : sans exception, chaque réponse à l'utilisateur se
  termine par une ligne qui donne le modèle et l'effort préférables pour la suite, sans autre
  explication. Exemple : « Modèle conseillé : Opus, effort élevé ».
- **Choix de l'outil** : avant de lancer une tâche, et en même temps que le choix du modèle,
  évaluer si l'autre outil serait nettement plus efficace, et le signaler avant de commencer.
  - *Claude Code* (accès au dépôt) : lire ou modifier les fichiers, chercher dans `sources.csv`,
    coder les 13 partis, lancer scripts et simulations, générer l'odt, tester l'application,
    commiter et pousser.
  - *Claude en conversation* (claude.ai, sans accès au dépôt) : discuter la méthode ou une idée,
    reformuler des questions et des libellés, relire un texte ou un document joint, comparer des
    options avant toute écriture.
  - Ne proposer un changement que si le gain est réel (qualité, temps ou coût), en comptant le
    contexte à retransmettre ; sinon continuer sans le mentionner.
  - Si le changement vaut la peine : dire pourquoi en une phrase, puis fournir un prompt prêt à
    coller, qui se suffit à lui-même (contexte et décisions déjà prises, objectif, fichiers ou
    extraits utiles, règles à respecter, ce qu'il ne faut pas modifier, résultat attendu, modèle et
    effort conseillés). Attendre ensuite la décision de l'utilisateur.

## Méthode de recherche et de synthèse (instruction globale)

1. **Partir de la base** : filtrer `sources.csv` sur les colonnes `questions` et `partis`, dresser
   la matrice parti × indicateur et repérer les cases vides. Ne chercher que ces trous.
   Les sources rattachées à la question sont prioritaires pour décider d'un code et suffisent
   normalement : les relire toutes, page complète, avant d'imputer ou de chercher ailleurs.
  **Verrou avant le web** : aucune recherche web sur la position d'un parti sans avoir d'abord lancé
  `chercher_base.py <PARTI> "<mots>"` (texte complet de toutes ses sources, tous thèmes), ouvert
  autrement les sources illisibles utiles, et indiqué à l'utilisateur ce que la base donne.
2. **Une recherche par parti** (programme, déclarations des responsables, réseaux sociaux) plutôt
   qu'une par indicateur ; lire les pages elles-mêmes (le réseau de l'environnement est ouvert)
   plutôt que les résumés du moteur de recherche. Textes officiels sur Légifrance, Sénat, Assemblée.
3. **Fiches externes** (Gemini, etc.) : ne retenir une affirmation qu'avec un lien vérifiable ;
   sans lien, la signaler comme non sourcée.
4. **Messages des réseaux sociaux** fournis par l'utilisateur (liens ou captures) : les inscrire
   avec leur date et coder dessus.
   Accès vérifiés le 26/12/2026 : message X avec son lien (`https://publish.twitter.com/oembed?url=<lien>`,
   texte long coupé) ; légende d'une publication Instagram avec son lien ; canaux Telegram publics, avec
   recherche par mot (`https://t.me/s/<canal>?q=<mot>`). Les profils X et Instagram et le contenu des
   vidéos YouTube ne se lisent pas de façon fiable : demander le lien, la capture ou la transcription.
5. **Synthèse** : suivre le gabarit de `application_test/METHODOLOGIE.md` § 1.4 (cadre, tableau,
   écarts, points à trancher).
6. **Sous-agents** (recherches parallèles par parti) : seulement après accord explicite de
   l'utilisateur, demandé à chaque fois. Les 13 agents `.claude/agents/sources-<sigle>.md`
   cherchent et proposent sans modifier de fichier ; Claude inscrit leurs sources et arbitre.

Le skill `coder-question` (`.claude/skills/coder-question/`) applique ce déroulé, avec quatre
scripts : `couverture.py` (sources par parti pour une question), `chercher_base.py` (recherche de mots
dans le texte complet des sources d'un parti), `calcul.py` (M̄, Ō, S,
modalités de niveau 1 et 2, cas limites, plafond de confiance) et `ajouter_sources.py`
(ajout sans doublon dans `sources.csv`).
