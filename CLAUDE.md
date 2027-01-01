# Instructions globales (tout le dépôt, toutes les conversations)

Lues par chaque conversation et par chaque fil du projet. Les consignes propres aux fichiers de
l'application sont dans `application_test/CLAUDE.md` : **les lire avant de toucher à `application_test/`**.
`application_test/donnees/sources.csv` tient lieu de mémoire : il est consulté avant toute recherche.
**Ne jamais se référer à `archives/`** (méthodes et questionnaires dépassés).

## État du projet (à lire en premier, 28 décembre 2026)

- **Un seul questionnaire fait foi** : « Idéaux-types politiques 2027 », validé par l'utilisateur, 13 partis.
  Trois niveaux : **5 thèmes > 17 sujets (S1 à S17) > 67 questions (S1.1 à S17.4)**. Le répondant prend **une position par
  question**, parmi quatre (A à D).
  Les « précisions » expliquent les réponses. Ne reformuler ni les questions ni les réponses.
- **Noms des trois niveaux** (30 décembre 2026, demandé par l'utilisateur) : les « questions » d'avant sont devenues des
  « sujets » (Q1 → S1), les « sous-indicateurs » des « questions » (Q1.1 → S1.1), et les « axes » des « thèmes ». Les numéros n'ont pas
  changé : un ancien code Q11.1 (messages, pull requests) se lit S11.1. « Axe » ne désigne plus qu'une ligne graduée : celle de A à D,
  celle d'un thème entre ses deux pôles, celles de la carte.
- **Où sont les choses** : questionnaire dans `donnees/questions.yaml`, règles de la méthode dans
  `donnees/methode.yaml`, positions dans `donnees/positions.csv`, références dans `donnees/sources.csv`
  (dossier `application_test/`). Tout le reste en découle.
- **Notices modifiables à la main** (`application_test/notice/`) : `ideaux-types-2027.odt` (méthode et
  questionnaire) et `positions-partis-2027.odt` (positions). Quand l'utilisateur les a modifiées ou en renvoie une :
  `python scripts/notices.py verifier [fichier]`, lui montrer les changements, puis `--appliquer` après son accord.
- **Calcul** : par question, note = 0,75 × orientation + 0,25 × moyens, avec A = −2, B = −1, C = 1, D = 2.
  L'orientation seule donne la lettre. L'application compare le répondant et les partis sur les 67
  questions ; chaque sujet pèse autant dans son thème. Résumé par sujet (notices seulement) : lettre
  d'après la moyenne des orientations : A jusqu'à −1,5 ; B jusqu'à 0 ; C jusqu'à 1,5 ; D à partir de 1,5 ; une
  moyenne nulle s'écrit B/C.
- **Frontière entre B et C** : B défend l'existant ou le change dans un sens progressiste ; C le conserve ou le
  change dans un sens conservateur. Pas de case neutre.
- **Moyens** : ±2 pour un outil de rupture (interdire, supprimer, nationaliser, changer la Constitution, seuil très
  élevé) ; ±1 pour un outil mesuré (seuil, incitation, vote, règle maintenue) ; vide sans outil connu.
- **Confiance d'une question** : « Solide » = source directe de 2025 ou 2026 ; « Faible » = déduite, plus
  ancienne ou indirecte. Par sujet ou par parti : bonne à partir de 70 % de solides, moyenne de 50 à 69 %,
  faible en dessous.
- **Affichage** : sur téléphone, chaque écran du questionnaire tient sans défilement ; ni lettre ni ordre A à D
  visibles. **Règle** (31 décembre 2026, demandée par l'utilisateur) : les cartes des réponses ont toujours la même taille pour une
  même question ; leur texte est centré verticalement.
- **International** (S14, S15, S17) : de A à D, on va du retrait à l'intégration, pas de la gauche à la droite.
- **Clause « position révolutionnaire »** (28 décembre 2026) : les cases de LO restées vides sont alignées sur la
  plus proche de A entre LFI et le PCF (Faible), écologie comprise depuis le 29 décembre 2026 : LO en A
  sur S9.1 et S9.2. Exception : LO en B sur S9.4 (Faible), déduite de sa critique du recul sur 2035. Plus aucune case vide.
- **Arbitrages de l'utilisateur** : RN en D sur la doctrine de police (S12.1, Faible), en D sur l'éducation à la
  sexualité (S16) et en A sur les nouveaux accords commerciaux (S17.2) ; sur les procureurs (S13.1, Faible),
  DLF en D et NE en C ; LO en B sur S15 ; RN en B sur la primauté du droit européen (S15.2, Solide : écarté seulement
  s'il est contraire à la Constitution, comme LR ; 28 décembre 2026).
- **Positions « Solide » aux sources anciennes** (28 décembre 2026, validé par l'utilisateur) : les 22 cases ont été
  revues. S7.3 ECO et S13.1 LR passent en « Faible », lettre inchangée (S13.1 LR est à cheval entre C et D) ;
  S12.1 REC garde D, moyens ramenés de 2 à 1 ; les autres restent « Solide » avec une source de 2025 ou 2026.
- **S11.1 DLF** (29 décembre 2026, validé par l'utilisateur) : lettre D gardée, « Faible » devient « Solide » (livret Justice,
  P2036, p. 3).
- **DLF, livret Justice du 10/12/2026** (30 décembre 2026, validé par l'utilisateur) : moyens de S11.1 fixés à 2 ; S11.2,
  S11.3 et S11.5 citent P2036 au lieu de P870. Aucune lettre changée.
- **DLF, livrets de décembre 2026** (30 décembre 2026, arbitrage de l'utilisateur) : S17.4 passe de A à B (« Solide ») ; S13.4
  garde D (« Faible »), moyens ramenés de 2 à 1 ; S5.4 garde C et passe en « Solide ».
- **Familles de partis : 4 au lieu de 5** (30 décembre 2026, découpage et noms validés par l'utilisateur) : Gauche de
  rupture (LO, LFI, PCF), Social-libéralisme (ECO, PP, LFH), Droite libérale (REN, HOR, LR, NE), Droite nationaliste (DLF, RN,
  REC). Calcul : CAH de Ward sur les 5 thèmes centrés et réduits (`classification.base: themes` dans
  `parametres.yaml`), et non plus sur les 67 questions ; les k-médoïdes donnent le même résultat. LR est le cas limite.
  Aucune position changée, seuils du profil hybride inchangés.
- **Onglet Résultats refait** (30 décembre 2026, validé par l'utilisateur sur une page test) : l'encart donne la famille et
  son pourcentage d'appartenance (total de 100 % sur les 4 familles) ; en touchant le nom, on ouvre les partis et le résumé ;
  les « Tendances » sont les pourcentages des autres familles. Positions par thème sans le détail des scores. Troisième
  sous-onglet, « Carte » : ACP, enveloppes des familles, cercle de corrélation sans vecteurs, répondant projeté sans influer
  sur le calcul des axes. Méthode : `METHODOLOGIE.md`, § 2.6, 2.8 et 2.9.
- **Questionnaire réduit** (31 décembre 2026, validé par l'utilisateur sur une page test) : le répondant choisit entre les 67
  questions et 17 questions, une par sujet, tirées au hasard au départ. Les partis restent calculés sur les 67 questions ; seul le
  répondant l'est sur les questions posées, chaque sujet gardant son poids. Méthode : `METHODOLOGIE.md`, § 2.10.
- **Accueil et choix du questionnaire** (31 décembre 2026, demandé par l'utilisateur) : l'accueil garde un paragraphe
  d'introduction (texte de l'utilisateur, 5 thèmes et 13 partis), puis « Commencer » au-dessus de l'encart « Navigation ».
  « Commencer » ouvre une page de choix entre les deux questionnaires, avec un grand bouton « Les partis et leurs abréviations »
  sous les deux cartes (choisi parmi quatre versions) qui affiche une carte superposée à la page (plus de déroulant). Les deux pages tiennent à l'écran sans défilement.
  Pendant le questionnaire, le thème et le sujet sont sur une même ligne. Le mot « institutions » est provisoire et ne sert que
  sur l'accueil : le thème s'appelle toujours « Régalien » ailleurs.
- **Taille de texte standard** (31 décembre 2026, validé par l'utilisateur) : 18 px, un peu moins sur petit écran, pour les
  paragraphes de toutes les pages, hors cartes et déroulants (`--txt` dans `app.py`).
- **Résultats** (31 décembre 2026, demandé par l'utilisateur) : retrait de « Ce qui vous rapproche et vous éloigne de… » et de
  « Explorer une référence ».
- **S2.2 Nouvelle Énergie** (31 décembre 2026, confirmé par l'utilisateur) : orientation D et moyens 2 gardés. La répartition
  réduite à un socle, les autres régimes basculant vers la capitalisation (P2215), est une rupture avec le cadre actuel, même si la
  part annoncée reste inférieure à la moitié. Aucune position changée.
- **En discussion, pas encore adopté** : arbre de décision par questions binaires (essai sur S12), règles de preuve
  associées, relèvements de confiance du PCF ; réponses découpées en briques, avec un argument visible par réponse
  (page test sur S2, rien dans l'application).
- **À reprendre** (liste à jour : `python scripts/controle.py --rapide`) : 41 liens morts, 20 adresses en double.
- **Recherche dans la base et les documents** (29 décembre 2026, remplace « BM25, pas de RAG ») : « RAG allégé », avec
  `chercher.py`. Il combine mots exacts, sens des mots et questionnaire (`donnees/champs_lexicaux.yaml`). Le texte des sources
  est archivé dans le dépôt privé `biblioth-que` (`textes/`), jamais ici.
- **Tags** (29 décembre 2026) : la colonne `tags` de `sources.csv` donne les questions dont parle la source. `S12.3` est
  certain (cité par une position ou vérifié par lecture), `S12.3?` est proposé par l'algorithme et reste à vérifier.
- **Agent documentaliste** (29 décembre 2026) : Sonnet, effort moyen. Il range et analyse les documents de l'utilisateur et vérifie
  les tags proposés ; l'assistant politique, lui, répond aux questions. Aucun des deux ne change une position.
- En cas de contradiction avec une règle plus bas, cette section prime.

## Travailler en projet (plusieurs fils)

- **Chaque fil part de `main`** et travaille sur sa propre branche. Rien n'arrive dans les autres fils tant que ce
  n'est pas fusionné dans `main` : le dire à l'utilisateur en fin de travail. Fusionner ou pousser sur `main`
  seulement avec son accord.
- **Un seul fil à la fois écrit dans `donnees/`** (numéros de sources, positions). Les autres cherchent, vérifient et
  proposent. Avant d'écrire puis avant de pousser : `git fetch origin main` et `git merge origin/main`.
- **En cas de conflit** : `sources.csv`, garder les deux ajouts et renuméroter les siens, y compris dans
  `positions.csv` ; notices et `reference.json`, prendre la version de `main` puis relancer
  `python scripts/notices.py generer`.
- **Fini veut dire** : notices régénérées, `python scripts/controle.py` réussi (données, notices, application ; aussi
  lancé par GitHub à chaque pull request), commit poussé.
- **Garder une décision** : tout arbitrage de l'utilisateur est inscrit ici, dans « État du projet », dans le même
  tour ; une règle seulement après lui avoir demandé. Les autres fils ne voient pas la conversation.
- **Dépôt public** : ne pas y mettre d'extraits de presse, de livrets ou de fichiers personnels sans accord.
- **Documents de l'utilisateur** (PDF, Word, tableurs, images, notes) : dans le dépôt privé `Abart67/biblioth-que` ou dans l'onglet
  Contexte du projet (`/mnt/project-files`). `chercher.py` y cherche en même temps que dans la base, page par page. Un document qui fonde
  une position est inscrit dans `sources.csv` par sa **référence seulement** (titre, auteur, date, page, lien public s'il
  existe) ; son texte n'est jamais copié dans ce dépôt.

## Règles permanentes

- **Règle absolue : demander avant d'inscrire une règle** (29 décembre 2026) : aucune règle n'est inscrite (ici ou
  ailleurs) sans l'accord préalable de l'utilisateur. Claude ne prend pas l'initiative ; il peut proposer des règles.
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
  positions sourcées du parti. Elle est justifiée par écrit (« Déduite : … ») et sa confiance est
  « Faible ». Une imputation cède dès qu'une source directe la contredit.

- **Toujours une position** : chaque parti reçoit une modalité, par ordre de priorité : programme
  sourcé, puis prises de position publiques, sinon imputation argumentée (vote du groupe
  parlementaire, déduction, corrélation), avec un niveau de confiance. Les scrutins publics
  (open data de l'Assemblée et du Sénat, CLAIR.vote) servent à imputer quand les sources manquent.
- **Aucun trou** : une case vide n'est jamais laissée ni rapportée comme « sans position ». Dans
  l'ordre : relancer une recherche dans toute la base (`sources.csv`, tous thèmes, et relire les
  pages inscrites), puis chercher sur le web (programmes, déclarations, votes), enfin, en dernier
  recours, imputer une position probable, argumentée et marquée « imputée ».
- **Coder le maintien d'une règle** : une mesure n'est ni progressiste ni conservatrice en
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
  déduction, corrélation ; une source hors consensus ne fonde jamais seule une note.
- **Règle stricte pour changer une lettre** : ne proposer un changement de lettre que si une source de
  2025 ou 2026 correspond clairement au texte d'une autre modalité. Les autres cas (mesure à cheval sur
  deux modalités, preuve plus ancienne, vote seul) sont seulement signalés et la lettre en place est
  gardée. Dans tous les cas, l'utilisateur arbitre.
- **Orientation et moyens, toujours ensemble** (30 décembre 2026, demandé par l'utilisateur) : toute information sur la
  position d'un parti (réponse, tableau, carte de décision, fiche, compte rendu) donne à la fois l'orientation (lettre)
  et les moyens (note et outil, ou « sans outil connu »). Exemple : « orientation D, moyens 1 (état d'urgence existant,
  au cas par cas) ». Vaut pour le fil principal, tous les fils et tous les agents.
- **Historique avant de changer une position** (30 décembre 2026, demandé par l'utilisateur) : quand une nouvelle source
  plus fiable modifie l'orientation ou les moyens en place, montrer d'abord, dans un seul tableau, toutes les sources
  sur cette question : celles de la position, celles de la base pas encore citées, et la nouvelle. **Tri par date**, de
  la plus ancienne à la plus récente, jamais par fiabilité. Un parti adapte son discours au contexte : l'historique sert
  à relativiser chaque source et à évaluer la constance de la position dans le temps. Colonnes :
  - **Date** ;
  - **Source** : lien, et « en place », « base » ou « nouvelle » ;
  - **Support** : programme, livret, communiqué, vote, presse, réseau social, chaîne d'info… Pour une émission ou un
    entretien : la chaîne, l'émission, le journaliste et le sujet ;
  - **Contexte politique** : élection, débat ou vote au Parlement, événement ;
  - **Ce que dit la source**, puis l'**orientation** et les **moyens** qui en découlent.

  Sous le tableau : la constance de l'orientation, celle des moyens, puis la proposition. Un élément de contexte
  introuvable est écrit « non trouvé », jamais deviné. Les déclarations faites sur un média du groupe Bolloré y figurent
  comme les autres.
- **Impact des nouvelles sources** : à chaque source ajoutée, signaler brièvement les autres
  sujets touchés (« impact sur S5, S15 ») et le changement de note éventuel.
- **Choix du modèle** : avant chaque étape ou tâche, proposer le modèle et l'effort adaptés, avec
  la commande à taper (`/model`) : Opus, effort élevé, pour la conception, le codage,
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

1. **Partir de la base** : filtrer `sources.csv` sur les colonnes `sujets` et `partis`, dresser
   la matrice parti × question et repérer les cases vides. Ne chercher que ces trous.
   Les sources rattachées au sujet sont prioritaires pour décider d'un code et suffisent
   normalement : les relire toutes, page complète, avant d'imputer ou de chercher ailleurs.
  **Verrou avant le web** : aucune recherche web sur la position d'un parti sans avoir d'abord lancé
  `chercher_base.py <PARTI> "<mots>"` (texte complet de toutes ses sources, tous thèmes), ouvert
  autrement les sources illisibles utiles, et indiqué à l'utilisateur ce que la base donne.
2. **Une recherche par parti** (programme, déclarations des responsables, réseaux sociaux) plutôt
   qu'une par question ; lire les pages elles-mêmes (le réseau de l'environnement est ouvert)
   plutôt que les résumés du moteur de recherche. Textes officiels sur Légifrance, Sénat, Assemblée.
3. **Fiches externes** (Gemini, etc.) : ne retenir une affirmation qu'avec un lien vérifiable ;
   sans lien, la signaler comme non sourcée.
4. **Messages des réseaux sociaux** fournis par l'utilisateur (liens ou captures) : les inscrire
   avec leur date et coder dessus.
   Accès vérifiés le 26/12/2026 : message X avec son lien (`https://publish.twitter.com/oembed?url=<lien>`,
   texte long coupé) ; légende d'une publication Instagram avec son lien ; canaux Telegram publics, avec
   recherche par mot (`https://t.me/s/<canal>?q=<mot>`). Les profils X et Instagram et le contenu des
   vidéos YouTube ne se lisent pas de façon fiable : demander le lien, la capture ou la transcription.
5. **Synthèse** : tableau parti, position en place et position proposée (orientation et moyens pour chacune),
   confiance, fait daté avec son lien ; puis l'historique des sources si une position change, les écarts et les points à
   trancher.
6. **Sous-agents** (recherches parallèles par parti) : seulement après accord explicite de
   l'utilisateur, demandé à chaque fois. Les 13 agents `.claude/agents/sources-<sigle>.md`
   cherchent et proposent sans modifier de fichier ; Claude inscrit leurs sources et arbitre.

Le skill `coder-question` (`.claude/skills/coder-question/`) applique ce déroulé, avec ces scripts :
`couverture.py` (sources par parti pour un sujet ou une question), `chercher.py` (recherche dans toute la base et les documents),
`chercher_base.py` (mots dans le texte complet des sources d'un parti), `lire.py` (ouvrir une source),
`chercher_bibliotheque.py` (liste et pages des documents de l'utilisateur), `analyser_document.py` (fiche d'un document),
`ajouter_sources.py` (ajout sans doublon dans `sources.csv`, puis archive du texte), `archiver.py` (textes des sources),
`tags.py` (colonne `tags`) et `tester_recherche.py` (mesure de la recherche, à relancer après tout changement).
