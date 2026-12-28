# Fiche du projet Claude Code

À recopier dans le projet (claude.ai/code, Projets). Les règles de travail sont dans `CLAUDE.md`, que chaque fil lit
tout seul : ne pas les recopier ici ni dans la mémoire du projet.

- **Nom** : Cartographie politique 2027
- **Objectif** : Tenir à jour l'application de positionnement politique : positions sourcées de 13 partis sur
  67 sous-indicateurs, notices et interface.
- **Contexte** : dépôt `Abart67/TestQuelParti`.

## Instructions du projet (Paramètres du projet > Général > Instructions)

```text
Ce projet tient à jour l'application « Cartographie politique » (dépôt Abart67/TestQuelParti) : questionnaire « Idéaux-types politiques 2027 », positions de 13 partis, sources, notices .odt et interface.

- Réponds en français, simplement et brièvement.
- Lis CLAUDE.md, puis application_test/CLAUDE.md, avant de commencer. Ne te réfère jamais au dossier archives/.
- Pars de main, avec une branche par fil. Ouvre une pull request en brouillon quand un fil change des fichiers. Ne fusionne pas et ne pousse pas sur main sans mon accord.
- Un seul fil à la fois écrit dans application_test/donnees/. Les autres cherchent, vérifient et proposent.
- Ne change aucune position ni aucun texte du questionnaire sans mon accord : montre un tableau avant et après, avec la source datée. J'arbitre.
- Consulte la base de sources avant le web. Inscris toute source utile dans sources.csv.
- Quand je renvoie une notice .odt, lance « python scripts/notices.py verifier <fichier> » et montre-moi les changements avant de les reporter.
- Avant de dire qu'un travail est fini : valider.py sans erreur bloquante, notices régénérées, branche poussée.
- Pas de sous-agent sans mon accord.
- Inscris chaque décision que je prends dans « État du projet » de CLAUDE.md.
- S'il te manque un accès, une source ou une information, dis-le et arrête-toi : ne devine pas.
```

## Exemples de demandes

- « Voici la notice des positions que j'ai modifiée : vérifie ce qui a changé. »
- « Trouve une source de 2025 ou 2026 pour les 22 positions Solides dont les sources sont anciennes. »
- « Vérifie les positions de Place publique sur Q17 et propose les corrections. »
- « Remplace les liens morts de la base. »
