---
name: coder-question
description: Réviser ou créer une question du questionnaire « Cartographie politique » selon le protocole de classement (indicateurs M/O, score S, modalités A–D), avec recherche de sources par parti, synthèse au gabarit et écriture après accord. À utiliser pour toute question à coder ou recoder, toute nouvelle source à intégrer à un classement, ou toute fiche externe (Gemini…) à vérifier.
---

**Méthode en vigueur** : elle est dans `CLAUDE.md` (racine), « État du projet » : lettre A à D par sous-indicateur,
orientation et moyens sur −2, −1, 1, 2. Elle remplace toute mention de notes M, O ou S ci-dessous.

# Coder une question du questionnaire

Projet : `application_test/` (données dans `application_test/donnees/`). Règles complètes :
`CLAUDE.md` (racine : instructions globales sur les sources), `application_test/CLAUDE.md`
(consignes de l'application) et `application_test/METHODOLOGIE.md` § 1.4 (protocole, gabarit).
En cas de doute, ces fichiers priment sur ce skill.

## Règles permanentes

- **Ne rien modifier dans `questions.yaml`, `positions.csv`, `METHODOLOGIE.md` sans l'accord
  explicite de l'utilisateur.** Seule exception : `sources.csv` (et les commits qui l'accompagnent),
  où toute source donnée ou trouvée est inscrite dans le même tour.
- Une lettre par parti, pas de position intermédiaire. Faits datés et sourcés, sans qualificatif.
- Groupe Bolloré (CNews, Europe 1, JDD, Paris Match, Capital, Prisma) : retenu pour les faits
  vérifiables rapportés (déclaration datée citée, vote, chiffre officiel, événement établi),
  niveau 2, jamais pour ses qualifications ni éditoriaux ; source équivalente hors groupe préférée.
- Exclus du consensus (inscrits quand même, ne fondent pas seuls une note) : organes de parti, sites liés à un candidat
  (WikiGlucksmann), médias militants ou très marqués (OJIM, Boulevard Voltaire, Révolution
  permanente, Breizh-info…). Une tribune signée d'un responsable de parti vaut déclaration du
  parti, quel que soit le média.
- Sources : déclarations des membres du parti (élus, porte-parole, responsables), y compris sur
  les réseaux sociaux, avec lien et date. Un programme publié prime sur une déclaration contraire.
- Imputation possible (déduction logique, corrélation vraisemblable) : note marquée `*`,
  justification écrite, confiance au plus « moyenne », « faible » si plus de la moitié des
  indicateurs sont imputés.
- Références sans lien (loi, article de code, décret, décision) : chercher le texte officiel
  (Légifrance de préférence) et l'inscrire avec son lien exact.
- Sous-agents (recherches parallèles) : **seulement après accord de l'utilisateur, demandé à
  chaque fois**. Un agent par parti existe dans `.claude/agents/sources-<sigle>.md` (ex.
  `sources-ne`) : il cherche et propose sans modifier de fichier ; l'appelant inscrit ses sources
  avec `ajouter_sources.py` et arbitre le codage.

## Déroulé

1. **Base existante** : `python3 .claude/skills/coder-question/scripts/couverture.py Q6`
   (remplacer Q6) affiche, par parti, les sources déjà inscrites et la position actuelle.
   Lire les sources utiles avant toute recherche.
   Puis, pour chaque trou, chercher dans toute la base du parti, tous thèmes, **avant tout web** :
   `python3 .claude/skills/coder-question/scripts/chercher_base.py REC "dividende|flat.?tax"`
   Pour savoir quoi lire en premier, classer les sources par pertinence (BM25) :
   `python3 .claude/skills/coder-question/scripts/chercher_bm25.py "impôt fortune" --parti RN --question Q1`
2. **Indicateurs et cadre** : 3 à 5 indicateurs avec pôles A (gauche) et D (droite), et le cadre
   de référence (0) = droit en vigueur, chaque texte avec son lien officiel. **Demander
   confirmation à l'utilisateur.**
3. **Recherche des trous** : une recherche par parti (programme, déclarations des responsables,
   réseaux sociaux, votes), en lisant les pages elles-mêmes quand le site le permet. Inscrire
   aussitôt chaque source pertinente :
   `python3 .claude/skills/coder-question/scripts/ajouter_sources.py nouvelles.json`
   puis commit et push sur la branche de travail.
4. **Codage, version alternative (par défaut)** : pour chaque indicateur, une question à quatre réponses
   A, B, C, D = −2, −1, 1, 2. Noter la **position** du parti (la réponse qui lui correspond) et ses
   **moyens** sur la même échelle : ±2 rupture avec le cadre actuel ou position extrême parmi les 13 ;
   ±1 statu quo, ou changement modéré s'il existe plus extrême. Pas de 0. Définitions : METHODOLOGIE
   § 1.4. Réponses dans `donnees_alt/questions_v4.yaml` (Q1 à Q4) et `questions_alt.txt` (Q5 à Q17), puis
   `python3 scripts_alt/coder_echelle.py --odt` depuis `application_test/`.
   **Codage, application actuelle seulement** : pour chaque parti et indicateur, M (0 aucun changement juridique, 1 ciblé,
   2 refonte large, 3 rupture constitutionnelle / abrogation / interdiction) et O (−3 à +3 ;
   ±1 paramétrique, ±2 structurel, ±3 paradigme, relatif aux propositions les plus radicales
   effectivement défendues). « — » si les sources ne disent rien et qu'aucune imputation n'est
   vraisemblable. O mesure la radicalité des représentations idéologiques et des valeurs, M
   l'outil : les déclarations des responsables (discours, tribunes, réseaux sociaux) renseignent
   O même sans mesure (déclaration sans proposition : 0 / ±1). Calcul : écrire les notes dans un fichier texte puis
   `python3 .claude/skills/coder-question/scripts/calcul.py notes.txt`
   (format et seuils dans l'en-tête du script).
   **Ajustement d'arbitrage** : indicateur générique de chaque question, de −1 à +1, 0 par défaut,
   ajouté à Ō (hors moyennes) sur décision explicite de l'utilisateur (`aj=+0,5` dans le fichier de
   notes) ; l'inscrire dans la justification du parti avec son motif.
   **Clause « position révolutionnaire »** : indicateur binaire R proposé pour chaque question
   (1 pour LO si ses sources subordonnent la mesure au renversement du capitalisme, 0 sinon) ;
   `rev` sur la ligne du parti (et `pole_gauche: D` si le pôle gauche est D) : le score est porté
   au maximum de gauche des autres partis, sans le dépasser. Sur décision de l'utilisateur.
   **Pondération des indicateurs** : poids de chaque indicateur (1 par défaut), fixés par
   l'utilisateur question par question ; ligne `poids: 1 1 0,75` en tête du fichier de notes ;
   M̄ et Ō deviennent des moyennes pondérées. Demander les poids pour chaque nouvelle question,
   les rappeler dans le tableau de synthèse, et ne pas modifier ceux des questions déjà révisées
   sans instruction.
5. **Synthèse au gabarit** (METHODOLOGIE § 1.4) : axe et indicateurs ; cadre avec liens ;
   tableau M/O, M̄, Ō, S, niveau 1 puis 2, confiance ; justification par parti avec identifiants
   de sources ; écarts avec la version précédente ou la fiche externe (affirmations sans lien
   signalées comme non sourcées) ; points à trancher (cas limites, niveau 2, recoupements).
6. **Libellés** après validation du classement : question ≤ 120 caractères, libellés A–D
   ≤ 130, explications ≤ 400.
7. **Écriture après accord** : `questions.yaml` (détails repliés à 90 caractères, `detail: >-`),
   `positions.csv` (CRLF : `df.to_csv(p, index=False, lineterminator="\r\n")`),
   `METHODOLOGIE.md` (tableau d'exemple et explications, ligne d'historique). Puis :
   `PYTHONDONTWRITEBYTECODE=1 python3 -c "import moteur;from pathlib import Path; d=moteur.charger(Path('donnees')); [print(x) for x in moteur.valider(d)]"`
   depuis `application_test/` ; supprimer les `__pycache__` ; commit et push sur la branche de
   travail (jamais sur main sans « intègre »).
