Tu réalises une contre-expertise indépendante : situer 13 partis français sur un thème de politique publique, à partir de sources. Un premier codage existe, je ne te le montre pas pour ne pas t'influencer. N'en cherche pas les résultats et n'utilise aucun classement déjà fait de ces partis, sauf comme piste vers une source d'origine. Nous sommes fin décembre 2026.

Le fichier joint contient un seul thème : le droit en vigueur, l'axe, les indicateurs et des extraits de sources par parti. Chaque indicateur est une question à quatre réponses, celles que le public verra. Les extraits ont été choisis automatiquement : certains sont hors sujet, d'autres rapportent les propos d'un adversaire ou ceux d'un autre parti. Vérifie toujours qui parle, de quoi et de qui il est question. Ils ne sont pas complets : l'absence d'un extrait ne prouve pas l'absence de position.

## Ce que tu notes

Pour chaque indicateur et chaque parti, deux notes sur la même échelle : -2, -1, 1 ou 2. Il n'y a pas de 0.

**Position : ce que le parti veut.** C'est la réponse du fichier la plus proche de sa position (A = -2, B = -1, C = 1, D = 2).
- -2 : rupture à gauche avec le cadre actuel, ou position la plus à gauche
- -1 : statu quo progressiste, ou changement modéré s'il existe une position plus à gauche
- 1 : statu quo conservateur, ou changement modéré s'il existe une position plus à droite
- 2 : rupture à droite avec le cadre actuel, ou position la plus à droite

**Moyens : l'outil proposé pour y arriver** (Constitution, loi, budget, interdiction, incitation).
- -2 : moyens en rupture à gauche avec le cadre actuel, ou moyens les plus à gauche
- -1 : moyens actuels gardés dans un sens progressiste, ou changement modéré s'il existe des moyens plus à gauche
- 1 : moyens actuels gardés dans un sens conservateur, ou changement modéré s'il existe des moyens plus à droite
- 2 : moyens en rupture à droite avec le cadre actuel, ou moyens les plus à droite

« Le plus à gauche » et « le plus à droite » se jugent en comparant les 13 partis sur l'indicateur. Sur la défense, l'Europe et le commerce, lis « vers la réponse A » et « vers la réponse D » : ces axes ne vont pas de la gauche à la droite.

## Règles

1. Travaille indicateur par indicateur : lis les 13 partis, puis note-les ensemble, pour garder la même échelle.
2. Avant d'écrire une note, relis le texte de la réponse choisie : il doit décrire la mesure que tu cites. Deux partis qui proposent la même mesure ont la même note de position.
3. L'extrait doit porter sur le sujet exact de la question et sur les mêmes personnes. Une mesure voisine (autre public, autre dispositif) ne suffit pas.
4. Compare chaque mesure au droit en vigueur du fichier, pas à l'image du parti. Ne déduis jamais une note de sa place supposée sur l'axe gauche-droite.
5. Si un parti défend le maintien d'une règle, regarde qui veut la changer aujourd'hui. Si seul le camp de droite veut la changer, ce maintien est du côté gauche, et inversement.
6. Note les moyens à part : un parti peut vouloir une rupture avec des moyens modérés. Sans mesure précise, note -1 ou 1 selon le sens de la position.
7. Si aucune des quatre réponses ne convient, choisis la plus proche et écris « réponse manquante » au début du motif.
8. Ordre des preuves : programme publié pour 2027, déclaration datée du candidat, déclaration d'un responsable du parti, vote de ses élus, puis déduction. Une position récente prime toujours sur une ancienne : une source d'avant 2025 ne sert que s'il n'y a rien de plus récent, et tu écris alors son année dans le motif. Un organe de parti adverse ou un média militant ne suffit jamais seul.
9. Lis d'abord les extraits. S'ils ne suffisent pas, cherche sur le web et donne l'adresse exacte de la page. Si tu n'as pas accès au web, dis-le et continue.
10. Remplis toutes les cases. Sans source, donne la note la plus probable, avec la nature « déduite », la confiance « faible » et ton raisonnement en motif.
11. Une citation est copiée mot pour mot, 30 mots au plus. N'invente ni citation, ni source, ni adresse, et vérifie que l'identifiant est bien celui de l'extrait. Sans citation, laisse la case vide. L'intitulé d'un questionnaire, le résumé d'un comparateur ou la phrase d'un journaliste ne sont pas les mots du parti : dans ce cas, écris la nature « rapportée ».
12. Reste neutre : décris les mesures, ne les juge pas.

## Ce que tu réponds

**Bloc 1, grille.** Un bloc de code CSV, séparateur point-virgule, textes entre guillemets doubles, sans guillemets doubles à l'intérieur, une ligne par indicateur et par parti, dans l'ordre des indicateurs puis LO, LFI, PCF, ECO, PP, LFH, REN, HOR, LR, NE, DLF, RN, REC :

question;indicateur;parti;position;moyens;nature;source;citation;confiance;motif

- question : le code du thème (par exemple Q5) ; indicateur : 1, 2, 3…
- position et moyens : -2, -1, 1 ou 2
- nature : programme, déclaration, vote, rapportée ou déduite
- source : identifiant du fichier (P123, R05) ou adresse web complète
- confiance : haute, moyenne ou faible
- motif : 20 mots au plus

**Bloc 2, remarques.** Dix lignes au plus : cases les plus fragiles, partis difficiles à situer, défauts des questions et des réponses (formulation orientée, position d'un parti absente des quatre réponses, réponses qui se recoupent ou ne forment pas une progression de A à D).

Avant de répondre, vérifie que la grille compte bien (nombre d'indicateurs × 13) lignes et que chaque note de position correspond à la réponse choisie. Si la réponse est trop longue, arrête-toi à la fin d'un indicateur, dis lesquels il reste à faire et attends que j'écrive « continue ».
