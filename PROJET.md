# Mise en route du projet Claude Code

Tout ce qu'il faut recopier dans le projet (claude.ai/code, Projets). Les règles de travail sont dans `CLAUDE.md`, que
chaque fil lit tout seul : ne pas les recopier ailleurs.

## 1. Créer le projet

- **Nom** : Cartographie politique 2027
- **Sujet du projet** : Tenir à jour l'application de positionnement politique : positions sourcées de 13 partis sur
  67 sous-indicateurs, notices et interface.
- **Contexte** : dépôts `Abart67/TestQuelParti` et `Abart67/biblioth-que` (privé, pour tes documents). Les notices sont déjà
  dans le premier.
- **Project coordinator** : activé.

## 2. Régler le projet (Paramètres du projet)

| Réglage | Où | Valeur |
|---|---|---|
| Modèle du coordinateur | Général | Sonnet |
| Modèle et effort des fils | Général | Sonnet, effort moyen. Demander Opus, effort élevé, dans le message quand il faut coder ou arbitrer |
| Environnement | Environnement | `testquelparti` (accès au web ouvert), pas `Default` |
| Dépôts de chaque fil | Environnement | `Abart67/TestQuelParti` et `Abart67/biblioth-que` |

## 3. Instructions du projet (Général > Instructions)

```text
Ce projet tient à jour l'application « Cartographie politique » (dépôt Abart67/TestQuelParti) : questionnaire « Idéaux-types politiques 2027 », positions de 13 partis, sources, notices .odt et interface.

- Réponds en français, simplement et brièvement.
- Lis CLAUDE.md, puis application_test/CLAUDE.md, avant de commencer. Ne te réfère jamais au dossier archives/.
- Pars de main, avec une branche par fil. Ouvre une pull request en brouillon quand un fil change des fichiers. Ne fusionne pas et ne pousse pas sur main sans mon accord.
- Un seul fil à la fois écrit dans application_test/donnees/. Les autres cherchent, vérifient et proposent. Deux fils au plus en même temps.
- Propose les fils et attends mon accord avant de les lancer. Réponds aux petites questions sans ouvrir de fil.
- Ne change aucune position ni aucun texte du questionnaire sans mon accord : montre un tableau avant et après, avec la source datée. J'arbitre.
- Consulte la base de sources avant le web. Inscris toute source utile dans sources.csv.
- Quand je renvoie une notice .odt, lance « python scripts/notices.py verifier <fichier> » depuis application_test/ et montre-moi les changements avant de les reporter.
- Avant de dire qu'un travail est fini : « python scripts/controle.py » réussi, branche poussée, et dis-moi ce qui n'est pas encore sur main.
- Pas de sous-agent sans mon accord. « Demande à l'assistant politique » vaut accord pour l'agent assistant-politique.
- Mes documents (PDF, Word, images, tableurs…) sont privés (dépôt biblioth-que ou /mnt/project-files) : cherche dedans, cite le document et la page, n'en copie pas le texte dans TestQuelParti, qui est public.
- Inscris chaque décision que je prends dans « État du projet » de CLAUDE.md.
- S'il te manque un accès, une source ou une information, dis-le et arrête-toi : ne devine pas.
```

## 4. Premier message (vérifie que tout est bien réglé)

```text
Ouvre un fil de vérification, sans rien modifier : lis CLAUDE.md et application_test/CLAUDE.md, lance « python scripts/controle.py » depuis application_test/, puis dis-moi en dix lignes au plus : le questionnaire en vigueur, le calcul d'une note, la règle pour changer une lettre, le nombre de positions solides, faibles et non classées, et le résultat du contrôle.
```

Réponse attendue : « Idéaux-types politiques 2027 », 17 questions et 67 sous-indicateurs ; 0,75 × orientation + 0,25 × moyens ;
source de 2025 ou 2026 correspondant clairement à une autre réponse, et accord de l'utilisateur ; 678 solides, 193 faibles,
aucune non classée (29 décembre 2026) ; « CONTRÔLE RÉUSSI ». Un autre résultat signale un réglage à corriger.

## 5. Premières tâches (une à la fois, dans cet ordre)

**Positions « Solide » mal étayées** (Opus, effort élevé ; écrit dans les données)

```text
Pour les 22 positions « Solide » dont les sources sont antérieures à 2025 (liste : python scripts/controle.py --rapide), cherche une source directe de 2025 ou 2026, dans la base puis sur le web. Montre un tableau : position, source trouvée et date, proposition (garder Solide ou passer en Faible). N'écris les positions qu'après mon accord.
```

**Liens morts et doublons** (Sonnet, effort moyen ; écrit dans les données)

```text
Repère les liens morts et les adresses en double de sources.csv. Propose un remplacement pour chaque lien mort (nouvelle adresse ou archive) et, pour les doublons, le numéro à garder en vérifiant où l'autre est cité. Montre la liste avant d'écrire.
```

**Cases à revérifier** (Opus, effort élevé ; propose seulement)

```text
Revérifie les positions sur la primauté du droit européen (Q15.2) qui citent P1109, et la position de Place publique sur les nouveaux accords commerciaux (Q17.2) : vérifie que ses sources parlent bien de Place publique, et pas seulement du Parti socialiste. Propose sans écrire.
```

**Confiance du PCF et de Reconquête** (Opus, effort élevé ; propose seulement)

```text
Liste les positions « Faible » du PCF puis de Reconquête, et cherche pour chacune une source directe de 2025 ou 2026. Commence par la base. Propose les relèvements de confiance et les éventuels changements de lettre, sans écrire.
```

## 6. Tes documents et l'agent

**Où déposer un document**

| Où | Pour quoi | Comment |
|---|---|---|
| Dépôt privé `biblioth-que`, dossier `a-classer/` | Base durable : programmes, livrets, ouvrages, notes de lecture | GitHub > `a-classer/` > Add file > Upload files (25 Mo par fichier). Claude nomme, range et analyse le fichier |
| Onglet **Contexte** du projet | Ajout rapide ou gros fichier (jusqu'à 480 Mo) | Déposer le fichier dans l'onglet |
| Message du projet | Un seul document pour une seule tâche | Joindre au message |

Nommer `Auteur_Année_Titre.pdf` (ex. `DLF_2026_Livret-Justice.pdf`). Ne jamais déposer un document
personnel dans `TestQuelParti`, qui est public. Pour que l'agent suive ta façon d'analyser,
remplir `methode.md` dans `biblioth-que`.

**Formats lus** : PDF, Word (.docx, .doc), .odt, .rtf, présentations (.pptx, .ppt, .odp), tableurs (.xlsx, .xls, .ods, .csv),
.epub, pages .html, .md, .txt, .json, images (.png, .jpg, .tif, .webp). Le texte des images et des PDF scannés est reconnu
automatiquement (60 pages au plus par PDF scanné) ; l'agent ouvre lui-même les graphiques et les affiches. **Non lus** :
audio, vidéo, .zip (déposer la transcription ou les fichiers extraits), .heic (enregistrer en .jpg).

**Utiliser l'agent**

```text
Demande à l'assistant politique : que propose Debout la France sur les syndicats de magistrats ? Cherche dans la base et dans mes documents.
```

Il répond avec sources et dates, cite le document et la page pour tes documents, et ne modifie rien. Pour transformer un PDF en
positions :

```text
J'ai déposé DLF_2026_Livret-Justice.pdf. Compare-le aux positions de DLF sur Q11 et Q13 : montre les écarts avec la page, sans rien écrire.
```

L'agent **documentaliste** (Sonnet, effort moyen) range et analyse tes documents, puis vérifie les tags des sources. Il ne change
aucune position :

```text
Demande au documentaliste de classer et d'analyser mes nouveaux documents.
Demande au documentaliste de vérifier les tags de 20 sources de LO.
```

Les agents `sources-<sigle>` (un par parti) cherchent, eux, des sources sur le web pour un parti : « Lance l'agent sur le PCF ».

## 7. Au quotidien

- **Modifier une notice à la main** : ouvrir le .odt du dossier `application_test/notice/`, modifier, enregistrer, l'envoyer
  dans le projet avec « Vérifie ce qui a changé ».
- **Donner une source** : coller le lien. Le fil l'inscrit et dit si une position est touchée.
- **Publier** : répondre « fusionne » dans le fil. Avant cela, les autres fils ne voient pas le travail.
- **Règle durable** : dire « inscris cette décision », pour qu'elle aille dans `CLAUDE.md`.
