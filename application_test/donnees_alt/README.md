# Version alternative du questionnaire : données

Version qui coexiste avec la version actuelle (`donnees/`, `moteur.py`, `app.py` inchangés).
Chaque indicateur de Q1-Q17 devient une question à 4 options ; chaque question actuelle devient
un sous-thème ; le répondant reçoit 2 questions tirées au hasard par sous-thème.

- `notes_echelle.csv` : **notes de référence de la version alternative**, sur l'échelle −2, −1, 1, 2 des réponses
  montrées au répondant (A = −2, B = −1, C = 1, D = 2) : position, moyens, score (moyenne des deux), statut et
  alerte. Généré par `scripts_alt/coder_echelle.py` à partir de `questions_v4.yaml` (Q1 à Q4) et de `questions_alt.txt`
  (Q5 à Q17) ; `--odt` écrit `../notice/classification_echelle.odt`. Les moyens sont convertis de l'ancienne note M,
  à relire, sauf ceux de `moyens_revus.csv`. Ne pas éditer à la main.
- `moyens_revus.csv` : notes de moyens relues, avec leur motif ; elles remplacent la conversion (Q1 et Q5 pour l'instant).
- `notes_indicateurs.csv` : anciennes notes M/O par question, indicateur et parti, avec poids, imputation
  (`imputee` = 1), ajustement d'arbitrage, clause R (`rev`), S de la question, modalité selon les
  seuils et modalité actuelle de `positions.csv`. Généré par `scripts_alt/extraire_notes.py`
  (ne pas éditer à la main).
- `notes_q3.txt` : codage de Q3, qui n'a pas de tableau dans `METHODOLOGIE.md` (validé le
  25/12/2026, ajustement −1 pour DLF et REC).

Les 22 modalités qui diffèrent des seuils viennent du niveau 2 ou d'une classification ; elles
restent celles de `positions.csv`.

- `positions_indicateurs.ods` : notes de chaque parti sur chaque indicateur, par question, avec
  la justification et les références (généré par `scripts_alt/generer_positions.py`).
- `notice_contenu.yaml` : textes des axes et indicateurs de la notice
  `../notice/notice_qualitative.odt` (générée par `scripts_alt/generer_notice_qualitative.py`,
  qui refuse d’écraser le .odt sans `--force`).

- `questions_alt.txt` : propositions des 68 questions à 4 options, avec les partis placés sur chaque
  option (à valider). `scripts_alt/controler_questions.py` en contrôle la forme et écrit
  `positions_alt.csv` (codes −2, −1, +1, +2) et `../notice/propositions_questions.odt`.

- `mesures_v3.yaml` : version 3, une mesure et deux positions opposées (codes −2, −1, 1, 2) : libellés,
  texte du bouton (?), codes des partis avec motif et sources, et mesures à documenter.
  `scripts_alt/generer_notice_v3.py` le contrôle et écrit `../notice/notice_v3.odt`, document dans
  lequel l'utilisateur propose ses corrections (refus de l'écraser sans `--force`).
  Chaque mesure y porte une conversation « Remarques » (clés `remarques`, `remarques_generales`,
  `remarques_a_rediger`). `scripts_alt/relire_notice_v3.py fichier.odt` liste ce que l'utilisateur a changé.
  Chaque sous-thème commence par `scripts_alt/extraits_question.py Qx DOSSIER_CACHE "mots cherchés"`, qui
  affiche par parti les extraits des sources déjà rattachées à la question ; le web ne sert qu'à combler les trous.
  `scripts_alt/classer_sous_themes.py` classe les partis dans chaque sous-thème codé (4 classes au plus, jamais
  un parti seul, variance intra-classe minimale) et compare avec les modalités de `positions.csv`, sans rien écrire.

- `questions_v4.yaml` : version 4 (test sur l'économie, Q1 à Q4). Un indicateur d'origine = une question à
  4 réponses graduées de A à D sur un seul sujet, avec la réponse de chaque parti, son motif et ses sources.
  Les lettres de `positions.csv` restent la référence. `scripts_alt/generer_notice_v4.py` contrôle le fichier,
  compare avec ces lettres sans reclasser, et écrit `../notice/notice_v4.odt` (`--odt`, `--force` pour écraser).
  Les questions placées sous `retirees` (Q1.4 TVA, décision du 27/12/2026) sont gardées pour mémoire : ni codées,
  ni comptées, ni envoyées aux autres modèles. Il reste 67 indicateurs actifs ; `questions_alt.txt` garde les 68 d'origine.
  `scripts_alt/classer_acp.py` : ACP (2 axes) puis CAH et k-médoïdes en 4 et 5 classes, sans parti seul, pour les
  17 sous-thèmes (version 4 pour l'économie, `notes_echelle.csv` ailleurs) ; descriptif, n'écrit rien.
  À faire plus tard : l'international (Q14 défense et alliances, Q15 Union européenne, Q17 commerce) selon la même
  logique, et voir s'il manque un sous-thème de politique étrangère.

- `citations.csv` (essai sur Q5) : une ligne par parti et par mesure : position sur une échelle, courte citation,
  nature (propos, programme, vote, rapportée, déduite), date, source. Échelles dans `citations_echelles.yaml`.
  `scripts_alt/controler_citations.py` vérifie que chaque citation figure mot pour mot dans sa source, puis signale
  les partis de mêmes positions mais de notes différentes. N'écrit rien ; les textes complets restent hors du dépôt.

- `scripts_alt/generer_notice_mo.py` écrit `../notice/classification_mo.odt` : classification d'origine, avec pour chaque
  question les indicateurs, puis chaque modalité, son texte, ses partis et leurs notes M/O. Ne recalcule rien.

## Contre-expertise par un autre modèle

- `prompt_contre_expertise.md` : consigne à donner à ChatGPT ou Gemini, à l'aveugle (nos notes ne sont pas montrées).
- `../scripts_alt/exporter_contre_expertise.py DOSSIER` : écrit hors du dépôt un dossier par question (cadre, indicateurs
  et leurs quatre réponses, extraits par parti) et un classeur (extraits, sources, grille vide). Mots cherchés : `mots_indicateurs.yaml`.
  Les phrases sont choisies une à une ; les sources citées dans nos justifications passent d'abord, sans dire quelle note elles fondent.
  Ne pas publier ces fichiers : ils reprennent des extraits de presse.
- `prompt_google.md` et `../scripts_alt/generer_prompts_google.py DOSSIER` : un prompt autonome par thème pour le mode IA
  de Google (méthode, droit en vigueur, questions et réponses), sans fichier joint ni aucune de nos notes.
- `../scripts_alt/comparer_contre_expertise.py REPONSE.txt` : compare la réponse à nos notes et vérifie ses citations,
  y compris quand l'identifiant donné n'est pas le bon.
  Ne modifie aucune note.
- `contre_expertise/` : réponses des autres modèles (Q5 : Claude Code, Claude en conversation, ChatGPT, Gemini) et synthèse
  des écarts avec nos notes (`Q5_synthese.md`), dont ce qui est appliqué et ce qui reste à valider.

- `scripts_alt/pertinence.py` classe les questions de chaque sous-thème par pertinence (lien avec les lettres d'origine,
  séparation des partis, solidité des notes) et mesure l'effet du retrait de chacune. Descriptif, n'écrit rien.

- `prompt_classement_supervise.md` : prompt pour une nouvelle conversation. Les réponses A à D sont construites à partir de
  mesures anonymes puis figées, et les partis n'y sont classés qu'ensuite. Premier exemple : Q1 Fiscalité.

- `cavote_croisement.csv` : positions du jeu de données « Ça vote ? » (P2258) comparables à nos indicateurs. `reponses_compatibles`
  dit quelles réponses de notre grille s'accordent avec leur position ; `citation_dans_la_page` dit si la citation du jeu a été
  retrouvée dans la page d'origine. Positions codées par IA : repère de contrôle, ne fonde jamais seul une note.
  Contient des données de Ça vote ?, licence ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/) ; ce fichier est sous la même licence.
