# Cartographie politique

Application Streamlit de positionnement politique, conçue d'abord pour le smartphone.
Le répondant répond à 14 questions (environ 5 minutes) et obtient sa famille politique (ou un
« Profil hybride »), ses partis les plus proches, sa position sur 5 axes thématiques et ses
points d'accord et de désaccord avec son parti le plus proche, face à 13 partis.

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Organisation du dépôt

```
app.py                      interface Streamlit
moteur.py                   calculs (distance, axes, familles, profil hybride)
donnees/
  questions.yaml            thèmes, 17 questions, 67 sous-indicateurs, réponses et précisions
  partis.csv                partis, couleurs, ordre
  positions.csv             note de chaque parti sur chaque sous-indicateur (+ justification, sources)
  sources.csv               références
  parametres.yaml           poids, charges croisées, axes, familles, seuils
  validation/ches2024_france.csv   données CHES 2024 pour la validation externe
scripts/
  valider.py                contrôles + rapport de cohérence (à lancer après chaque modification)
  generer_notice.py         régénère NOTICE_CODAGE.md
  calibrer_seuils.py        calibre les seuils du profil hybride par simulation
NOTICE_CODAGE.md            justification sourcée de chaque codage (générée)
METHODOLOGIE.md             justification des méthodes
CLAUDE.md                   consignes pour gérer les données avec Claude
```

## Gérer les données

Toutes les modifications passent par `donnees/` (voir `CLAUDE.md`). Exemples de demandes à
Claude dans le dépôt :

- « Passe Les Républicains en C sur la question 8, source : … »
- « Reformule la modalité B de Q5 pour qu'elle tienne sur deux lignes. »
- « Baisse le poids du thème International à 0,5 et montre-moi l'effet sur les familles. »
- « Liste les codages en confiance faible et cherche des sources pour les vérifier. »

Après chaque modification : `python scripts/valider.py` puis `python scripts/generer_notice.py`.

## Fichiers obsolètes

Les anciens fichiers `matrice_distances.csv`, `scores_normalises_axes.csv`,
`classes_partis.csv` et `positions_partis.csv` ne sont plus utilisés : distances, axes et
familles sont recalculés à partir de `donnees/`. Ils peuvent être supprimés du dépôt.

## Licence des données externes

`donnees/validation/ches2024_france.csv` est extrait du Chapel Hill Expert Survey 2024
(Rovny et al., chesdata.eu), à citer en cas de réutilisation.
