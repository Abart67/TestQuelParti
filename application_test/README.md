# Cartographie politique

Application Streamlit de positionnement politique, conçue d'abord pour le téléphone. Le répondant prend position sur
67 questions, regroupées en 17 sujets et 5 thèmes, ou sur 17 questions tirées au hasard, une par sujet. Il obtient sa famille politique (avec la mention « profil hybride » si besoin), ses partis les
plus proches parmi 13, sa position sur les 5 thèmes et sur une carte des partis.

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Organisation

```
app.py, moteur.py           interface et calculs
carte.html                  dessin de la carte des partis (onglet Résultats)
donnees/                    questionnaire, méthode, positions, sources, paramètres : la seule référence
notice/
  ideaux-types-2027.odt     méthode et questionnaire, modifiable à la main
  positions-partis-2027.odt positions des 13 partis, modifiable à la main
  reference.json            état des données à la dernière génération (ne pas modifier)
scripts/
  notices.py                génère les notices, vérifie et reporte les changements faits à la main
  controle.py               contrôle complet avant publication (données, notices, application)
  valider.py                rapport de cohérence détaillé
  calibrer_seuils.py        seuils du profil hybride par simulation
  mesurer_ecrans.js         vérifie que l'accueil, le choix et les questions tiennent sans défilement (Node, Playwright)
NOTICE_CODAGE.md            positions en version lisible sur GitHub (générée)
METHODOLOGIE.md             justification des méthodes
CLAUDE.md                   consignes pour Claude
```

## Modifier une notice à la main

1. Ouvrir le fichier .odt dans LibreOffice ou Word, modifier, enregistrer. Garder les numéros (S1, S1.1), les lettres,
   les sigles et les intitulés en gras.
2. Voir ce qui a changé, sans rien écrire :

```bash
python scripts/notices.py verifier
```

3. Reporter les changements dans l'application et régénérer les notices :

```bash
python scripts/notices.py verifier --appliquer
```

Ou renvoyer le fichier à Claude, qui fait la vérification et montre la liste des changements avant de les reporter.

## Licence des données externes

`donnees/validation/ches2024_france.csv` est extrait du Chapel Hill Expert Survey 2024 (Rovny et al., chesdata.eu), à
citer en cas de réutilisation.
