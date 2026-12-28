---
name: coder-question
description: Coder ou revoir la position d'un ou plusieurs partis sur les sous-indicateurs du questionnaire « Idéaux-types politiques 2027 » (lettre A à D, moyens, confiance, justification, sources), à partir de la base puis du web. À utiliser pour toute position à coder ou à vérifier, toute nouvelle source à intégrer, ou toute fiche externe (autre IA, comparateur) à contrôler.
---

# Coder une position

Règles : `CLAUDE.md` à la racine (sources, preuves, confiance, méthode) et `application_test/CLAUDE.md`
(fichiers). En cas de doute, ils priment sur ce skill. Ne pas lire `archives/`.

**Ne rien modifier dans `questions.yaml` ni `positions.csv` sans l'accord de l'utilisateur.** Seule exception :
`sources.csv`, où toute source donnée ou trouvée est inscrite dans le même tour, puis commitée et poussée.

## Déroulé

1. **Lire la fiche** du sous-indicateur dans `application_test/donnees/questions.yaml` : mesure test, mesure
   d'appui, quatre positions, « à noter ». Lire la position en place dans `positions.csv`.
2. **Partir de la base** (depuis la racine du dépôt) :
   - `python3 .claude/skills/coder-question/scripts/couverture.py Q13` : sources de la question par parti ;
   - `python3 .claude/skills/coder-question/scripts/chercher_bm25.py "mots" --parti NE [--question Q13]` ;
   - `python3 .claude/skills/coder-question/scripts/chercher_base.py NE "motif|autre motif"` : texte complet ;
   - `python3 .claude/skills/coder-question/scripts/lire.py P123 "motif"` : ouvrir une source.
   - `python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py "mots"` : documents déposés par l'utilisateur,
     page par page (`--liste`, `--fichier nom --page 12`).
   Les pages sont téléchargées à la première recherche d'un fil : si beaucoup de sources sont dites illisibles,
   relancer la même commande une fois.
   Dire à l'utilisateur ce que la base donne avant toute recherche web sur la position d'un parti.
3. **Chercher ce qui manque** : une recherche par parti (programme, déclarations datées, réseaux sociaux,
   votes), en lisant les pages. Inscrire aussitôt chaque source utile :
   `python3 .claude/skills/coder-question/scripts/ajouter_sources.py nouvelles.json`.
4. **Choisir la lettre** : la position idéal-typique dont le parti est le plus proche, d'après la mesure test.
   L'orientation seule donne la lettre. Puis noter les **moyens** (−2, −1, 1, 2, ou vide sans outil connu) et la
   **confiance** (Solide : source directe de 2025 ou 2026 ; Faible : déduite, plus ancienne ou indirecte).
   Changement d'une lettre en place : règle stricte de `CLAUDE.md`.
5. **Présenter un tableau** : parti, position en place, position proposée, moyens, confiance, fait daté avec son
   lien, sources ; puis les cas limites et les points à trancher. L'utilisateur arbitre.
6. **Écrire après accord** : `positions.csv` avec le module `csv` (fins de ligne `\r\n`), `orientation` accordée
   à la lettre (A = −2, B = −1, C = 1, D = 2). Puis, depuis `application_test/` :
   `python scripts/notices.py generer` puis `python scripts/controle.py`. Commit et push sur la branche de travail.

Sous-agents `sources-<sigle>` (un par parti) : seulement après accord de l'utilisateur, demandé à chaque fois.
Ils cherchent et proposent sans modifier de fichier.
