# Q5, synthèse des quatre contre-expertises (27/12/2026)

**Appliqué à la version alternative le 27/12/2026 : les 13 positions en gras, les 4 réponses reformulées et 15 notes de moyens.** `positions.csv` n'est pas modifié. Réponses : `Q5_claude_code.csv`, `Q5_claude_conversation.csv`, `Q5_chatgpt.csv`, `Q5_gemini.csv`.
Échelle : A = −2, B = −1, C = 1, D = 2.

| Accord avec nos positions (52 cases) | Même note | Même côté | Kappa |
|---|---|---|---|
| Claude Code | 43 | 48 | 0,94 |
| Claude en conversation | 39 | 48 | 0,91 |
| ChatGPT (gratuit) | 37 | 49 | 0,88 |
| Gemini (gratuit) | 40 | 47 | 0,90 |

## Positions en désaccord

| Case | Nous | Code | Conv. | GPT | Gemini | Proposé | Motif et sources |
|---|---|---|---|---|---|---|---|
| Q5.1 LFI | A | A | A | B | A | A | Travailleurs, étudiants et parents (P1486, P1855) ; réponse A reformulée |
| Q5.1 PCF | A | B | B | B | B | A | Travailleurs et familles d'enfants scolarisés (P532), même périmètre que ECO |
| Q5.1 ECO | B | A | A | B | B | **A** | « Large politique de régularisation » (P1857) |
| Q5.1 LFH | C | B | B | B | C | **B** | Régularisation au cas par cas, solde positif et maîtrisé (P1851) |
| Q5.1 HOR | C | C | D | C | C | C | Quotas, régularisation au cas par cas (P1853) |
| Q5.2 LO | A | A | A | B | A | A | « La naissance en France devrait suffire » (P2030, relevé) |
| Q5.2 LFI | A | A | A | B | A | A | Droit du sol « intégral » (P323, P624) |
| Q5.2 PCF | A | B | B | B | A | **B** | Refuse la remise en cause du droit actuel (P532, P2124, P2125) |
| Q5.2 ECO | B | B | B | B | A | **A** | « Garanti de manière intégrale » (P1857), extrait absent du dossier |
| Q5.2 LFH | C | B | B | B | B | **B** | « Profondément attachés au droit du sol » (P1851) |
| Q5.2 REN | C | B | C | C | B | **B**, fragile | « Nous ne changerons pas les conditions » (P1852, candidat, 2026) contre un relevé de 2025 (P2063) |
| Q5.2 NE | D | C | C | C | D | **C** | Fin de l'automaticité, pas suppression (P1663) |
| Q5.3 PP | A | A | B | B | B | A | Vote local des étrangers extra-communautaires (P535), extrait absent du dossier |
| Q5.3 REN | B | B | C | B | C | B | Sénateurs contre le délai d'un an (P2118) ; décret de 2024 plus strict (P518) |
| Q5.3 LR | D | C | C | C | D | **C** | Cinq ans de séjour et de travail (P1524) |
| Q5.3 DLF | D | D | C | C | D | **C**, à vérifier | Cinq ans de résidence (P1390, P78, P161) ; suppression aussi écrite dans P161 |
| Q5.4 HOR | C | B | B | B | B | **B** | Pas d'interdiction, même pour les mineures (P1887) |
| Q5.4 LR | D | D | C | C | C | **C** | Cas ciblés, refus dans la rue (P1888, P1889) |
| Q5.4 NE | D | D | D | C | C | **C** | Université, plages, sorties scolaires (P357, P617) |
| Q5.4 DLF | D | D | D | C | D | **C** | Tous les signes, mais dans le seul service public (P161, P2038) |
| Q5.3 NE | C | C | C | C | D | C | Cinq ans de résidence (P1663, P1072) ; Gemini s'appuie sur l'AME, hors sujet ici |
| Q5.4 LO | B | B | B | B | D | B | Gemini s'appuie sur un texte de 2003 ; interdiction jugée « révoltante » en 2026 (P1155) |
| Q5.4 ECO | A | A | A | A | B | A | Droit de porter des signes visibles (P1886) |

Les 13 corrections (en gras) ne changent pas avec l'avis de Gemini. Les quatre avis sont unanimes sur 32 cases, dont 29
identiques aux nôtres ; les 3 autres sont PCF en Q5.1, LFH en Q5.2 et HOR en Q5.4.

**Poids de Gemini : réduit sur Q5.3.** Il classe LR et DLF en D en citant « cinq ans », qui est la réponse C, et note REN et NE d'après
l'AME, qui concerne les sans-papiers et non les étrangers en situation régulière.

## Réponses reformulées

- Q5.1 A : « Régulariser largement les sans-papiers : travailleurs, familles, étudiants »
- Q5.1 B : « Régulariser seulement ceux qui travaillent, sous conditions »
- Q5.4 C : « Oui, dans certains cas : mineures, université, sport ou services publics »
- Q5.4 D : « Oui, dans tout l'espace public, y compris la rue »

## Moyens

Note majoritaire des quatre avis, la nôtre en cas d'égalité : 15 notes changées, détail dans `../moyens_revus.csv`. Deux notes
sont gardées contre la majorité : REN en Q5.2 (ne veut pas changer les conditions, P1852) et DLF en Q5.3 (simple condition de cinq
ans, P1390, comme NE).

## Citations

- Claude Code et Claude en conversation : 49 sur 49 retrouvées dans la base, chacun.
- ChatGPT : 47 citations tirées de la base, toutes réelles. P1390 est coupée par un numéro de page ; celle de PP en Q5.4 vient de P400
  et non de P1871 (mauvais identifiant), et c'est le résumé d'un comparateur, pas une phrase du candidat.
- Gemini : 50 sur 52 mot pour mot ; P1390 est exacte (même coupure), P1853 (HOR, Q5.2) est légèrement modifiée.
- Citations du web : P1155 est légèrement modifiée, Poliscope est exacte ; AFP et TelQuel sont bloquées, donc non vérifiées.

## Pour les prochains dossiers

- Retirer les extraits sur l'AME de Q5.3 : ils ont faussé plusieurs notes.
- Ajouter les citations déjà vérifiées (`citations.csv`), car des extraits décisifs manquaient (ECO en Q5.2, PCF en Q5.1, PP en Q5.3).
- Signaler dans le prompt que les déclarations anciennes ne comptent qu'à défaut de position récente.
