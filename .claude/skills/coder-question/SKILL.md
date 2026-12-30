---
name: coder-question
description: Coder ou revoir la position d'un ou plusieurs partis sur les questions du questionnaire « Idéaux-types politiques 2027 » (lettre A à D, moyens, confiance, justification, sources), à partir de la base puis du web. À utiliser pour toute position à coder ou à vérifier, toute nouvelle source à intégrer, ou toute fiche externe (autre IA, comparateur) à contrôler.
---

# Coder une position

Règles : `CLAUDE.md` à la racine (sources, preuves, confiance, méthode) et `application_test/CLAUDE.md`
(fichiers). En cas de doute, ils priment sur ce skill. Ne pas lire `archives/`.

**Ne rien modifier dans `questions.yaml` ni `positions.csv` sans l'accord de l'utilisateur.** Seule exception :
`sources.csv`, où toute source donnée ou trouvée est inscrite dans le même tour, puis commitée et poussée.

## Déroulé

1. **Lire la fiche** de la question (S1.1…) dans `application_test/donnees/questions.yaml` : mesure test, mesure
   d'appui, quatre positions, « à noter ». Lire la position en place dans `positions.csv`.
2. **Partir de la base** (depuis la racine du dépôt) :
   - `python3 .claude/skills/coder-question/scripts/couverture.py S13` : sources du sujet par parti (`S13.3` : d'une seule question) ;
   - `python3 .claude/skills/coder-question/scripts/chercher.py "mots" --parti NE --tag S13.3` : sources et documents de
     l'utilisateur, par pertinence. **Toujours indiquer `--tag`** : c'est ce qui améliore le plus les résultats ;
   - `python3 .claude/skills/coder-question/scripts/chercher_base.py NE "motif|autre motif"` : texte complet ;
   - `python3 .claude/skills/coder-question/scripts/lire.py P123 "motif"` : ouvrir une source.
   - `python3 .claude/skills/coder-question/scripts/chercher_bibliotheque.py --fichier nom --page 12` : page d'un document
     déposé par l'utilisateur (`--liste` pour les voir tous).
   Le texte des sources vient de `biblioth-que/textes/`. « Titre seul » veut dire que la page n'a pas pu être lue : l'ouvrir
   autrement, sans conclure que le parti n'en parle pas.
   Dire à l'utilisateur ce que la base donne avant toute recherche web sur la position d'un parti.
3. **Chercher ce qui manque** : une recherche par parti (programme, déclarations datées, réseaux sociaux,
   votes), en lisant les pages. Inscrire aussitôt chaque source utile :
   `python3 .claude/skills/coder-question/scripts/ajouter_sources.py nouvelles.json`, avec les `tags` lus dans la source. Le texte
   est archivé dans `biblioth-que`, à commiter aussi.
4. **Choisir la lettre** : la position idéal-typique dont le parti est le plus proche, d'après la mesure test.
   L'orientation seule donne la lettre. Puis noter les **moyens** (−2, −1, 1, 2, ou vide sans outil connu) et la
   **confiance** (Solide : source directe de 2025 ou 2026 ; Faible : déduite, plus ancienne ou indirecte).
   Changement d'une lettre en place : règle stricte de `CLAUDE.md`.
5. **Présenter un tableau** : parti, position en place et position proposée (orientation et moyens pour chacune),
   confiance, fait daté avec son lien, sources ; puis les cas limites et les points à trancher. L'utilisateur arbitre.
   **Si une nouvelle source change l'orientation ou les moyens**, montrer d'abord l'historique des sources, trié par date
   (règle « Historique avant de changer une position » de `CLAUDE.md`) :

   | Date | Source | Support | Contexte politique | Ce que dit la source | Orientation | Moyens |
   |---|---|---|---|---|---|---|
   | AAAA-MM-JJ | [P123](lien), en place | Chaîne, émission, journaliste, sujet | Élection, débat, événement | Fait ou courte citation | D | 1 (outil) |

   Pour le remplir : sources de la position, puis `chercher.py "mots" --parti DLF --tag S13.4` pour celles de la base qui ne
   sont pas citées. Ouvrir chaque source pour relever son contexte. Conclure sur la constance de l'orientation, puis des moyens.
6. **Écrire après accord** : `positions.csv` avec le module `csv` (fins de ligne `\r\n`), `orientation` accordée
   à la lettre (A = −2, B = −1, C = 1, D = 2). Puis, depuis `application_test/` :
   `python scripts/notices.py generer` puis `python scripts/controle.py`. Commit et push sur la branche de travail.

Sous-agents `sources-<sigle>` (un par parti) : seulement après accord de l'utilisateur, demandé à chaque fois.
Ils cherchent et proposent sans modifier de fichier.
