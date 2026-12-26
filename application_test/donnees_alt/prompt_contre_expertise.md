Tu réalises une contre-expertise indépendante : situer 13 partis français sur une question de politique publique, à partir de sources. Un premier codage existe, je ne te le montre pas pour ne pas t'influencer. N'en cherche pas les résultats et n'utilise aucun classement déjà fait de ces partis, sauf comme piste vers une source d'origine. Nous sommes fin décembre 2026.

Le fichier joint contient une seule question : le droit en vigueur (niveau 0), l'axe, les indicateurs, les modalités A à D et des extraits de sources par parti. Les extraits ont été choisis automatiquement : certains sont hors sujet, d'autres rapportent les propos d'un adversaire ou ceux d'un autre parti. Vérifie toujours qui parle.

## Ce que tu notes

Pour chaque indicateur et chaque parti, deux notes séparées.

**M, ampleur du changement de droit demandé, de 0 à 3**
- 0 : aucun changement du droit, ou simple déclaration
- 1 : changement ciblé
- 2 : refonte large par la loi
- 3 : rupture (révision de la Constitution, abrogation totale, interdiction directe)

**O, orientation, de -3 à +3.** Positif vers le côté +, négatif vers le côté −, tels que le fichier les définit pour chaque indicateur.
- 0 : maintien du droit en vigueur, sans préférence exprimée
- 1 : un réglage bouge, l'architecture reste (ou déclaration d'orientation sans mesure)
- 2 : les règles changent nettement, sans supprimer le principe opposé
- 3 : un mécanisme central est supprimé ou remplacé

±3 correspond aux propositions les plus avancées réellement défendues par l'un des 13 partis. Si l'axe du fichier donne un autre étalonnage, applique celui du fichier.

## Règles

1. Travaille indicateur par indicateur : lis les 13 partis, puis note-les ensemble, pour garder la même échelle.
2. Compare chaque mesure au droit en vigueur du fichier, pas à l'image du parti. Ne déduis jamais une note de sa place supposée sur l'axe gauche-droite.
3. Si un parti défend le maintien d'une règle, regarde qui veut la changer aujourd'hui. Si seul le camp du côté − veut la changer, ce maintien se note du côté +, et inversement. ±1 pour un maintien nuancé, ±2 pour un refus net de tout changement.
4. Ordre des preuves : programme publié pour 2027, déclaration datée du candidat, déclaration d'un responsable du parti, vote de ses élus, puis déduction. Une source récente prime sur une ancienne. Un organe de parti adverse ou un média militant ne suffit jamais seul.
5. Lis d'abord les extraits. S'ils ne suffisent pas, cherche sur le web et donne l'adresse exacte de la page. Si tu n'as pas accès au web, dis-le et continue.
6. Remplis toutes les cases. Sans source, donne la note la plus probable, avec la nature « déduite », la confiance « faible » et ton raisonnement en motif.
7. Une citation est copiée mot pour mot, 30 mots au plus. N'invente ni citation, ni source, ni adresse. Sans citation, laisse la case vide.
8. Reste neutre : décris les mesures, ne les juge pas.

## Ce que tu réponds

**Bloc 1, grille.** Un bloc de code CSV, séparateur point-virgule, textes entre guillemets doubles, sans guillemets doubles à l'intérieur, une ligne par indicateur et par parti, dans l'ordre des indicateurs puis LO, LFI, PCF, ECO, PP, LFH, REN, HOR, LR, NE, DLF, RN, REC :

question;indicateur;parti;M;O;nature;source;citation;confiance;motif

- indicateur : 1, 2, 3…
- nature : programme, déclaration, vote ou déduite
- source : identifiant du fichier (P123, R05) ou adresse web complète
- confiance : haute, moyenne ou faible
- motif : 20 mots au plus

**Bloc 2, lettres.** Un second bloc de code CSV. Choisis pour chaque parti la modalité A, B, C ou D dont le texte est le plus proche de sa position d'ensemble, sans faire de calcul à partir de tes notes :

question;parti;lettre;seconde_lettre;motif

- seconde_lettre : l'autre modalité possible si tu hésites, sinon vide

**Bloc 3, remarques.** Dix lignes au plus : cases les plus fragiles, partis difficiles à situer, défauts de la question, des indicateurs ou des modalités (formulation orientée, position d'un parti absente des quatre réponses, indicateurs qui se recoupent).

Avant de répondre, vérifie que la grille compte bien (nombre d'indicateurs × 13) lignes et que le signe de O correspond au sens des côtés + et −. Si la réponse est trop longue, arrête-toi à la fin d'un indicateur et attends que j'écrive « continue ».
