# Méthodologie de la Cartographie politique

Ce document justifie les choix de conception du questionnaire et des calculs. Les références
(codes `L..`, `R..`, `P..`) renvoient à `donnees/sources.csv` ; la justification de chaque
position de parti est dans `NOTICE_CODAGE.md`.

## 1. Le questionnaire

### 1.1 Principes

- **Questions à fort pouvoir discriminant.** La littérature sur les tests de positionnement
  (*voting advice applications*) montre que le choix des questions détermine largement le
  résultat (Walgrave et al. 2009, L01 ; Lefevere et Walgrave 2014, L02). Chaque question
  retenue doit donc (1) porter sur un enjeu où les partis se distinguent réellement, (2) être
  compréhensible sans connaissances techniques et (3) ne pas doubler une autre question.
- **Modalités idéal-typiques.** Chaque réponse décrit une position type construite à partir des
  programmes (et non une échelle « pour / contre »). Les modalités sont ordonnées d'un pôle à
  l'autre de l'axe du thème. Quatre modalités par question : c'est le meilleur compromis entre
  finesse et lisibilité sur smartphone, et la réalité des positions l'a permis partout.
- **Classement par les moyens plutôt que par les buts.** Pour toutes les questions, les
  modalités vont de la rupture à gauche (A) à la rupture à droite (D), en passant par la réforme
  progressiste (B) et le statu quo conservateur (C). Le mécanisme est détaillé en 1.4.
- **Thèmes inchangés** : Économie et social, Sociétal et culturel, Écologie, Régalien,
  International.

### 1.2 Révision des questions (15 → 16, puis fusion en 15, puis 14, puis 15, puis 16 questions)

| Décision | Question | Raison |
|---|---|---|
| Ajoutée | Retraites (Q2) | Enjeu le plus clivant de 2023-2027 (60, 62, 64-65 ans, points) et très compréhensible (R01). |
| Révisée | Retraites (Q2) | La question combine désormais trois indicateurs : âge de départ, financement (répartition seule, socle de répartition avec capitalisation complémentaire, capitalisation obligatoire comme pilier) et mécanismes d'ajustement (décote, pénibilité, points, espérance de vie). Le financement des dépenses publiques reste traité par Q3. Recodage : RN de B à C (pilier de capitalisation obligatoire, P35-P36), ECO de A/B à B ; sources ajoutées pour LO, PCF, PP, LFH, NE et REC (P37-P45). Une version à 5 modalités a été écartée : en réservant le pôle à REC, elle rapprochait HOR, LR et NE du centre et modifiait trois familles. |
| Renommée | Sécurité sociale (Q2) | Titre de la question retraites renommé « Sécurité sociale ». |
| Recodée | Sécurité sociale (Q2) | Notation par trois indicateurs (âge et durée, financement, calcul et ajustements) selon la section 1.4, avec pour cadre de référence la trajectoire légale à 64 ans (suspendue par la LFSS 2026, non abrogée). Recodage : DLF de B à C (fonds souverain de capitalisation en complément de la répartition) ; PP confirmé en B (répartition seule, rééquilibrage fiscal) ; Horizons en D, cas limite. Sources ajoutées P118-P127. |
| Remplacée | Impôts des plus riches → Financement du budget (Q1) | La question porte désormais sur la répartition de toute la charge fiscale (patrimoine, revenus du capital, revenus du travail, consommation), avec pour finalité revendiquée soit la consommation (A, B), soit l'investissement privé (C, D). Quatre indicateurs, notés selon la section 1.4. Recodage : ECO de A/B à A, LFH de A/B à C, DLF de B à C, RN de B/C à C, LR de C/D à D ; fin des positions intermédiaires. Sources ajoutées P107-P110. |
| Remplacée | Dépenses publiques et dette → Intervention de l'État (Q3) | Périmètre du public et du privé : infrastructures de transport, banques et épargne, entreprises publiques, gestion des services (régie ou délégation). Quatre indicateurs, notés selon la section 1.4. LFH en C (S = +1,33, cas limite). Sources ajoutées P111-P117. |
| Renommées | Fiscalité (Q1), Retraite (Q2) | « Financement du budget » devient « Fiscalité » et « Sécurité sociale » devient « Retraite » : titres plus directs pour le thème Économie (Travail, Retraite, Intervention de l'État, Fiscalité). |
| Remplacée | Culture et audiovisuel public → Médias et information (Q8) | La question porte désormais sur l'information : audiovisuel public, propriété des médias et concentration, aides à la presse, gouvernance éditoriale et régulation. Le volet culture (intermittence, patrimoine) est retiré. Quatre indicateurs, notés selon la section 1.4. Recodage : ECO de A à B, PP de A/B à B, REN et HOR de B à C, LR de B/C à C, NE de C à D (cas limite) ; fin des positions intermédiaires. Sources ajoutées P128-P141. |
| Révisée | Immigration (Q5) | Quatre indicateurs (entrée, séjour et éloignement ; nationalité ; égalité des droits ; intégration et laïcité), notés selon la section 1.4. Cadre de référence : loi de 2024 dans sa version issue de la décision du Conseil constitutionnel (regroupement familial à 18 mois, pas de condition générale de résidence pour les prestations). Libellés réécrits. Recodage : ECO de A à B, LFH de B/C à C, LR de C/D à D ; fin des positions intermédiaires. Sources ajoutées P142-P162. |
| Retirée | Laïcité et voile (Q6) | La laïcité est désormais portée par l'indicateur 4 de Q5 (modèle d'intégration, laïcité et identité nationale) : garder Q6 aurait compté deux fois le même sujet. Les numéros des autres questions sont conservés ; le questionnaire passe à 14 questions. |
| Remplacée | Droits et mœurs → Famille et bioéthique (Q7) | Quatre indicateurs (bioéthique : PMA et GPA ; droits LGBTQI+ et état civil ; droits des femmes, IVG et violences ; égalité professionnelle et modèles familiaux), notés selon la section 1.4. Cadre corrigé : congé supplémentaire de naissance en vigueur depuis le 1er juillet 2026 (LFSS 2026). Recodage : PCF en B (cas limite, base commune du 40e Congrès : ni congé menstruel ni sanctions salariales), ECO de A à B, LFH et REN de B à C, HOR de B/C à C, DLF de C à D ; LR en C (moratoire sur les lois sociétales, sans abrogation écrite de la PMA de 2021). Sources ajoutées P163-P181. |
| Ajoutée | Culture (Q6) | Mesure la dimension culturelle du clivage gauche-droite, à la demande de l'utilisateur. Quatre indicateurs (héritage et identité ; arbitrage budgétaire entre création et patrimoine ; œuvres à thèmes critiques ; langue), notés selon la section 1.4, avec un étalonnage par pôle (le ±3 de chaque indicateur est la proposition la plus avancée de chaque camp). Classement : LFI en A ; ECO, PCF, LO, PP et LFH en B ; REN et HOR en C ; LR, NE, RN, DLF et REC en D. Cas limites : LFH (B) et LR (D). L'école, d'abord retenue comme troisième indicateur, relèvera d'une autre question. Sources ajoutées P210-P555. Le questionnaire repasse à 15 questions. |
| Reformulée | Immigration (Q5) | Libellé de B réécrit pour mieux le distinguer de A : « Régulariser sur critères (travail, ancienneté), autoriser les demandeurs d'asile à travailler, proposer des cours de français » (A garde la régularisation générale, le droit du sol dès la naissance et le droit de vote local). Codage inchangé. |
| Ajoutée | Échelle de notation (toutes les questions) | 26 décembre 2026 : échelle −2, −1, 1, 2 pour les positions et pour les moyens (§ 1.4), identique aux quatre réponses montrées au répondant. Les 68 indicateurs sont recodés dans la version alternative ; aucune lettre de `positions.csv` modifiée. |
| Notes revues | Immigration (Q5), Prisons et sanctions (Q11) | 26 décembre 2026, RN, lettres inchangées (D). Q5 : nationalité de 2 / −2 à 3 / −3 (suppression du droit du sol, même mesure que LR) ; intégration et laïcité de 1 / −1 à 2 / −2 (interdiction progressive du voile dans l'espace public, P1866). Q11 : exécution de 2 / −2 à 3 / −3 (« supprimer toute possibilité de réduction et d'aménagements de peine », P778, comme REC). Q13 relue sans changement. |
| Révisée | Sécurité (Q12) | Remplace « Police et surveillance ». Question : « Quelle priorité pour la sécurité ? ». Trois indicateurs pondérés (doctrine et moyens 1, usage de la force 1, surveillance 0,75) et un ajustement pour le contrôle de la police (IGPN), notés selon la section 1.4 au cadre du 20 décembre 2026 (présomption d'usage légitime de l'arme et loi Ripost en vigueur). Classement : LO, LFI et ECO en A ; PCF et PP en B ; LFH, REN et HOR en C ; NE, DLF, LR, REC et RN en D. Fin des positions intermédiaires (PCF, ECO, REN, HOR, NE). Sources ajoutées P556-P851. |
| Révisée | Prisons et sanctions (Q11) | Question : « Comment la justice doit-elle sanctionner la délinquance ? ». Cinq indicateurs pondérés (réponse pénale et alternatives 1 ; sévérité des peines 1 ; exécution et aménagements 0,5 ; prison et détention 0,75 ; mineurs 1), notés selon la section 1.4 au cadre du 20 décembre 2026, avec un étalonnage par pôle de M et de O. Classement par type de levier : A (interdire les courtes peines, fermer des prisons) pour LO et LFI ; B (plafond de détenus, alternatives) pour ECO, PCF et PP ; C (faire exécuter les peines prononcées) pour LFH et REN ; D (durcir le barème, construire des places) pour HOR, NE, DLF, LR, RN et REC. Fin des positions intermédiaires (LFI, REN). PP reste en B par un ajustement de +0,5. Sources ajoutées P857-P1026. |
| Révisée | Exécutif et Justice (Q13) | Remplace « Juges et État de droit ». Question : « Quel équilibre entre exécutif et justice ? ». Quatre indicateurs pondérés (parquet 1 ; juges constitutionnels et européens 1 ; statut des magistrats 0,75 ; pouvoirs d'exception 1), notés selon la section 1.4 au cadre du 20 décembre 2026, avec des imputations appuyées sur des votes de groupe (Sénat et Assemblée). Classement sans singleton (classification hiérarchique, lien complet) : LO, LFI et ECO en A ; LFH, PCF et PP en B ; REN et HOR en C ; NE, DLF, RN, REC et LR en D. Fin des positions intermédiaires (PCF, PP) ; LO codé par imputation. Sources ajoutées P1027-P1121. |
| Ajoutée | Éducation (Q16) | Thème régalien. Question : « Quelles priorités pour la politique éducative ? ». Mesure l'opposition entre une école ouverte et égalitaire et une école d'autorité et de sélection. Quatre indicateurs pondérés (autorité et discipline 1 ; sélection et orientation 1 ; mixité et école privée 1 ; contenus et transmission 0,75, recoupement avec Q6 et Q7), notés au cadre du 20 décembre 2026. Charges croisées : 0,5 sur l'axe sociétal, 0,25 sur l'axe économique. Découpage de Jenks sur S, sans singleton : LO, LFI et ECO en A ; PCF, PP et LFH en B ; REN et HOR en C ; RN, NE, REC, LR et DLF en D. Sources ajoutées P1122-P1136. |
| Révisée | Mix énergétique (Q9) | Remplace « Transition écologique et énergie » : Q9 ne garde que le volet énergie ; le rôle de l'État dans la transition (Q10) et son financement (Q17) deviennent des questions distinctes. Question : « Quel mix énergétique pour la France ? ». Quatre indicateurs pondérés (nucléaire 1 ; renouvelables 1 ; sobriété et consommation 0,75 ; sortie des fossiles 0,75), notés au cadre du 20 décembre 2026 (PPE3). Nationalisations et marché de l'électricité renvoyés à Q17. Découpage de Jenks sur S, sans singleton : ECO et LFI en A ; LO, PP, LFH, REN et PCF en B ; HOR, LR et NE en C ; DLF, RN et REC en D. Positions intermédiaires supprimées. Sources ajoutées P1137-P1156. |
| Remplacée | Agriculture et pesticides → Rôle de l'État dans la transition (Q10) | Les pesticides et les normes agricoles deviennent un indicateur d'une question plus large : « Quel rôle pour l'État dans la transition écologique ? ». Cinq indicateurs pondérés (planification et objectifs 1 ; normes sur les entreprises et l'agriculture 1 ; modes de vie et consommation 1 ; climat face au pouvoir d'achat 0,75 ; qui paie, pollueurs et grandes fortunes 0,75), notés au cadre du 20 décembre 2026 (loi d'urgence agricole promulguée le 18 août 2026, ZFE et ZAN maintenus par la décision du 21 mai 2026). Charges croisées : 0,5 sur l'axe sociétal et 0,5 sur l'axe économique. Classement sans singleton par k-médoïdes : ECO et LFI en A ; LO, PCF, PP et LFH en B ; REN, HOR et DLF en C ; LR, NE, RN et REC en D. Positions intermédiaires supprimées. Sources ajoutées P1157-P1180. |
| Fusionnée dans Q10 | Financement de la transition | Question envisagée en Q17 (qui paie, investissement public, taxes sur les usages polluants, aides aux ménages), codée puis écartée : son classement recoupait celui de Q10 (corrélation de rang 0,97, onze partis sur treize dans la même modalité ; 0,86 avec Q1). Seul l'indicateur « qui paie » est repris dans Q10 (poids 0,75) ; les libellés de Q10 sont inchangés. Avec lui, Ward, Jenks et k-médoïdes donnent le même découpage. Sources P1181-P1188. |
| Révisée | Union européenne (Q15) | Question inchangée : « Quel avenir pour la France dans l'Union européenne ? ». Quatre indicateurs pondérés (traités et règles communes 1 ; primauté du droit 0,75, recoupe Q13 ; décisions et élargissement 1 ; budget et dette communs 1, hors défense renvoyée à Q14), notés au cadre du 20 décembre 2026. Libellés A et B réécrits : A = sortir de l'UE ou la réduire à une coopération entre nations ; B = renégocier les traités et suspendre les règles qui bloquent. Découpage de Jenks, confirmé par les k-médoïdes : DLF, RN et REC en A ; LO, LFI, PCF, LR et NE en B ; LFH et HOR en C ; ECO, PP et REN en D. LO arrimée à LFI par convention pour cette question. Positions intermédiaires supprimées. Sources ajoutées P1228-P1333. |
| Révisée | Défense et alliances (Q14) | Question reformulée : « Quelles priorités pour la France dans les alliances militaires ? ». Quatre indicateurs pondérés (OTAN 1 ; défense européenne 1 ; effort militaire 0,75 ; Ukraine et Russie 0,75), notés au cadre du 20 décembre 2026. Libellés réécrits : A = sortir de l'OTAN sans augmenter le budget militaire ; B = quitter le commandement intégré et garder une défense nationale ; C = défense européenne commune et soutien armé à l'Ukraine ; D = rester pleinement dans l'OTAN et réarmer. K-médoïdes : LO, LFI, PCF en A ; DLF, RN, REC en B ; ECO, PP, LFH, REN en C ; HOR, LR, NE en D. Positions intermédiaires supprimées. Sources ajoutées P1334-P1389. |
| Ajoutée | Politique commerciale (Q17) | Thème international. Question : « Quelle politique commerciale pour la France ? ». Quatre indicateurs pondérés (accords en vigueur, CETA et Mercosur, 0,75 ; nouveaux accords, Mexique et Indonésie, 1 ; barrières aux frontières 1 ; principe affiché 0,75, en trois degrés : refus a priori, accords sous conditions, libre-échange assumé), notés au cadre du 21 décembre 2026, avec les votes du Parlement européen, de l'Assemblée (CETA 2019, Mercosur 2024-2025) et du Sénat (CETA 2024). Découpage commun aux cinq algorithmes (Ward, lien moyen, lien complet, Jenks, k-médoïdes) : LO, LFI, PCF, DLF, REC, RN en A ; ECO, PP, LFH en B ; LR, NE en C ; REN, HOR en D. Première application de la clause « position révolutionnaire » (LO, sans arrimage à LFI). Sources ajoutées P1434-P1690. |
| Révisée | Travail (Q4) | Indicateur principal : pouvoir des salariés face à celui des employeurs. Les sous-indicateurs sont regroupés en trois blocs corrélés : cotisations sociales (hausse ou baisse) et durée du travail ; règles du contrat (CDI, licenciement, place de l'accord d'entreprise face au code du travail) ; assurance chômage. Le SMIC est retiré : une hausse du SMIC se défend aussi bien par une hausse des cotisations patronales que par une baisse des prélèvements sur les salaires, et ne permet donc pas de classer. Classement en quatre groupes : rupture à gauche (LO, LFI, PCF : A), réforme progressiste (ECO, PP, LFH : B), statu quo conservateur (REN, HOR, DLF, RN : C), rupture à droite (LR, NE, REC : D). Recodage : HOR de D à C (35 heures légales, CDI et règles de licenciement maintenus, P71), DLF et RN de B à C (baisse ou exonération de cotisations, 35 heures maintenues, P78, P80) ; ECO, LFH et REC confirmés ; sources ajoutées P46-P106. Puis notation par quatre indicateurs thématiques (temps de travail ; contrats et licenciement ; hiérarchie des normes et négociation salariale ; assurance chômage), méthode de 0 à 3 et rapport de force de −3 à +3 (section 1.4) : classement inchangé. |
| Ajoutée | Laïcité et voile (Q6) | Sépare nettement gauche, centre, droite et droite nationale (P01-P08). |
| Ajoutée, puis fusionnée dans Q9 | Énergie | Distingue des partis proches sur d'autres sujets : PCF (pro-nucléaire) / LFI, RN / LR (éolien) (R05). Mais l'énergie était largement déterminée par la position sur la transition écologique (corrélation de rang des codages des partis : 0,96) : elle devient le détail des modalités de Q9, désormais « Transition écologique et énergie ». La nuance RN / LR (démantèlement des éoliennes ou simple arrêt des subventions) reste portée par la différence entre D et C. |
| Ajoutée | Agriculture et pesticides (Q10) | Enjeu documenté par des votes nominatifs (loi Duplomb, P28). |
| Fusionnées | Audiovisuel public + création culturelle → Q8 | La question de l'audiovisuel seule était moins informative ; la fusion garde l'enjeu le plus clivant (privatisation). |
| Fusionnées | Modalités D et E de la transition écologique (Q9) | Les deux modalités se recoupaient (déréglementation, du RN à Nouvelle Énergie). |
| Retirée | Capitalisme et nationalisations | Redondante avec la fiscalité ; le RN (renationalisation des autoroutes) brouillait l'axe. |
| Retirée | Institutions (VIe République, RIC) | Le RIC est défendu à la fois par LFI et le RN : clivage transversal, peu discriminant ; positions mal documentées pour plusieurs partis. Le référendum « contre les juges » est conservé dans Q13. |
| Non retenue | Libre-échange (Mercosur) | Quasi-unanimité contre l'accord UE-Mercosur : résolution d'opposition adoptée par 244 voix contre 1 à l'Assemblée (nov. 2025). Pas de pouvoir discriminant. |
| Non retenue | Ukraine | Retirée à votre demande ; le soutien à l'Ukraine figure dans le détail de Q14. |

### 1.3 Règles d'expérience utilisateur (smartphone)

Avis de l'expert UX, appliqué et contrôlé par `scripts/valider.py` :

- **Longueurs.** Question ≤ 120 caractères (3 lignes sur un écran de 360 px) ; libellé de
  réponse ≤ 130 caractères (2 à 3 lignes). Pas de réduction de la taille de police sous 15 px :
  la lisibilité prime sur la compacité.
- **Formulation.** Une seule idée par réponse, des exemples concrets plutôt que du jargon
  (« ISF », « EPR », « CEDH » expliqués dans le détail), des formulations neutres et de
  longueur comparable pour ne favoriser aucune réponse (Van Camp et al., L10).
- **« Plus de précisions » : idée validée, avec un ajustement.** Un déroulant *dans* chaque
  carte de réponse crée deux zones tactiles imbriquées : toucher « plus » sélectionne aussi la
  réponse, une erreur fréquente sur mobile. Le déroulant est donc placé **une fois sous les
  réponses** et détaille les quatre modalités. Un seul geste, aucune sélection accidentelle.
- **Durée.** 14 questions, environ 5 minutes, avec barre de progression et nom du thème. La
  longueur du questionnaire est une cause connue de fatigue et d'abandon dans ces outils, au point
  que certains (Smartvote) proposent une version courte (Bachmann et al. 2024, L14).
- **Lien questions-résultats.** La page Résultats montre les 3 points d'accord et de désaccord
  avec le parti le plus proche ; la page de chaque parti explique son codage (« Pourquoi ce
  codage ? »).

### 1.4 Règle de classement des modalités

**Quatre modalités graduées**, de la rupture à gauche (A) à la rupture à droite (D) :

| Modalité | Groupe | Logique |
|---|---|---|
| A | Rupture à gauche | Basculement complet du cadre vers le pôle A |
| B | Réforme progressiste | Rééquilibrage institutionnel ou conventionnel vers le pôle A, dans le cadre |
| C | Statu quo conservateur | Conservation du cadre actuel, inflexions limitées dans un sens ou dans l'autre |
| D | Rupture à droite | Changement structurel du cadre vers le pôle D |

**Échelle de notation : −2, −1, 1, 2.** Décision de l'utilisateur du 26/12/2026. Chaque mesure reçoit
deux notes sur la même échelle : une pour la **position** (ce que le parti veut) et une pour les
**moyens** (l'outil qu'il propose pour y arriver : loi, Constitution, budget, interdiction,
incitation). Il n'y a pas de 0.

| Note | Position | Moyens |
|---|---|---|
| −2 | Rupture à gauche avec le cadre actuel, ou position la plus à gauche | Moyens en rupture à gauche avec le cadre actuel, ou moyens les plus à gauche |
| −1 | Statu quo progressiste sur une mesure, ou changement modéré s'il existe une position plus à gauche | Moyens actuels gardés dans un sens progressiste, ou changement modéré des moyens s'il existe des moyens plus à gauche |
| 1 | Statu quo conservateur sur une mesure, ou changement modéré s'il existe une position plus à droite | Moyens actuels gardés dans un sens conservateur, ou changement modéré des moyens s'il existe des moyens plus à droite |
| 2 | Rupture à droite avec le cadre actuel, ou position la plus à droite | Moyens en rupture à droite avec le cadre actuel, ou moyens les plus à droite |

- **L'échelle est celle des réponses montrées au répondant.** Chaque indicateur est une question à
  quatre réponses : A = −2, B = −1, C = 1, D = 2. La note de position d'un parti est la réponse
  qui correspond à sa position ; le répondant est noté de la même façon.
- **Cadre actuel** : le droit en vigueur, décrit pour chaque question.
- **La plus à gauche, la plus à droite** : par comparaison entre les 13 partis, sur la mesure notée.
  Les deux réponses extrêmes valent donc toujours −2 et 2. Un statu quo vaut ±1, sauf si aucun
  parti ne va plus loin de ce côté : il vaut alors ±2.
- **Moyens** : ils ne changent pas la réponse attribuée au parti. Ils ne sont pas demandés au
  répondant. Ils peuvent être du côté opposé à la position si les sources le montrent.
- **Score** : moyenne des deux notes, puis moyenne pondérée des indicateurs de la question. Il range
  les partis, sans remplacer la réponse attribuée.
- **Défense, Europe et commerce (Q14, Q15, Q17)** : les pôles ne vont pas de la gauche à la droite ;
  « à gauche » se lit « vers la réponse A » et « à droite » « vers la réponse D ».
- **Clause « position révolutionnaire »** : LO reçoit −2 (réponse A) sur les questions où elle
  s'applique.
- **Fichiers** : notes dans `donnees_alt/notes_echelle.csv` (`scripts_alt/coder_echelle.py`), document
  lisible dans `notice/classification_echelle.odt`. Les moyens sont, pour l'instant, convertis de
  l'ancienne note M : 2 pour une rupture (M = 3) ou pour les moyens les plus avancés de ce côté,
  1 sinon. Ils restent à relire.
- **Portée** : version alternative. Les tableaux d'exemples ci-dessous, les scores S et les lettres de
  `positions.csv`, utilisés par l'application actuelle, restent dans l'ancienne notation (M de 0 à
  3, O de −3 à +3). Attention au signe : + y désigne le pôle A, alors que A est négatif ici.

Les paragraphes suivants décrivent l'ancienne notation, encore utilisée par les positions actuelles.

**Indicateurs thématiques.** Chaque question est découpée en 3 à 5 domaines, confirmés avant le
codage. Pour Q4 : (1) temps de travail (durée légale, 32 heures, dépassement par accord,
heures supplémentaires) ; (2) contrats et licenciement (CDI, contrats courts, licenciement
économique, recours prud'homal, gouvernance interne : CHSCT, administrateurs salariés) ;
(3) hiérarchie des normes et négociation salariale (loi, branche, entreprise, paritarisme ; loi
El Khomri de 2016 et ordonnances de 2017 ; SMIC, indexation, minima de branche) ; (4) assurance
chômage (durée, conditions, obligation d'activité, garantie d'emploi, sécurité sociale
professionnelle).

**Deux notes par indicateur.**

- **Méthode M (0 à 3)** : radicalité institutionnelle de l'outil par rapport au droit en vigueur
  (0 aucun changement législatif ; 1 ajustement ciblé ; 2 refonte législative large ; 3 rupture
  constitutionnelle, abrogation totale ou interdiction directe).
- **Objectif O (−3 à +3)** : direction et ampleur du basculement voulu sur l'axe de la question.
  Pour Q4, l'axe est le rapport de force voulu entre travailleurs (+3) et employeurs (−3), et non
  plus la seule distance juridique au statu quo. O mesure à quel point la règle proposée modifie
  le pouvoir de négociation réel d'un salarié face à un employeur, par trois leviers juridiques :
  le coût de sortie de l'emploi (revenu garanti hors emploi, recours prud'homal), le niveau de
  fixation de la norme (loi ou branche, qui protègent les salariés isolés, contre accord
  d'entreprise ou contrat individuel) et le contrôle des décisions économiques et de la rupture
  (interdiction de licencier, veto, sièges au conseil d'administration, contre contrat unique et
  baisse des indemnités).

**Ce que mesure O, et d'où il vient.** M mesure l'outil institutionnel ; O mesure la
radicalité des représentations idéologiques et des valeurs portées par le parti sur l'axe de la
question. Les programmes, mais aussi les prises de position et déclarations des responsables
(discours, tribunes, entretiens, messages sur les réseaux sociaux, datés et sourcés), renseignent
et précisent O, même sans proposition législative. Une déclaration sans mesure donne une note du
type 0 / ±1 : l'outil est nul, l'orientation est lisible (exemples en Q6 : « se débarrasser de la
rente mémorielle », G. Attal, REN 0 / −1 ; défense des œuvres déprogrammées, D. de Villepin, LFH
0 / +1). Un programme publié prime sur une déclaration contraire.

**Indicateur générique « ajustement ».** Chaque question comporte, en plus de ses indicateurs
thématiques, un ajustement d'arbitrage : un point de correction de −1 à +1 (pas de 0,5), **0 par
défaut**, ajouté à Ō avant le calcul du score : S = (Ō + ajustement) × (1 + M̄ / 3), avec
Ō + ajustement borné à ±3. Il n'entre pas dans les moyennes (il ne dilue donc aucun score) et ne
s'applique que sur décision explicite de l'utilisateur, pour tenir compte d'un élément que les
indicateurs ne saisissent pas. Tout ajustement non nul est inscrit dans la justification du parti
(« Ajustement : −0,5 (motif) ») et dans le tableau de la question ; sans mention, il vaut 0.

**Clause « position révolutionnaire » (indicateur binaire R).** Chaque question comporte en outre
un indicateur binaire R : **1** si le parti subordonne la mesure au renversement du système
économique ou rejette le cadre réformiste lui-même (à ce jour : LO), **0** pour tous les autres
partis. Il n'entre pas dans les moyennes. Si R = 1, le score du parti est porté au **maximum des
scores des autres partis du côté du pôle gauche, sans jamais le dépasser** :
S = max(S ; S max des autres partis) ; à égalité, le parti R = 1 est classé le plus à gauche. Si le
pôle gauche de la question est D, la règle est symétrique : S = min(S ; S min des autres). La
modalité se déduit ensuite de ce score par les deux niveaux habituels. La clause ne s'applique
qu'aux questions où les sources du parti montrent cette position et sur décision explicite de
l'utilisateur, question par question ; elle est inscrite dans la justification du parti
(« Clause R : … (motif) ») et dans le tableau de la question (colonne R). Elle ne s'applique pas
quand la position révolutionnaire ne se situe pas sur l'axe de la question (Q17 : LO refuse à la
fois les accords de libre-échange et le protectionnisme). Décision de l'utilisateur du 21/12/2026.

**Mise à jour du 28/12/2026 (décision de l'utilisateur).** La clause s'applique désormais à toutes les
cases vides de LO, Q17 comprise, sauf l'écologie (Q9.1, Q9.2 et Q9.4 restent non classées) : 18
sous-indicateurs. LO y reçoit la position et les moyens les plus proches du pôle A parmi LFI et PCF,
avec la confiance « Faible ». Ces deux partis servent de référence parce que, sur l'international, le
pôle A n'est pas la gauche : sur Q15, il correspond à DLF, et LO refuse la sortie de l'Union.

**Pondération des indicateurs.** Chaque indicateur d'une question porte un poids, **1 par défaut**,
fixé par l'utilisateur pour cette question (par exemple 1 ; 1 ; 0,75 pour doctrine, force,
surveillance). M̄ et Ō sont des moyennes pondérées : M̄ = Σ(poids × M) / Σ(poids des indicateurs
renseignés), et de même pour Ō. Un indicateur sans source (« — ») sort du numérateur et du
dénominateur. Les poids sont identiques pour tous les partis d'une question. Une question sans
poids indiqué garde des poids égaux à 1, donc le calcul des questions déjà révisées ne change
pas tant que l'utilisateur ne fixe pas de poids pour elles. Le script `calcul.py` les lit sur une
ligne `poids: 1 1 0,75`.

**Toujours une position.** Chaque parti reçoit une modalité, selon cet ordre de priorité :
programme sourcé, puis prises de position publiques (y compris réseaux sociaux), sinon imputation
argumentée (vote du groupe parlementaire, déduction logique, corrélation avec les autres positions
du parti). Toute imputation est marquée « * » et justifiée ; la confiance reflète la part
d'imputation.

**Votes parlementaires.** Les scrutins publics (open data de l'Assemblée nationale et du Sénat,
CLAIR.vote) servent à imputer une note quand les sources directes manquent. Un vote de groupe ne
vaut que pour le parti qui forme ce groupe (DR pour LR, RDPI ou EPR pour REN, Écologiste pour ECO,
CRCE-K ou GDR pour le PCF) ; un parti sans groupe propre (PP, LFH, NE, DLF, REC, LO) n'est
renseigné qu'à titre d'indice. Les groupes que CLAIR attribue aux votes anciens sont ceux des
sénateurs aujourd'hui.

**Pas de singleton.** Aucune modalité ne compte un seul parti. Si le classement en laisse un, on
cherche les partis les plus proches de lui (médoïde, distance euclidienne sur les notes M et O
pondérées), puis on compare plusieurs algorithmes de classification en quatre groupes : seuils
naturels de Jenks sur S, classification hiérarchique (Ward, lien moyen, lien complet) sur les
vecteurs de notes, k-médoïdes avec au moins deux partis par groupe. Les découpages possibles sont
soumis à l'utilisateur, qui choisit. Le classement par S est respecté autant que possible ; tout
parti déplacé par rapport aux seuils est un cas limite.

**Un traitement par classification à chaque classement.** Pour chaque question classée, en plus
des seuils sur S, on calcule et on soumet à l'utilisateur les découpages en quatre groupes donnés
par les seuils naturels de Jenks sur S (groupes d'au moins deux partis), la classification
hiérarchique (Ward, lien moyen, lien complet) et les k-médoïdes sur les vecteurs de notes M et O
pondérés (chaque note multipliée par la racine de son poids), avec les distances aux plus proches
voisins des partis disputés. L'utilisateur choisit le découpage ; un test de sensibilité aux poids
des indicateurs l'accompagne.

**Impact des nouvelles sources.** À chaque ajout dans `sources.csv`, les autres questions
concernées par la source sont signalées en une ligne (« impact sur Q5, Q15 »), avec le
changement de note éventuel.

Grille de O pour Q4 :

| O | Palier | Exemples |
|---|---|---|
| +3 | Hégémonie des travailleurs | Contrôle ouvrier, interdiction des licenciements, hausse salariale et réduction horaire imposées par la loi, primauté absolue de la loi et de la branche |
| +2 | Rééquilibrage fort en faveur des salariés | Cogestion significative, sécurisation des parcours, primauté de la branche, encadrement financier de la précarité |
| +1 | Correction ciblée en faveur des salariés | Cadre général maintenu, avec garanties salariales ou maintien de droits contre un durcissement |
| 0 | Statu quo de 2026 | Équilibre issu des ordonnances de 2017, 35 heures, barèmes en vigueur, assurance chômage à 18 mois |
| −1 | Inflexion en faveur de l'employeur | Assouplissement ciblé des plafonds horaires, durcissement modéré de l'indemnisation chômage |
| −2 | Rééquilibrage fort en faveur de l'employeur | Primauté étendue de l'accord d'entreprise sur les horaires, baisse nette de la durée d'indemnisation, allègement des règles d'embauche |
| −3 | Primauté de l'employeur et du marché | Contrat unique sans recours prud'homal, code du travail réduit à 50 principes, liberté contractuelle individuelle |

**Pourquoi une borne à 3.** Le 0 ancre l'échelle sur le droit positif : chaque proposition est un
écart mesurable à l'existant. Trois paliers de chaque côté suffisent à distinguer trois natures
de changement : l'ajustement paramétrique (±1 : un curseur bouge, l'architecture reste), le
rééquilibrage structurel (±2 : les règles du jeu collectif changent sans supprimer le camp
adverse) et le basculement de paradigme (±3 : un mécanisme central est supprimé). Deux niveaux
mêleraient réformistes et partis de rupture ; cinq ou dix créeraient de faux écarts entre des
propositions juridiquement proches. Le ±3 est relatif : il est calibré sur les propositions les
plus radicales effectivement défendues en 2027, pour que l'échelle utilise toute son amplitude.

**Combinaison.** Les notes sont moyennées sur les indicateurs renseignés (M̄, Ō), puis combinées
en une note globale **S = Ō × (1 + M̄ / 3)**, de −6 à +6 : l'objectif donne la direction et
l'ampleur, la méthode l'amplifie (jusqu'à doubler pour des outils de rupture) ; un objectif nul
donne S = 0 quel que soit l'outil.

L'affectation se fait en deux niveaux, le second s'ajoutant au premier sans le remplacer :

1. **Niveau absolu, par seuils fixes sur S**, identiques pour toutes les questions et calibrés sur
   Q4 : A si S ≥ +4 ; B si +1,5 ≤ S < +4 ; C si −2,25 < S < +1,5 ; D si S ≤ −2,25. Ainsi, la
   position d'un parti ne dépend pas de la façon dont les autres partis se sont codés.
   Les seuils ne sont pas symétriques (C va jusqu'à −2,25 à droite et +1,5 à gauche) parce
   que B, réforme de gauche, n'a pas d'équivalent à droite : une réforme de droite reste donc
   plus longtemps dans le statu quo qu'une réforme de gauche. Ce choix, tiré des écarts observés
   sur Q4, est signalé ici pour qu'il soit discuté.
2. **Niveau relatif, entre partis : aucune modalité vide.** Les 4 modalités doivent toujours
   avoir un parti, faute de quoi le modèle perd sa structure. Si le niveau 1 en laisse une vide,
   on coupe la modalité voisine la plus peuplée à son plus grand écart de S, et le groupe
   situé du côté de la modalité vide y passe. L'ordre de S est toujours respecté, et la modalité C
   garde le parti le plus proche de S = 0. Un parti déplacé par ce niveau est un cas limite
   relatif (confiance au plus « moyenne »). C'est le même principe que pour la note O, dont le
   ±3 est calibré sur les partis en présence.

Cas limite : parti à moins de 0,25 d'un seuil, ou déplacé par le niveau 2.

**Sources.** Les notes reposent sur les sources habituelles (programmes, déclarations,
comparateurs, presse). Un consensus scientifique et journalistique (au moins deux sources de
recherche, d'expertise publique ou de presse de référence, indépendantes et d'orientations
différentes) corrige une note seulement à la marge : quand un parti décrit sa mesure ou le
cadre de façon nettement contraire à la réalité objective (écart d'au moins deux crans). Le
cadre de référence est établi par les textes en vigueur, jamais par un parti. Sont exclus du
consensus les médias sanctionnés par le régulateur pour manquement au pluralisme ou dont
l'ingérence de l'actionnaire est documentée, quelle que soit leur orientation (à ce jour, le
groupe Bolloré : CNews, Europe 1, JDD, Paris Match, titres de Prisma Media), et les organes
liés à un parti. **Précision du 21/12/2026 :** la presse du groupe Bolloré est retenue pour les
faits vérifiables qu'elle rapporte (citation datée entre guillemets d'un responsable,
entretien, vote, chiffre officiel, événement établi), comme une source de niveau 2, jamais pour
ses qualifications, analyses, éditoriaux ou titres ; une source équivalente hors du groupe reste
préférée. Les organes de parti et les sites de candidats restent hors consensus. Ce choix s'appuie sur des faits publics (décision du Conseil d'État de février
2024 sur le pluralisme de CNews, non-renouvellement de la fréquence de C8, grève du JDD en
2023) ; il est appliqué selon un critère général pour rester neutre entre les camps.

**Déclarations élargies et positions imputées.** Les déclarations des membres d'un parti
(élus, porte-parole, responsables nationaux) valent comme sources sur sa position, pas
seulement celles du candidat, y compris leurs prises de parole sur les réseaux sociaux (X,
Facebook, Instagram, YouTube, TikTok…), citées avec le lien exact du message et sa date. Les
réseaux sociaux sont une source prioritaire pour relever les prises de position et fonder une
imputation, car les responsables s'y expriment sur des sujets que les programmes ne traitent
pas. Un programme publié prime sur une déclaration contraire.
Quand rien n'est publié sur un indicateur, la note peut être imputée par déduction logique
(une mesure qui en implique une autre) ou par corrélation avec les autres positions sourcées
du parti, si la déduction est vraisemblable. Une note imputée est marquée « imputée », sa
justification écrite, et la confiance du parti sur la question est au plus « moyenne »
(« faible » si plus de la moitié des indicateurs sont imputés). Une imputation cède dès
qu'une source directe la contredit.

**Ordre des preuves et marquage des imputations.** Pour chaque indicateur, on s'arrête au premier
niveau disponible : (N1) programme publié, du parti ou du candidat ; (N2) déclaration datée du
candidat ; (N3) déclaration datée d'un responsable (élu, porte-parole, eurodéputé) ; (N4) votes des
élus (Assemblée, Sénat, Parlement européen par HowTheyVote.eu) : M = 1, ou 2 si plusieurs votes
concordent, O selon le sens du vote, 0 pour une abstention ; (N5) déduction logique depuis une
position sourcée sur un indicateur voisin ; (N6) corrélation avec les deux ou trois partis les plus
proches sur les questions déjà codées. N4 à N6 sont des imputations, marquées « * ». Un programme
reste valable (N1) tant qu'aucune déclaration récente ne le contredit, même s'il date d'une autre
élection (par exemple les européennes de 2024). Une source hors consensus (site
militant, comparateur sans citation datée ni lien) ne fonde jamais seule une note : elle peut
orienter une déduction (N5). Si un vote et une déclaration récente se contredisent, la déclaration
l'emporte et l'écart est signalé.

**Gabarit de synthèse d'une question.** Chaque question est présentée dans le même ordre :
(1) axe mesuré et indicateurs, avec leurs pôles ; (2) cadre de référence (0), chaque texte cité
avec son lien Légifrance ou officiel ; (3) tableau M / O par parti et indicateur, notes imputées
marquées d'un astérisque, M̄, Ō, S, modalité au niveau 1 puis 2, confiance ; (4) justification
par parti avec les identifiants de sources ; (5) écarts avec la version précédente ou une fiche
externe ; (6) points à trancher (cas limites, niveau 2, recoupements avec d'autres questions).

**Exemple : Q4 Travail** (cadre de fin 2026 : 35 heures légales, ordonnances de 2017 et
primauté de l'accord d'entreprise sur les horaires, barème prud'homal, assurance chômage à
18 mois ; loi El Khomri et ordonnances : P104 à P106). Notes M / O par indicateur :

| Parti | Temps de travail | Contrats et licenciement | Hiérarchie et négociation salariale | Assurance chômage | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| LFI | 2 / +3 | 3 / +3 | 3 / +3 | 2 / +3 | 2,50 | +3,00 | +5,50 | A |
| PCF | 2 / +3 | 2 / +3 | 3 / +3 | 2 / +3 | 2,25 | +3,00 | +5,25 | A |
| ECO | 1 / +2 | 1 / +2 | 2 / +2 | 2 / +2 | 1,50 | +2,00 | +3,00 | B |
| LFH | 2 / +1 | 1 / +2 | 3 / +2 | 2 / +2 | 2,00 | +1,75 | +2,92 | B |
| PP | 1 / +1 | 1 / +1 | 2 / +2 | 1 / +2 | 1,25 | +1,50 | +2,12 | B |
| RN | 0 / 0 | 0 / 0 | 1 / +1 | 1 / +1 | 0,50 | +0,50 | +0,58 | C |
| DLF | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0,00 | 0,00 | 0,00 | C |
| REN | 1 / −1 | 0 / 0 | 0 / 0 | 1 / −1 | 0,50 | −0,50 | −0,58 | C |
| HOR | 1 / −2 | 0 / 0 | 1 / −1 | 1 / −2 | 0,75 | −1,25 | −1,56 | C |
| REC | 1 / −2 | 1 / −2 | 2 / −2 | 2 / −2 | 1,50 | −2,00 | −3,00 | D |
| LR | 2 / −2 | 2 / −2 | 3 / −3 | 1 / −2 | 2,00 | −2,25 | −3,75 | D |
| NE | 2 / −2 | 3 / −3 | 2 / −3 | 1 / −2 | 2,00 | −2,50 | −4,17 | D |

Seuils fixes du niveau 1 : les 13 partis tombent dans la modalité indiquée sans passer par le
niveau 2 (aucune modalité vide). Aucun parti à moins de 0,25 d'un seuil : pas de cas limite. Le
classement est identique au codage existant.

Lecture :
- **La France humaniste** (Ō = +1,75) : confier la fixation du SMIC aux partenaires sociaux
  expose les salariés des branches faibles, mais la cogestion (30 % d'administrateurs
  salariés), le retour des CHSCT et la sécurité sociale professionnelle de deux ans renforcent
  le pouvoir collectif des travailleurs : +2 sur trois indicateurs.
- **Le statu quo conservateur** s'étend de part et d'autre du 0 : le RN (+0,50 : annulation de la
  réforme du chômage de 2024, minima de branche au moins au SMIC) et DLF (0) d'un côté,
  Renaissance (−0,50) et Horizons (−1,25 : indemnisation plafonnée à 12 ou 15 mois, plafond des
  220 heures supprimé, dépassement des 35 heures par accord d'entreprise) de l'autre.
- **Les pôles** : LO, LFI et PCF (+3) verrouillent le rapport de force par la loi et
  l'interdiction des licenciements ; LR et Nouvelle Énergie (−2,25 et −2,50) rendent l'arbitrage
  à l'employeur et au contrat individuel (code du travail en 50 principes, contrat unique).
- **Hors axe** : la fin de la directive sur les travailleurs détachés (DLF), la priorité nationale
  et la taxe sur l'embauche de travailleurs extra-communautaires (RN) portent sur la nationalité
  des salariés, non sur le rapport de force entre salariés et employeurs.

**Exemple : Q1 Fiscalité** (cadre de fin 2026 : impôt sur la fortune limité à
l'immobilier, « flat tax » à 30 %, barème de l'impôt sur le revenu à 5 tranches, TVA normale à
20 %, CVAE résiduelle). Axe : + transfert de la charge fiscale vers le capital et les hauts
revenus, pour soutenir la consommation ; − baisse des impôts sur le capital et la production,
quitte à taxer la consommation, pour encourager l'investissement privé. Indicateurs :
(1) patrimoine et héritage, dont le 0 est tout impôt ciblé sur une partie du patrimoine qui
épargne l'investissement dans les entreprises (IFI actuel, impôt sur la fortune financière, impôt
unique exonérant les biens professionnels) ; (2) revenus du capital et production (flat tax, dividendes, impôt
sur les sociétés, impôts de production) ; (3) impôt sur le revenu et CSG ; (4) TVA. Méthode :
1 niche ou ajustement de taux, 2 réforme d'un impôt, 3 création ou suppression d'un impôt.

| Parti | Patrimoine | Capital et production | IR et CSG | TVA | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| LFI | 3 / +3 | 3 / +3 | 3 / +3 | 2 / +3 | 2,75 | +3,00 | +5,75 | A |
| PCF | 3 / +3 | 2 / +3 | 3 / +3 | 2 / +3 | 2,50 | +3,00 | +5,50 | A |
| ECO | 3 / +3 | 3 / +3 | 2 / +2 | 2 / +2 | 2,50 | +2,50 | +4,58 | A |
| PP | 2 / +2 | 1 / +2 | 2 / +2 | 1 / +1 | 1,50 | +1,75 | +2,62 | B |
| LFH | 3 / +2 | 2 / 0 | 3 / +1 | 0 / 0 | 2,00 | +0,75 | +1,25 | B (niveau 2, cas limite relatif) |
| DLF | 1 / 0 | 1 / −1 | 1 / +1 | 2 / +2 | 1,25 | +0,50 | +0,71 | C |
| RN | 2 / 0 | 2 / −1 | 0 / 0 | 2 / +2 | 1,50 | +0,25 | +0,38 | C |
| HOR | 1 / −1 | 2 / −2 | 1 / 0 | 0 / 0 | 1,00 | −0,75 | −1,00 | C |
| REN | 1 / −1 | 1 / −1 | 3 / +1 | 2 / −2 | 1,75 | −0,75 | −1,19 | C |
| REC | 3 / −3 | 3 / −2 | 3 / −1 | 1 / +1 | 2,50 | −1,25 | −2,29 | D (cas limite) |
| LR | 1 / −2 | 2 / −2 | 1 / −1 | 2 / −2 | 1,50 | −1,75 | −2,62 | D |
| NE | 2 / −3 | 2 / −3 | 2 / −2 | 2 / +1 | 2,00 | −1,75 | −2,92 | D |

Révision du 21/12/2026 (audit de Q1 : 44 sources étiquetées, lecture de la fiscalité de LFH, P1699, P1700,
P23). Six notes changent : ECO (IR : taux de 60 % au-delà de 250 000 €), LFH (ISF rétabli au barème
de 2016, successions à 50-60 % au-delà de 1 M€, extinction des niches, bascule de cotisations vers la
CSG), REN (suppression de la CSG sur les salaires), REC (successions, IFI, impôts de production et
CSG supprimés), RN (baisse de la CVAE et de la C3S), NE (accise sur l'électricité supprimée). Les
seuils du niveau 1 laissent PP seul en B ; sur décision de l'utilisateur, LFH (S = +1,25, seuils : C)
rejoint PP en B par le niveau 2 (Ward rapproche aussi PP et LFH ; Jenks et le lien complet y ajoutent
DLF et le RN ; le lien moyen et les k-médoïdes y ajoutent LFH, DLF et le RN avec PP en A). Le libellé B
devient « Taxer davantage les très hauts patrimoines et les gros héritages pour alléger les impôts du
travail, sans hausse générale », qui convient à PP et à LFH. Lecture :
- **Les Écologistes** (A) : ISF climatique dès 2 M€, taxe Zucman et suppression de la
  flat tax, socle fiscal commun avec LFI (décembre 2026).
- **Les Républicains** passent en D : allègement fort des successions, baisse massive des
  impôts de production et « TVA sociale », qui fait financer la protection sociale par la
  consommation.
- **La modalité C** réunit les partis qui taxent une partie du patrimoine en épargnant
  l'investissement dans les entreprises, sans hausse générale : IFI maintenu (REN, HOR), impôt
  sur la fortune financière à la place de l'IFI (RN), impôt unique exonérant les biens
  professionnels (LFH), impôt sur les très grandes fortunes hors résidence principale (DLF).
  Ces formes différentes sont toutes notées 0 sur le patrimoine ; seules les mesures en plus
  (hausse des successions pour LFH, TVA réduite pour le RN et DLF) écartent du 0.

**Exemple : Q2 Retraite** (cadre de référence : âge légal de 64 ans, trajectoire
de la réforme de 2023 ; la LFSS 2026 la suspend jusqu'en janvier 2028 sans l'abroger, l'âge
restant à 62 ans et 9 mois pour la génération 1964 : P126, P127). Le gel est donc compté comme
un changement, non comme le cadre. Axe : + répartition renforcée et départ plus tôt ; − départ
plus tard et part croissante de capitalisation. Indicateurs et échelles :
(1) âge et durée : +3 = 60 ans, +2 = 62 ans à 62 ans et 9 mois, +1 = 63 ans à 63 ans et demi,
−1 à −2 = 65 ans, −3 = indexation sur l'espérance de vie ou durée la plus longue défendue
(45 annuités) ; (2) financement : + nouvelles ressources pour la répartition seule (cotisations,
rééquilibrage fiscal), 0 = fonds public qui ne touche pas à la répartition, −1 = capitalisation
publique en complément, −2 = capitalisation collective obligatoire, −3 = capitalisation
individuelle ou intégrale ; (3) calcul et ajustements (décote, pénibilité, réversion, points).

| Parti | Âge et durée | Financement | Calcul et ajustements | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|
| LFI | 2 / +3 | 2 / +3 | 2 / +3 | 2,00 | +3,00 | +5,00 | A |
| PCF | 1 / +3 | 2 / +3 | 2 / +3 | 1,67 | +3,00 | +4,67 | A |
| LO | 1 / +3 | — | 2 / +3 | 1,50 | +3,00 | +4,50 | A |
| ECO | 2 / +2 | 2 / +2 | 1 / +2 | 1,67 | +2,00 | +3,11 | B |
| PP | 2 / +2 | 1 / +2 | 1 / +1 | 1,33 | +1,67 | +2,41 | B |
| DLF | 1 / +2 | 2 / −1 | 1 / +1 | 1,33 | +0,67 | +0,96 | C |
| REN | 2 / 0 | 2 / −1 | 0 / 0 | 1,33 | −0,33 | −0,48 | C |
| LFH | 1 / +2 | 2 / −1 | 3 / −2 | 2,00 | −0,33 | −0,56 | C |
| RN | 1 / +2 | 3 / −2 | 2 / −2 | 2,00 | −0,67 | −1,11 | C |
| HOR | 1 / −3 | 3 / −2 | 0 / 0 | 1,33 | −1,67 | −2,41 | D |
| LR | 2 / −3 | 3 / −2 | 2 / −2 | 2,33 | −2,33 | −4,15 | D |
| REC | 2 / −3 | 3 / −3 | 2 / −1 | 2,33 | −2,33 | −4,15 | D |
| NE | 2 / −3 | 3 / −2 | 3 / −2 | 2,67 | −2,33 | −4,41 | D |

Seuils fixes du niveau 1 : aucune modalité vide, le niveau 2 ne joue pas. Horizons est un cas
limite (à 0,16 du seuil de D). Lecture :
- **Le financement sépare des partis d'accord sur l'âge.** PP et DLF veulent tous deux revenir
  sur les 64 ans. PP garde la répartition seule, financée par plus de cotisants et un
  rééquilibrage fiscal entre travail, capital et héritage (+2 ; P121-P125) ; DLF ajoute un fonds
  souverain de capitalisation alimenté par 10 000 € versés à chaque naissance, en complément de
  la répartition (−1 ; P118-P120). PP est en B, DLF en C.
- **La modalité C** réunit les partis qui gardent un socle de répartition en y ajoutant une
  capitalisation complémentaire ou un calcul plus individuel : fonds public (DLF), capitalisation
  publique en 3ᵉ étage et système à points (LFH, P43, P60), système universel par points (REN),
  pilier de capitalisation en comptes individuels malgré un départ entre 60 et 62 ans (RN).
- **La modalité D** fait de la capitalisation obligatoire un pilier et relève l'âge à 63-65 ans
  ou plus. Horizons y entre par la durée la plus longue défendue (45 annuités) et un fonds
  collectif de capitalisation obligatoire.
- **Sources** : les médias du groupe Bolloré (CNews, Europe 1, Capital) n'étaient pas retenus à la date de ce codage (règle précisée le 21/12/2026 : retenus pour les seuls faits vérifiables) ;
  les positions de DLF et d'Horizons s'appuient sur Votons 2027, Civiqo, Poligraph, Public Sénat
  et LCP.

**Exemple : Q8 Médias et information** (cadre de fin 2026 : France Télévisions et Radio France
sociétés distinctes, la holding France Médias de la proposition de loi Lafon-Dati n'ayant pas
été adoptée (P129, P130) ; seuils anti-concentration de la loi de 1986 ; régime actuel des aides
directes et indirectes à la presse ; pouvoirs actuels de l'Arcom). Axe : + maîtrise publique de
l'audiovisuel et régulation anti-concentration ; − privatisation de l'audiovisuel public et
liberté capitalistique des médias. Indicateurs : (1) statut et périmètre de l'audiovisuel
public (− holding unique ou cession d'une chaîne, −3 privatisation intégrale, + budget garanti
ou sanctuarisé) ; (2) propriété des médias privés et concentration (− levée des plafonds,
+ abaissement des seuils et interdiction aux groupes industriels et financiers) ; (3) aides
publiques et financement de la presse (− suppression des aides, + aides conditionnées à
l'indépendance et taxe sur les plateformes) ; (4) gouvernance éditoriale et régulation
(− moins de pouvoirs de sanction pour l'Arcom, + droit de veto des rédactions et refonte du
régulateur).

| Parti | Audiovisuel public | Concentration | Aides à la presse | Gouvernance et régulation | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 3 / +3 | 2 / +3 | 3 / +3 | 2,75 | +3,00 | +5,75 | A |
| LFI | 2 / +2 | 3 / +3 | 2 / +3 | 3 / +3 | 2,50 | +2,75 | +5,04 | A |
| PCF | 2 / +2 | 3 / +3 | 2 / +3 | 3 / +3 | 2,50 | +2,75 | +5,04 | A |
| ECO | 2 / +2 | 2 / +2 | 2 / +2 | 2 / +2 | 2,00 | +2,00 | +3,33 | B |
| PP | 2 / +2 | 2 / +2 | 2 / +2 | 2 / +2 | 2,00 | +2,00 | +3,33 | B |
| LFH | 2 / +2 | 1 / +1 | 1 / +1 | 1 / +1 | 1,25 | +1,25 | +1,77 | B |
| REN | 1 / −1 | 0 / 0 | 0 / 0 | 0 / 0 | 0,25 | −0,25 | −0,27 | C |
| HOR | 1 / −1 | 0 / 0 | 0 / 0 | 0 / 0 | 0,25 | −0,25 | −0,27 | C |
| DLF | 1 / −1 | 0 / 0 | 1 / −1 | 1 / −1 | 0,75 | −0,75 | −0,94 | C |
| LR | 2 / −2 | 0 / 0 | 1 / −1 | 1 / −1 | 1,00 | −1,00 | −1,33 | C |
| NE | 2 / −2 | 1 / −1 | 2 / −2 | 1 / −1 | 1,50 | −1,50 | −2,25 | D |
| RN | 3 / −3 | 0 / 0 | 2 / −2 | 2 / −2 | 1,75 | −1,75 | −2,77 | D |
| REC | 3 / −3 | 1 / −1 | 2 / −2 | 2 / −2 | 2,00 | −2,00 | −3,33 | D |

Seuils fixes du niveau 1 : aucune modalité vide, le niveau 2 ne joue pas. Nouvelle Énergie est
un cas limite : son S est exactement sur le seuil de D (−2,25) ; la cession de France 2 seule
(2 / −2) le fait basculer. Lecture :
- **La modalité C** réunit les partis qui gardent les règles de concentration et d'aides à la
  presse et rationalisent l'audiovisuel public sans le privatiser : holding (REN, LR), refus de
  la privatisation jugée « dangereuse pour le débat public » (HOR, P13).
- **La modalité D** organise le retrait de l'État : privatisation de France Télévisions et de
  Radio France (RN, REC), cession de France 2 (NE), baisse ou suppression des aides à la presse.
- **Sources** : pour LO et DLF, les programmes publiés en décembre 2026 ne détaillent pas les
  quatre indicateurs ; leurs notes reposent sur leurs positions doctrinales recensées
  (confiance « faible »). L'OJIM, observatoire marqué politiquement, n'est pas retenu.

**Exemple : Q5 Immigration** (cadre de fin 2026 : CESEDA et loi du 26 janvier 2024 dans sa
version issue de la décision du Conseil constitutionnel n° 2023-863 DC (P142, P143) : contrat
d'engagement républicain et niveau de français pour les titres de séjour, régularisation au cas
par cas dans les métiers en tension, regroupement familial après 18 mois de résidence (le passage
à 24 mois a été censuré), pas de condition générale de résidence pour les prestations non
contributives (la condition de 5 ans a été censurée ; restent 5 ans de titre de séjour pour le
RSA et 10 ans pour l'ASPA), AME maintenue ; nationalité acquise à 18 ans par le droit du sol
avec 5 ans de résidence depuis 11 ans, droit du sol restreint à Mayotte (lois de 2018 et 2025),
naturalisation après 5 ans ; lois de 1905, 2004, 2010 et 2021). Axe : + accueil ouvert et
égalité des droits ; − fermeture, préférence nationale et assimilation. Indicateurs :
(1) entrée, séjour et éloignement ; (2) accès à la nationalité ; (3) égalité des droits
sociaux, civiques et professionnels ; (4) modèle d'intégration, laïcité et identité nationale.

| Parti | Entrée et séjour | Nationalité | Égalité des droits | Intégration et laïcité | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| LFI | 3 / +3 | 3 / +3 | 3 / +3 | 2 / +3 | 2,75 | +3,00 | +5,75 | A |
| PCF | 2 / +3 | 3 / +3 | 3 / +3 | 2 / +2 | 2,50 | +2,75 | +5,04 | A |
| ECO | 2 / +2 | 2 / +2 | 2 / +2 | 2 / +2 | 2,00 | +2,00 | +3,33 | B |
| PP | 2 / +2 | 1 / +1 | 2 / +2 | 1 / +1 | 1,50 | +1,50 | +2,25 | B |
| LFH | 1 / −1 | 0 / 0 | 1 / +1 | 1 / 0 | 0,75 | 0,00 | 0,00 | C |
| REN | 2 / −2 | 0 / 0 | 0 / 0 | 0 / 0 | 0,50 | −0,50 | −0,58 | C |
| HOR | 2 / −2 | 1 / −1 | 1 / −1 | 0 / 0 | 1,00 | −1,00 | −1,33 | C |
| DLF | 2 / −2 | 3 / −2 | 2 / −2 | 1 / −1 | 2,00 | −1,75 | −2,92 | D |
| LR | 2 / −2 | 3 / −3 | 2 / −2 | 2 / −2 | 2,25 | −2,25 | −3,94 | D |
| RN | 2 / −2 | 3 / −3 | 3 / −2 | 2 / −2 | 2,50 | −2,25 | −4,13 | D |
| NE | 3 / −3 | 3 / −3 | 2 / −2 | 2 / −2 | 2,50 | −2,50 | −4,58 | D |
| REC | 3 / −3 | 3 / −3 | 3 / −3 | 2 / −2 | 2,75 | −2,75 | −5,27 | D |

Seuils fixes du niveau 1 : aucune modalité vide, le niveau 2 ne joue pas, aucun cas limite.
Lecture :
- **La modalité C** garde le droit du sol, l'AME et la loi de 1905 et resserre seulement le
  pilotage des flux (quotas votés au Parlement, immigration par points, regroupement familial
  encadré) : LFH, REN, HOR.
- **La modalité D** change structurellement le cadre : fin du droit du sol, suppression ou
  remplacement de l'AME, préférence nationale, expulsions systématiques.
- **Laïcité** : depuis le retrait de Q6 « Laïcité et voile », l'indicateur 4 (laïcité et
  intégration) porte la laïcité appliquée aux personnes (voile, signes religieux). La nouvelle Q6
  « Culture » ne la note que par le patrimoine religieux et les crèches (indicateur héritage).
  Sans l'indicateur 4, les 13 partis resteraient dans la même modalité.
- **Sources** : WikiGlucksmann, site qui semble lié au candidat, n'est pas retenu.

**Exemple : Q7 Famille et bioéthique** (cadre de fin 2026 : loi de bioéthique du 2 août 2021 :
PMA ouverte et remboursée pour les couples de femmes et les femmes seules, PMA après décès du
conjoint et méthode ROPA interdites ; GPA interdite, transcription limitée au parent biologique
pour les enfants nés à l'étranger ; mariage et adoption ouverts aux couples de même sexe (2013) ;
changement de mention de sexe démédicalisé mais devant le tribunal judiciaire (2016) ; thérapies
de conversion pénalisées (loi du 31 janvier 2022) ; liberté garantie de recourir à l'IVG inscrite
dans la Constitution (8 mars 2024), délai de 14 semaines ; contraception gratuite jusqu'à 26 ans ;
index de l'égalité professionnelle dès 50 salariés, quotas de dirigeantes (loi Rixain de 2021) ;
congé paternité de 28 jours et congé supplémentaire de naissance de 1 à 2 mois par parent depuis
le 1er juillet 2026 (P172) ; allocations familiales modulées selon les ressources depuis 2015).
Axe : + extension des droits reproductifs, familiaux et de genre ; − restriction de la PMA, du
changement d'état civil et retour à la famille traditionnelle.

| Parti | Bioéthique | LGBTQI+ et état civil | Femmes, IVG et violences | Égalité et famille | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 2 / +3 | 3 / +3 | 3 / +3 | 2 / +3 | 2,50 | +3,00 | +5,50 | A |
| LFI | 2 / +2 | 3 / +3 | 3 / +3 | 2 / +3 | 2,50 | +2,75 | +5,04 | A |
| PCF | 2 / +2 | 2 / +3 | 3 / +2 | 2 / +2 | 2,25 | +2,25 | +3,94 | B |
| ECO | 2 / +2 | 2 / +3 | 2 / +2 | 2 / +2 | 2,00 | +2,25 | +3,75 | B |
| PP | 2 / +2 | 2 / +2 | 2 / +2 | 2 / +2 | 2,00 | +2,00 | +3,33 | B |
| LFH | 0 / 0 | 1 / +1 | 2 / +2 | 1 / +1 | 1,00 | +1,00 | +1,33 | C |
| REN | 1 / +1 | 0 / 0 | 0 / 0 | 1 / +1 | 0,50 | +0,50 | +0,58 | C |
| HOR | 0 / 0 | 1 / −1 | 0 / 0 | 1 / −1 | 0,50 | −0,50 | −0,58 | C |
| RN | 1 / −1 | 1 / −1 | 0 / 0 | 1 / −1 | 0,75 | −0,75 | −0,94 | C |
| LR | 1 / −1 | 2 / −2 | 0 / 0 | 1 / −1 | 1,00 | −1,00 | −1,33 | C |
| NE | 0 / 0 | 2 / −2 | 0 / 0 | 2 / −2 | 1,00 | −1,00 | −1,33 | C |
| DLF | 2 / −2 | 2 / −2 | 1 / −1 | 2 / −2 | 1,75 | −1,75 | −2,77 | D |
| REC | 2 / −3 | 2 / −3 | 2 / −2 | 2 / −3 | 2,00 | −2,75 | −4,58 | D |

Seuils fixes du niveau 1 : aucune modalité vide, le niveau 2 ne joue pas. Cas limites : PCF (à
0,06 du seuil de A) et LFH (à 0,17 du seuil de B). Lecture :
- **Le PCF en B** : la fiche de codage initiale (produite avec un autre outil d'IA selon le même
  protocole) lui donnait +3 sur l'IVG et sur l'égalité (congé menstruel légal, sanctions et
  suspension des aides). La base commune du 40e Congrès (juillet 2026, P163) ne contient aucune
  de ces deux mesures ; elle maintient l'interdiction de la GPA et soutient une loi-cadre contre
  les violences. Les notes sont ramenées à +2 sur ces deux indicateurs.
- **LFI** refuse la GPA (P164) : +2 sur la bioéthique, malgré la PMA pour les personnes trans.
- **LR en C** : le programme 2027 annonce un « moratoire sur les lois sociétales » sans promesse
  écrite d'abroger la PMA de 2021 (P169) ; on ne lui attribue pas une abrogation qui ne figure
  pas dans sa plateforme. Seule la proposition de loi sur la transition des mineurs (P171) le
  place à −2 sur l'état civil.
- **La GPA non commerciale** : R. Glucksmann s'y dit favorable (« quand elle n'est pas
  commerciale, je suis pour », BFMTV, avril 2024, P177-P178) : PP 2 / +2, et non +3, car la mesure
  ne figure pas dans son programme 2027 et ses modalités ne sont pas précisées. G. Attal veut
  seulement « en discuter » (mai 2026, P181) : REN 1 / +1.
- **NE** : D. Lisnard refuse la GPA (« Tout n'est pas marchandise », mai 2026, P186) mais juge la
  PMA de 2021 irréversible (P189) : 0 sur la bioéthique, contre −1 dans la fiche initiale ; S
  passe de −1,77 à −1,33, au niveau de LR. Le retrait d'une aide municipale à un festival LGBT
  (Cannes, déc. 2026, P182-P185) est une décision locale, sans effet sur les notes.
- **REN** : son programme 2027 (P176) ne contient aucune mesure sur la PMA, la GPA ou l'IVG ; ses
  mesures familles (familles monoparentales, crèches) valent +1. Le congé de naissance qu'il
  proposait est en vigueur depuis juillet 2026.
- **Sources** : pour LO, LFH, HOR et DLF, aucune source datée n'a été trouvée sur ces
  sujets (NE : seulement sur la bioéthique) ; leurs notes reprennent la fiche de codage, avec une confiance « faible ».


**Exemple : Q6 Culture** (cadre de fin 2026 : loi de 1905 ; Conseil d'État, 9 novembre 2016, crèches
admises dans un bâtiment public si elles ont un caractère culturel ou festif ; loi Taubira de 2001 ;
résolution de l'Assemblée nationale de 2024 sur le 17 octobre 1961 ; mission Culture du budget 2027
d'environ 3,65 Md€ ; intermittence à 507 heures ; pass Culture réformé en 2025 (50 € à 17 ans,
150 € à 18 ans) ; mécénat à 60 % jusqu'à 2 M€ puis 40 %, 66 % pour les particuliers ; 1 %
artistique ; loi du 7 juillet 2016 relative à la liberté de la création (« La création artistique
est libre », liberté de programmation, délit d'entrave) ; loi Toubon ; circulaire du 21 novembre
2017 sur l'écriture inclusive ; loi Molac de 2021, partiellement censurée (décision 2021-818 DC) ;
interdiction de l'écriture inclusive votée au Sénat le 30 octobre 2023, non adoptée par
l'Assemblée). Axe : + récit national pluriel, priorité à la création et à l'intermittence, soutien
aux œuvres à thèmes critiques (genre, racisme, colonisation), langue féminisée ; − héritage chrétien
et roman national, priorité au patrimoine, aides retirées aux œuvres jugées idéologiques, écriture
inclusive interdite. L'école, d'abord envisagée comme indicateur, relèvera d'une autre question.

**Étalonnage par pôle** (choisi pour cette question) : sur chaque indicateur, la proposition la
plus avancée de chaque camp vaut ±3, au lieu d'un ±3 unique fixé par la proposition la plus
radicale tous camps confondus. Les autres questions gardent l'étalonnage commun de la section 1.4.

| Parti | Héritage et identité | Arbitrage budgétaire | Œuvres à thèmes critiques | Langue | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LFI | 2 / +3 | 2 / +3 | 2 / +3 | 1 / +2 | 1,75 | +2,75 | +4,35 | A |
| ECO | 1 / +2 | 2 / +2 | 1 / +3 | 2 / +3 | 1,50 | +2,50 | +3,75 | B |
| PCF | 2 / +2 | 2 / +2 | 1 / +2 | 1 / +1 | 1,50 | +1,75 | +2,62 | B |
| PP | 1 / +2 | 1 / +2 | 1 / +2 | 1 / +1* | 1,00 | +1,75 | +2,33 | B |
| LO | 1 / +2 | 1 / +2 | 0 / +1* | 1 / +2 | 0,75 | +1,75 | +2,19 | B |
| LFH | 1 / +2 | 2 / +2 | 0 / +1 | 0 / 0* | 0,75 | +1,25 | +1,56 | B |
| REN | 0 / −1 | 1 / −1 | 0 / 0 | 0 / 0 | 0,25 | −0,50 | −0,54 | C |
| HOR | 0 / −1 | 1 / −1 | 0 / 0* | 0 / 0 | 0,25 | −0,50 | −0,54 | C |
| LR | 1 / −2 | 1 / −2 | 1 / −1* | 2 / −2 | 1,25 | −1,75 | −2,48 | D |
| NE | 1 / −2 | 1 / −2 | 2 / −2 | 1 / −2* | 1,25 | −2,00 | −2,83 | D |
| DLF | 2 / −3 | 2 / −2 | 1 / −2* | 2 / −3 | 1,75 | −2,50 | −3,96 | D |
| RN | 2 / −2 | 2 / −3 | 2 / −3 | 2 / −2 | 2,00 | −2,50 | −4,17 | D |
| REC | 2 / −3 | 2 / −3 | 2 / −3 | 2 / −3* | 2,00 | −3,00 | −5,00 | D |

\* note imputée (section 1.4, « Déclarations élargies et positions imputées »). Ajustement
d'arbitrage : 0 pour les 13 partis. Seuils fixes du niveau 1 : aucune modalité vide, le niveau 2
ne joue pas. Cas limites : LFH (à 0,06 du seuil de
C) et LR (à 0,23 du seuil de C). Lecture :
- **A et B** se distinguent par la nature des mesures : LFI refonde le récit national
  (« Nouvelle France », créolisation, P544), porte la culture à 1 % du PIB, étend le régime des
  intermittents et fonde la programmation sur la diversité des récits (P538) ; B ajoute les
  mémoires coloniales au récit républicain, garantit l'intermittence et défend la liberté de
  programmation.
- **B et C** : C ne touche pas au régime des intermittents mais refuse de l'étendre (avis
  défavorable de J.-R. Cazeneuve, REN, P509) ou constate son déficit (É. Philippe, P273) ; B veut
  garantir les revenus des artistes au-delà de l'intermittence.
- **LO en B** : position anticolonialiste et révolutionnaire, mais sans outil législatif culturel
  propre (M faible) ; le recodage en A aurait exigé une rupture sur le budget que ses textes ne
  formulent pas.
- **LFH** : D. de Villepin défend les œuvres déprogrammées sans proposer de loi (0 / +1, P550),
  application de la règle selon laquelle les déclarations renseignent O ; à 0 / 0, LFH serait en C.
- **D** change le cadre : priorité budgétaire au patrimoine, aides retirées ou conditionnées
  (Cannes, P182 ; CNC, P537), interdiction légale de l'écriture inclusive.
- **HOR** : le manifeste d'Horizons rejette « l'esprit de repentance » (P540) ; les coupes
  culturelles de la région Pays de la Loire (P541) contredisent la ligne nationale de
  É. Philippe. Le volet culture de son programme est attendu en janvier 2027 (P555).
- **REC** : en 2022, M. Maréchal, alors vice-présidente, voulait supprimer l'intermittence
  (P444) ; le programme d'É. Zemmour la maintenait : le programme prévaut.
- **ECO** : Les Écologistes se sont ralliés à J.-L. Mélenchon le 13 décembre 2026 (P465) ; le
  codage reste celui de leur programme.

**Exemple : Q12 Sécurité** (cadre au 20 décembre 2026 : article L435-1 du code de la sécurité
intérieure, issu de la loi du 28 février 2017 ; « présomption d'usage légitime de l'arme »
votée par l'Assemblée le 7 juillet 2026 (313 contre 199) et par le Sénat le 20 novembre 2026
(205 contre 110), validée sous deux réserves par le Conseil constitutionnel le 17 décembre 2026 ;
loi Ripost (juillet 2026 ; décision 2026-915 DC du 14 août 2026), qui prolonge la vidéosurveillance
algorithmique jusqu'au 31 décembre 2030 sans reconnaissance faciale ; projet de loi sur les polices
municipales adopté par le Sénat le 10 février 2026, sans vote final à l'Assemblée ; IGPN
rattachée au directeur général de la police nationale). Mesure : rapport gradué entre la remise
en cause de l'institution policière telle qu'elle existe (+) et son soutien, voire son
renforcement (−) ; les marqueurs penchent soit vers les populations, soit vers l'institution et
les agents de terrain (armement, latitude dans l'usage de la force). La présomption est le
marqueur central. Le cadre est celui du droit en vigueur après les lois de 2026, ce qui donne les
quatre groupes suivants :
- **A, rupture à gauche** : rompre avec le cadre existant avant même ces lois (abroger la loi
  de 2017, interdire LBD et vidéosurveillance algorithmique, dissoudre des unités) ;
- **B, statu quo progressiste** : s'opposer aux réformes de 2026 en gardant le cadre antérieur
  ou en le réformant sans le transformer ;
- **C, statu quo conservateur** : soutenir au moins la réforme sans reprendre les doctrines les
  plus radicales ;
- **D, rupture à droite** : la loi de 2026 n'est qu'une étape ; la rupture va plus loin ou porte
  sur d'autres sujets de sécurité.

Indicateurs et poids : doctrine policière et moyens (1) ; usage de la force et armement (1) ;
surveillance (0,75). Le contrôle de la police (attitude face à l'IGPN et à la doctrine actuelle
de contrôle interne) sert d'ajustement, appliqué seulement quand une source le fonde. Hors
champ : peines et sévérité (question justice), pouvoirs de police étendus (fouilles, valeur
probante des procès-verbaux) et régimes d'exception (question sur l'autorité de l'État),
drogues.

| Parti | Doctrine et moyens | Force et armement | Surveillance | M̄ | Ō | Aj. | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 3 / +3* | 3 / +3* | 3,00 | +3,00 | 0 | +6,00 | A |
| LFI | 3 / +3 | 3 / +3 | 2 / +3 | 2,73 | +3,00 | +1 | +5,73 | A |
| ECO | 3 / +2 | 3 / +2 | 2 / +3 | 2,73 | +2,27 | +1 | +5,73 | A |
| PCF | 2 / +1 | 2 / +1 | 1 / +1 | 1,73 | +1,00 | +0,5 | +2,36 | B |
| PP | 2 / +1 | 2 / +1 | 1 / +1 | 1,73 | +1,00 | +0,5 | +2,36 | B |
| LFH | 2 / +1 | 0 / +1 | 0 / +1 | 0,73 | +1,00 | 0 | +1,24 | C |
| REN | 2 / −1 | 1 / −1 | 2 / −1 | 1,64 | −1,00 | 0 | −1,55 | C |
| HOR | 2 / −1 | 0 / −1 | 2 / −2 | 1,27 | −1,27 | 0 | −1,81 | C |
| NE | 3 / −2 | 0 / −1 | 3 / −2 | 1,91 | −1,64 | 0 | −2,68 | D |
| DLF | 3 / −2 | 2 / −2 | 2 / 0 | 2,36 | −1,45 | −0,5 | −3,49 | D |
| LR | 2 / −2 | 2 / −2 | 2 / −1 | 2,00 | −1,73 | −0,5 | −3,71 | D |
| REC | 2 / −2 | 3 / −3 | 1 / −1 | 2,09 | −2,09 | −0,5 | −4,40 | D |
| RN | 2 / −2 | 2 / −3 | 2 / −2 | 2,00 | −2,36 | −0,5 | −4,77 | D |

\* note imputée : pour LO, la non-reconnaissance de l'institution policière vaut, sur décision
de l'utilisateur, 3 pour l'objectif et les moyens (sources : textes de LO de 2017 et 2020, P796,
P795 ; positions trotskystes européennes, P824-P831). Ajustements (contrôle de la police) :
+1 pour LFI et ECO (IGPN remplacée par une autorité indépendante rattachée au Défenseur des
droits, P623, P834, P457) ; +0,5 pour PCF (« institution indépendante » de recours, P766) et
PP (Défenseur des droits doté d'injonctions contraignantes, P535) ; −0,5 pour DLF (« contrôles
administratifs tatillons », P842), LR (l'action d'un policier « ne doit pas être présumée
fautive », P821), REC (fin des subventions aux associations qui « stigmatisent l'action de la
police », P704) et RN (police « particulièrement surveillée », réforme de l'IGPN, P840, P839) ;
0 pour REN, la défense de l'IGPN venant du gouvernement et non du parti (P835). Niveau 1 :
aucune modalité vide, aucun cas limite. Lecture :
- **A et B** demandent tous deux la fin des LBD ; A s'en distingue par l'abrogation de la
  présomption et de la loi de 2017, l'interdiction de la vidéosurveillance algorithmique et la
  dissolution d'unités. LO refuse le désarmement de la police, revendication jugée « pacifiste »,
  et lui oppose l'organisation des travailleurs (P796).
- **C** : REN et HOR ont soutenu la présomption d'usage légitime de l'arme ; HOR a écarté la
  version « légitime défense » du code pénal (P686). LFH, sans élu, critique le durcissement du
  maintien de l'ordre sans proposition sur la présomption.
- **D** : LR (proposition de loi n° 691), DLF, RN et REC veulent la légitime défense présumée
  au code pénal ; NE porte sa rupture sur la doctrine d'intervention, la vidéo par IA et les
  drones (P846, P848). DLF s'oppose à la surveillance de masse (P568, P567).
- Un premier codage, au cadre du 31 décembre 2025 (avant la loi), donnait D à sept partis et
  laissait B presque vide ; le cadre du droit en vigueur, retenu par l'utilisateur, distingue
  l'opposition à la réforme de son soutien.

**Exemple : Q11 Prisons et sanctions** (cadre au 20 décembre 2026 : loi du 23 mars 2019, qui
interdit la peine de prison ferme d'un mois ou moins et aménage en principe les peines jusqu'à six
mois ; peines planchers supprimées en 2014 ; réductions de peine liées aux efforts du détenu
depuis la loi de décembre 2021 ; code de la justice pénale des mineurs en vigueur depuis le
30 septembre 2021, loi Attal du 23 juin 2025 en partie censurée par la décision 2025-886 DC ;
91 511 détenus au 1er novembre 2026, densité de 144,3 %). Les textes de la niche du groupe LR du
26 novembre 2026 (peines planchers dès la première condamnation, responsabilité pénale à 16 ans)
ont été retirés avant l'examen des amendements : aucun vote ne fonde de note. Une proposition de
loi RN-UDR sur les peines planchers a été rejetée au Sénat le 10 décembre 2026 (326 voix contre
18). Axe : + prévention et peines alternatives, − exécution, prison et peines planchers. Les
quatre groupes suivent le type de levier :
- **A** : interdire les courtes peines de prison, fermer des prisons, remplacer les centres
  éducatifs fermés par des éducateurs ;
- **B** : plafonner le nombre de détenus, développer TIG, probation et justice restaurative, dans
  le cadre de la loi de 2019 ;
- **C** : faire exécuter toutes les peines prononcées (fin des aménagements automatiques, juge de
  l'application des peines supprimé), sans changer le barème ;
- **D** : durcir le barème (peines planchers, prison dès le premier délit, majorité pénale
  abaissée) et construire des dizaines de milliers de places.

Indicateurs et poids : réponse pénale et alternatives (1) ; sévérité des peines (1) ; exécution
et aménagements (0,5) ; prison et détention (0,75) ; mineurs (1). Le poids de 0,5 sur
l'exécution fait de ce levier un marqueur intermédiaire plutôt que de durcissement ; ce choix
favorise légèrement les partis dont la ligne est « exécuter sans durcir le barème » (LFH, REN).
Hors champ : juges, indépendance du parquet, fouilles et régimes d'exception (question sur
l'autorité de l'État), police (Q12), expulsion des détenus étrangers (Q5).

**Étalonnage par pôle de M et de O** (choisi pour cette question, comme en Q6) : sur chaque
indicateur, la proposition la plus avancée de chaque camp vaut 3 pour M et ±3 pour O. À gauche,
ce sont la régulation carcérale contraignante et le retour à la justice des mineurs d'avant 2021 ;
à droite, les propositions de DLF et de REC. Sans cet étalonnage, les mesures de gauche
(aménagements, plafond de détenus) obtiennent un M plus bas que les mesures de droite
(abrogation, révision constitutionnelle) à conviction égale, et seule LO atteignait A. L'étalonnage
joue sur le classement d'un camp ; il est signalé comme tel.

| Parti | Réponse pénale | Sévérité | Exécution | Prison | Mineurs | M̄ | Ō | Aj. | S | Modalité |
|---|---|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 3 / +3 | 3 / +3* | 3 / +3 | 3 / +3 | 3,00 | +3,00 | 0 | +6,00 | A |
| LFI | 2 / +3 | 0 / +2 | 2 / +2 | 3 / +3 | 3 / +3 | 1,94 | +2,65 | 0 | +4,36 | A |
| ECO | 2 / +3 | 0 / +1* | 3 / +3 | 3 / +3 | 2 / +2 | 1,82 | +2,29 | 0 | +3,69 | B |
| PCF | 1 / +2 | 0 / +1 | 1 / +2 | 2 / +2 | 2 / +2 | 1,18 | +1,76 | 0 | +2,46 | B |
| PP | 1 / +2 | 0 / +1* | 0 / 0* | 1 / +1 | 0 / +1* | 0,41 | +1,12 | +0,5 | +1,84 | B |
| LFH | 1 / −1 | 0 / 0* | 1 / −1 | 1 / +1* | 1 / +1* | 0,76 | +0,06 | 0 | +0,07 | C |
| REN | 1 / −1* | 1 / −1 | 2 / −3 | 0 / −1* | 2 / −2 | 1,18 | −1,47 | 0 | −2,05 | C (cas limite) |
| HOR | 2 / −2 | 2 / −1 | 2 / −3 | 1 / −2 | 1 / −1 | 1,59 | −1,65 | 0 | −2,52 | D |
| NE | 2 / −2 | 2 / −2 | 2 / −2 | 1 / −2 | 3 / −3 | 2,06 | −2,24 | 0 | −3,77 | D |
| RN | 2 / −2 | 2 / −3 | 3 / −3 | 1 / −2 | 3 / −3 | 2,18 | −2,59 | 0 | −4,47 | D |
| REC | 2 / −2* | 2 / −3 | 3 / −3 | 2 / −3 | 3 / −3 | 2,35 | −2,76 | 0 | −4,93 | D |
| LR | 2 / −2 | 3 / −3 | 3 / −3 | 1 / −3 | 3 / −3 | 2,41 | −2,76 | 0 | −4,99 | D |
| DLF | 3 / −3 | 3 / −3 | 2 / −2 | 2 / −3 | 3 / −3 | 2,71 | −2,88 | 0 | −5,48 | D |

\* note imputée : pour LO, la non-reconnaissance des institutions répressives vaut, sur décision
de l'utilisateur, 3 pour l'objectif et les moyens, comme en Q12 ; pour ECO, PP, LFH, REN et REC,
l'absence de texte précis a conduit à imputer la note à partir des positions établies du parti.
Ajustement de PP : +0,5 (justice restaurative, TIG et lutte contre la surpopulation établis par
l'Acte I du 15 octobre 2026, sans texte précis sur les peines). Niveau 1 : aucune modalité vide ;
seul REN est un cas limite (0,20 du seuil de D). Lecture :
- **A et B** défendent tous deux des alternatives à la prison ; A s'en distingue par l'interdiction
  des courtes peines (amendements LFI de mars et avril 2026), le retour à la justice des
  mineurs d'avant 2021 et l'arrêt des centres éducatifs fermés (plan Enfance du 19 novembre 2026).
- **C** : REN et LFH veulent exécuter les peines prononcées (suppression du juge de l'application
  des peines pour REN, « plus de peine sans exécution » pour LFH) sans peines planchers.
- **D** : les peines planchers de HOR visent les violences graves et les atteintes aux
  dépositaires de l'autorité publique, sans règle de récidive, d'où une note de sévérité plus basse
  que celles de LR, NE, DLF, RN et REC. HOR reste en D par ses 30 000 places et la suppression du
  juge de l'application des peines. DLF vise l'ordonnance de 1945, déjà remplacée en 2021.
- Un premier classement par seuils sur S, sans étalonnage, donnait LO seule en A, LFH seule en C
  et sept partis en D, sans correspondre à la doctrine ; il a été écarté.

**Exemple : Q13 Exécutif et Justice** (cadre au 20 décembre 2026 : procureurs nommés après avis
simple du CSM, article 65 de la Constitution ; instructions individuelles du ministre interdites
depuis la loi du 25 juillet 2013, article 30 du code de procédure pénale ; subordination
hiérarchique du parquet jugée conforme à la Constitution le 8 décembre 2017 ; question prioritaire
de constitutionnalité depuis 2008 ; primauté des traités sur la loi, article 55 ; CEDH ratifiée en
1974 ; magistrats libres de se syndiquer ; Cour de justice de la République depuis 1993 ;
état d'urgence de la loi de 1955 et loi SILT de 2017). Axe : + indépendance de la justice face au
pouvoir politique, − autorité de l'exécutif et du peuple sur les juges. Les quatre groupes suivent
ce gradient :
- **A** : justice totalement indépendante, qui peut bloquer les décisions du gouvernement contraires
  aux droits fondamentaux (parquet détaché, fin de la Cour de justice de la République et des
  régimes d'exception) ;
- **B** : le gouvernement fixe les orientations pénales mais ne choisit plus seul les procureurs
  (avis conforme du CSM, procureur général élu) et perd ses pleins pouvoirs de crise (article 16) ;
- **C** : juges indépendants pour juger, mais le gouvernement peut peser sur le choix des affaires
  via le procureur (instructions individuelles, syndicats de magistrats interdits, référendum si
  une réforme est bloquée) ;
- **D** : le gouvernement et le peuple ont le dernier mot, y compris face à la CEDH et au Conseil
  constitutionnel (article 55 révisé, « censurer la censure », article 11 élargi).

Indicateurs et poids : parquet (1) ; juges constitutionnels et européens (1) ; statut et discipline
des magistrats (0,75) ; pouvoirs d'exception (1). Hors champ : police et contrôle de la police (Q12),
peines (Q11). Charge croisée vers l'axe international : neutralisée (0, section 2.3).

| Parti | Parquet | Juges const. et europ. | Statut | Exception | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3* | 3 / +3* | 3 / +3* | 3 / +3* | 3,00 | +3,00 | +6,00 | A |
| LFI | 2 / +3 | 1 / +1* | 2 / +2 | 3 / +3 | 2,00 | +2,27 | +3,78 | A (cas limite) |
| ECO | 3 / +3 | 1 / +1 | 0 / +1* | 3 / +3 | 1,87 | +2,07 | +3,35 | A (cas limite) |
| LFH | 3 / +3 | 0 / +2* | 1 / +1 | 0 / +1 | 1,00 | +1,80 | +2,40 | B |
| PCF | 2 / +2 | 0 / +1 | 1 / +1 | 1 / +1* | 1,00 | +1,27 | +1,69 | B (cas limite) |
| PP | 1 / +1* | 1 / +1 | 0 / 0* | 0 / +1* | 0,53 | +0,80 | +0,94 | B (cas limite) |
| REN | 1 / −1* | 2 / −1 | 1 / −1 | 1 / −1 | 1,27 | −1,00 | −1,42 | C |
| NE | 1 / −1* | 3 / −3 | 2 / −2 | 1 / −1* | 1,73 | −1,73 | −2,73 | D |
| DLF | 1 / −1* | 3 / −3 | 2 / −2 | 1 / −1* | 1,73 | −1,73 | −2,73 | D |
| RN | 1 / −1* | 3 / −3 | 2 / −2 | 1 / −2* | 1,73 | −2,00 | −3,16 | D |
| HOR | 2 / −3 | 0 / −1* | 2 / −3 | 2 / −2 | 1,47 | −2,20 | −3,28 | C (cas limite) |
| REC | 2 / −2* | 3 / −3 | 2 / −3 | 1 / −2* | 2,00 | −2,47 | −4,11 | D |
| LR | 2 / −2* | 3 / −3 | 3 / −3 | 3 / −3 | 2,73 | −2,73 | −5,22 | D |

\* note imputée : pour LO, faute de toute source, par la règle appliquée en Q11 et Q12 ; pour les
autres partis, à partir de leurs positions voisines ou des votes de leur groupe. Votes utilisés :
Sénat, 16/07/2013, fin des instructions individuelles (SER, CRCE et UCI pour, LR contre) ; Sénat,
20/10/2025, prééminence des lois de la République (LR, UCI et Indépendants pour, SER, GEST et
CRCE-K contre, RDPI abstenu) ; Sénat, 06/11/2025, révision limitée à l'article 89 (gauche et RDPI
pour, LR, UCI et Indépendants contre) ; Assemblée, 18/07/2023, loi organique sur le corps judiciaire
(LFI contre, Écologistes abstenus) ; Assemblée, 07/12/2023, proposition de loi constitutionnelle
« souveraineté » (RN et LR pour l'article 7). Lecture :
- Les seuils fixes donnaient LO seule en A. Règle « pas de singleton » : les seuils de Jenks, la
  classification hiérarchique et les k-médoïdes font tous entrer LFI et ECO dans le groupe de LO
  (LFI est le plus proche de LO) et regroupent LFH, PCF et PP en B. Ils divergent à droite ;
  l'utilisateur a retenu le lien complet (C : REN, HOR ; D : NE, DLF, RN, REC, LR). Jenks donnait
  C : REN, NE, DLF, RN, HOR et D : REC, LR ; les k-médoïdes D : HOR, LR.
- HOR a un S de groupe D mais se distingue du bloc D par l'absence de mise en cause de la CEDH et
  du Conseil constitutionnel ; il rejoint REN sur le maintien de l'architecture constitutionnelle.
- L'avis conforme du CSM est porté par ECO (A), par LFH (alignement sur les juges) et par le PS ;
  il n'est pas sourcé pour PP.


**Exemple : Q9 Mix énergétique** (cadre au 20 décembre 2026 : programmation pluriannuelle de
l'énergie 2026-2035 fixée par le décret n° 2026-76 du 12 février 2026, sans loi préalable : six
EPR2, premier en service visé en 2038 ; éolien en mer 15 GW en 2035 ; éolien terrestre 35 à 40 GW
en 2035, renouvellement des parcs privilégié ; rythme des aides à l'éolien terrestre et au solaire
plafonné jusqu'au 31 décembre 2028 ; nucléaire 68 % et renouvelables 27 % de l'électricité
produite en 2025). Axe : + sortie du nucléaire et renouvelables, − tout nucléaire et arrêt des
renouvelables. Les quatre groupes suivent ce gradient, la place des renouvelables séparant B, C
et D :
- **A** : sortie progressive du nucléaire (pas de nouveaux réacteurs) et 100 % de renouvelables ;
- **B** : nucléaire et renouvelables développés ensemble contre les fossiles ;
- **C** : nucléaire d'abord, renouvelables sans aides publiques, là où elles sont rentables ;
- **D** : tout nucléaire, moratoire sur les nouveaux projets éoliens et solaires.

Indicateurs et poids : nucléaire (1) ; renouvelables (1) ; sobriété et consommation (0,75,
recoupe Q10) ; sortie des fossiles (0,75 : électrification, voiture thermique, zones à faibles
émissions). Hors champ : nationalisation d'EDF, de TotalEnergies et d'Engie, sortie du marché
européen de l'électricité (État contre marché et souveraineté, Q17 et axe économique). Pas de
charge croisée.

| Parti | Nucléaire | Renouvelables | Sobriété | Fossiles | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| ECO | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| LFI | 3 / +3 | 3 / +3 | 2 / +3 | 2 / +3 | 2,57 | +3,00 | +5,57 | A |
| PP | 1 / −1 | 2 / +2 | 1 / +1 | 2 / +2 | 1,50 | +0,93 | +1,39 | B (cas limite) |
| LO | 0 / 0* | 0 / +1* | 0 / +1* | 0 / +1* | 0,00 | +0,71 | +0,71 | B (cas limite) |
| LFH | 1 / −1 | 1 / +1 | 1 / +1 | 1 / +1 | 1,00 | +0,43 | +0,57 | B (cas limite) |
| REN | 2 / −2 | 1 / +1 | 1 / 0 | 2 / +1 | 1,50 | −0,07 | −0,11 | B (cas limite) |
| PCF | 2 / −2 | 1 / +1 | 1 / −1 | 1 / +1 | 1,29 | −0,29 | −0,41 | B (cas limite) |
| HOR | 3 / −3 | 1 / −1 | 1 / 0 | 1 / +1 | 1,57 | −0,93 | −1,41 | C |
| LR | 2 / −2 | 2 / −2 | 1 / −1 | 0 / 0* | 1,36 | −1,36 | −1,97 | C |
| NE | 2 / −2 | 2 / −2 | 1 / −1 | 1 / 0 | 1,57 | −1,36 | −2,07 | C (cas limite) |
| DLF | 3 / −3 | 2 / −2 | 1 / 0 | 2 / −2 | 2,07 | −1,86 | −3,14 | D |
| REC | 3 / −3 | 3 / −3 | 1 / −2 | 2 / −3 | 2,36 | −2,79 | −4,97 | D |
| RN | 2 / −3 | 3 / −3 | 1 / −1 | 1 / −1* | 1,86 | −2,14 | −3,47 | D |

\* note imputée : LO, sans position sur le mix ; LR, aucune mesure sur les fossiles ; RN, fossiles.
Les notes de REC sont sourcées par son programme européen de 2024 (arrêt de tous les financements de
l'éolien, abrogation du Pacte vert, gaz de schiste), repris par Votons 2027 le 01/06/2026. Lecture :
- Découpages comparés. Seuils : PP seul en B (singleton). Jenks : B = LO, PP, LFH, REN, PCF ;
  C = HOR, LR, NE ; D = DLF, RN, REC. Ward et lien complet : B = LO, PP, LFH ; C = PCF, REN, HOR ;
  D = toute la droite. Lien moyen : LO seul. k-médoïdes : C = HOR, LR, NE, RN ; D = DLF, REC.
  L'utilisateur a retenu Jenks, qui garde la différence entre la fin des subventions aux
  renouvelables (C) et le moratoire (D).
- Sensibilité : avec des poids 1, 1, 0,5, 0,5, les seuils donnent le découpage de Ward ; avec
  1, 1, 1, 1 ou 1,5, 1, 0,75, 0,75, PP reste seul en B.
- Le PCF, favorable à de nouveaux EPR, rejoint B par la place qu'il donne aussi aux renouvelables ;
  sa position sur la nationalisation de l'énergie est traitée dans Q17.

**Exemple : Q10 Rôle de l'État dans la transition** (cadre au 20 décembre 2026 : loi d'urgence
agricole adoptée définitivement le 22 juillet 2026, validée par le Conseil constitutionnel le
14 août 2026 avec des réserves, promulguée le 18 août 2026 ; elle réintroduit par dérogation
l'acétamipride et le flupyradifurone, interdits depuis 2018 ; la loi Duplomb avait été censurée sur
ce point le 7 août 2025 ; suppression des zones à faibles émissions et assouplissement du zéro
artificialisation nette censurés comme cavaliers législatifs par la décision n° 2026-903 DC du
21 mai 2026). Axe : + l'État planifie et contraint, − le marché et l'innovation fixent le rythme. Les
quatre groupes suivent ce gradient :
- **A** : planifier et contraindre les modes de production et de consommation ;
- **B** : fixer des objectifs et les financer par l'investissement public et des normes
  progressives, sans bouleverser les modes de vie ;
- **C** : garder les objectifs climatiques sans nouvelle contrainte (innovation et aides plutôt
  qu'interdictions, pas de surtransposition) ;
- **D** : laisser le marché fixer le rythme (suppression des ZFE et du Pacte vert, pesticides
  interdits rouverts).

Indicateurs et poids : planification et objectifs (1) ; normes sur les entreprises et
l'agriculture, pesticides compris (1) ; modes de vie et consommation, hors ZFE et voitures
thermiques déjà comptés en Q9 (1) ; climat face au pouvoir d'achat et à la croissance (0,75) ; qui paie : taxation
des superprofits et des grandes fortunes, ou refus de tout impôt nouveau (0,75, repris de la
question « Financement » écartée ; la fiscalité générale reste dans Q1). Charges croisées : 0,5 sur l'axe sociétal (modes de vie) et 0,5 sur
l'axe économique (État face au marché).

| Parti | Planif. | Normes | Modes de vie | Climat / pouv. d'achat | Qui paie | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|---|
| ECO | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| LFI | 3 / +3 | 3 / +3 | 3 / +3 | 2 / +2 | 3 / +3 | 2,83 | +2,83 | +5,51 | A |
| LO | 2 / +3 | 1 / +2* | 0 / +1* | 1 / +1* | 3 / +3 | 1,33 | +2,00 | +2,89 | B |
| PP | 2 / +2 | 1 / +2 | 1 / +1 | 1 / +1 | 3 / +3 | 1,56 | +1,78 | +2,70 | B |
| LFH | 2 / +2 | 2 / +1 | 1 / +1* | 1 / +1 | 2 / +1 | 1,61 | +1,22 | +1,88 | B |
| PCF | 2 / +2* | 1 / +2 | 1 / −1* | 1 / −1 | 2 / +2 | 1,39 | +0,83 | +1,22 | B (cas limite) |
| REN | 1 / +1 | 1 / −1 | 1 / 0* | 1 / 0 | 2 / −1 | 1,17 | −0,17 | −0,23 | C |
| HOR | 1 / −1 | 2 / −2 | 2 / −2 | 2 / −1 | 2 / −2 | 1,78 | −1,61 | −2,57 | C (cas limite) |
| DLF | 2 / −1 | 1 / −1 | 2 / −3 | 2 / −2 | 2 / −1 | 1,78 | −1,61 | −2,57 | C (cas limite) |
| LR | 2 / −2 | 3 / −3 | 2 / −2 | 1 / −2 | 2 / −2 | 2,06 | −2,22 | −3,74 | D |
| NE | 2 / −2 | 2 / −3 | 1 / −2 | 2 / −2 | 2 / −3 | 1,78 | −2,39 | −3,80 | D |
| REC | 3 / −3 | 3 / −3 | 2 / −2 | 2 / −3 | 2 / −2 | 2,44 | −2,61 | −4,74 | D |
| RN | 2 / −3 | 3 / −3 | 2 / −3 | 2 / −3 | 3 / −3 | 2,39 | −3,00 | −5,39 | D |

\* note imputée : pour LO, par la règle appliquée en Q11 à Q13 ; pour PCF, planification par
corrélation avec la gauche hors LFI et modes de vie par déduction de la priorité donnée à la
production ; pour REN et LFH, modes de vie sans proposition. Votes utilisés : Assemblée, 20/07/2026,
loi d'urgence agricole (RN 122 pour, DR 48, UDR 17, EPR 51 pour et 15 contre, HOR 24 pour et 3 contre ;
LFI, SOC, ECOS et GDR contre) ; Assemblée, 08/07/2025, loi Duplomb ; Assemblée, 14/04/2026, loi de
simplification supprimant les ZFE ; Parlement européen, 16 et 17/12/2025 (allègement du devoir de
vigilance et de la déforestation : Knafo, RN et LR pour), 27/10/2026 (Assemblée, suppression de
la surtaxe sur les grandes entreprises : RN, EPR, HOR et UDR majoritairement pour, gauche contre),
10/02/2026 (loi climat 2040 : Knafo pour,
RN et LR contre) et 15/12/2026 (normes CO2 des voitures : Knafo, RN, LFI et Écologistes contre).
Lecture :
- Découpages comparés (avec le cinquième indicateur). Les seuils donnent C = PCF, REN et
  D = HOR, DLF, LR, NE, REC, RN ; le lien moyen et le lien complet laissent REN seul. Ward, Jenks et
  les k-médoïdes donnent le même découpage, retenu par l'utilisateur sur les k-médoïdes avant la
  fusion (à quatre indicateurs, Jenks et Ward différaient). Il sépare les partis qui s'opposent aux contraintes sans programme de
  dérégulation chiffré (C : REN, HOR, DLF) de ceux qui dérégulent activement (D : LR, NE, RN, REC).
- Reconquête : le programme européen de 2024 (abroger le Pacte vert) fonde ses notes. Les
  sources qui lui prêtent un scepticisme climatique (Greenpeace, Reporterre, ÉlyséeScope) sont
  hors consensus ou sans citation datée : elles ne servent pas à coder. Le vote de S. Knafo en
  faveur de la loi climat 2040 va dans le sens inverse.
- Debout la France garde des objectifs d'émissions, un plan pluriannuel de l'énergie et des aides
  plutôt que des interdictions, mais supprime les ZFE et l'interdiction des thermiques en 2035 :
  il est en C par les k-médoïdes, alors que son S le place sous le seuil D.

**Exemple : Q15 Union européenne** (cadre au 20 décembre 2026 : traité de Lisbonne et article 88-1
de la Constitution ; premier emprunt commun avec le plan de relance de 2020 ; proposition de cadre
financier 2028-2034 d'environ 2 000 milliards d'euros en discussion ; contribution française
inscrite au projet de loi de finances 2027 ; négociations d'adhésion de l'Ukraine et de la Moldavie
ouvertes ; Sénat, 20/10/2025, proposition de loi constitutionnelle sur la prééminence des lois de
la République ; accord de coalition LFI-Écologistes approuvé le 13/12/2026). Axe : + rompre avec
l'UE ou la réduire, − aller vers une Europe fédérale. Les quatre groupes suivent ce gradient :
- **A** : sortir de l'UE ou la réduire à une coopération entre nations ;
- **B** : rester, mais renégocier les traités et suspendre les règles qui bloquent les choix
  nationaux ;
- **C** : garder les institutions et renforcer l'Europe sur des projets communs ;
- **D** : aller vers une Europe fédérale.

Indicateurs et poids : traités et règles communes (1) ; primauté du droit (0,75, recoupe Q13) ;
décisions et élargissement (1) ; budget et dette communs (1, sur le principe budgétaire seulement :
les emprunts de défense relèvent de Q14).

| Parti | Traités | Primauté | Décisions | Budget | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| DLF | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| RN | 2 / +1 | 3 / +3 | 2 / +2 | 3 / +3 | 2,47 | +2,20 | +4,01 | A (cas limite) |
| REC | 3 / +2 | 3 / +3 | 3 / +3 | 1 / +1 | 2,47 | +2,20 | +4,01 | A (cas limite) |
| LR | 2 / +1 | 3 / +3 | 2 / +2 | 2 / +1 | 2,20 | +1,67 | +2,89 | B |
| PCF | 2 / +2 | 1 / +1* | 1 / +1* | 1 / +1* | 1,27 | +1,27 | +1,80 | B |
| LO | 3 / +1* | 2 / +2* | 2 / +1* | 2 / 0* | 2,27 | +0,93 | +1,64 | B (convention) |
| LFI | 3 / +1 | 2 / +2 | 2 / +1 | 2 / 0 | 2,27 | +0,93 | +1,64 | B (cas limite) |
| NE | 2 / +1 | 2 / +2 | 1 / +1 | 1 / 0 | 1,47 | +0,93 | +1,39 | B (cas limite) |
| LFH | 1 / 0 | 1 / 0 | 2 / −1 | 2 / −1 | 1,53 | −0,53 | −0,81 | C |
| HOR | 2 / −1 | 1 / −1* | 2 / −1 | 2 / −2 | 1,80 | −1,27 | −2,03 | C (cas limite) |
| REN | 3 / −3 | 1 / −1* | 2 / −2 | 3 / −3 | 2,33 | −2,33 | −4,15 | D |
| ECO | 3 / −3 | 1 / 0 | 3 / −3 | 3 / −3 | 2,60 | −2,40 | −4,48 | D |
| PP | 3 / −3 | 1 / −1* | 3 / −3 | 3 / −3 | 2,60 | −2,60 | −4,85 | D |

\* note imputée. Lutte ouvrière, qui combat « l'Europe des capitalistes » sans réclamer le retour
aux États souverains, est arrimée à LFI par convention décidée par l'utilisateur pour cette
question : elle en reprend les notes, toutes imputées, et sa confiance est faible. Votes utilisés
(Parlement européen, HowTheyVote.eu) : révision des traités (22/11/2023), conséquences
institutionnelles de l'élargissement (22/10/2025), stratégie d'élargissement (11/03/2026), cadre
financier 2028-2034 (28/04/2026). Lecture :
- Découpages comparés. Jenks et k-médoïdes : A = DLF, RN, REC ; B = LO, LFI, PCF, LR, NE ;
  C = LFH, HOR ; D = ECO, PP, REN. Les seuils mettent NE en C. Ward et le lien complet mettent LR
  en A, ce qui contredit son attachement déclaré au projet européen ; le lien moyen laisse des
  partis seuls. Sensibilité : avec la primauté à 0,5, seul DLF reste en A.
- L'accord LFI-Écologistes rapproche LFI d'une révision négociée des traités (pas de
  « désobéissance », fin de l'unanimité fiscale, budget européen à 2 %), sans changer sa modalité.
- Une fiche externe (Gemini) classait LO, LFI et le PCF en A et prêtait au RN un vote contre
  l'emprunt de défense ReArm : les sources lues contredisent ces deux points (LO refuse le retour
  aux États souverains ; le RN a voté pour ReArm le 16/12/2025).
- Simulations sur l'axe international : sur Q15 seule, la gauche critique et la droite
  souverainiste du groupe B sont confondues (−0,33). Une charge de −0,5 de Q5 (immigration) les
  sépare (+0,25 contre −0,50), une charge de −1 pousse la gauche radicale au niveau de
  Renaissance (+0,60). L'utilisateur retient −0,5, fixé le 21/12/2026 à la fin du thème
  international (section 2.3).

**Exemple : Q14 Défense et alliances** (cadre au 20 décembre 2026 : France hors du commandement intégré de l'OTAN de 1966 à 2009 ; engagement des alliés à 5 % du PIB en 2035 (sommet de 2025) ; loi de programmation militaire 2024-2030 et actualisation en cours ; ReArm Europe voté au Parlement européen le 16/12/2025 ; accord de coalition LFI-Écologistes approuvé le 13/12/2026). Axe : + sortir de l'OTAN et refuser le réarmement, − rester dans l'OTAN et réarmer. Les quatre groupes ne suivent pas un gradient unique : B oppose défense nationale et C défense européenne.
- **A** : sortir de l'OTAN, ne pas augmenter le budget militaire ;
- **B** : quitter le commandement intégré, défense nationale, pas de défense européenne intégrée ;
- **C** : défense européenne commune et soutien armé à l'Ukraine ;
- **D** : rester pleinement dans l'OTAN, réarmer, coopérer entre États.

Indicateurs et poids : OTAN (1) ; défense européenne (1) ; effort militaire (0,75) ; Ukraine et Russie (0,75).

| Parti | OTAN | Déf. eur. | Effort | Ukraine | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 3 / +3 | 2 / +3 | 3 / +3 | 2 / +2 | 2,50 | +2,79 | +5,11 | A |
| PCF | 3 / +3 | 2 / +2 | 3 / +3 | 2 / +2 | 2,50 | +2,50 | +4,58 | A |
| DLF | 3 / +2 | 3 / +3 | 2 / −1 | 3 / +3 | 2,79 | +1,86 | +3,58 | B |
| RN | 2 / +1 | 3 / +2 | 2 / −1 | 3 / +2 | 2,50 | +1,07 | +1,96 | B |
| LFI | 3 / +2 | 2 / 0 | 2 / +2 | 2 / 0 | 2,29 | +1,00 | +1,76 | A (k-médoïdes) |
| REC | 2 / +1 | 3 / +3 | 2 / −2 | 2 / +1 | 2,29 | +0,93 | +1,64 | B |
| ECO | 2 / +1 | 3 / −2 | 1 / 0* | 3 / −3 | 2,29 | −0,93 | −1,64 | C |
| NE | 2 / −2 | 2 / 0 | 2 / −2 | 2 / −2 | 2,00 | −1,43 | −2,38 | D |
| LFH | 2 / −1 | 3 / −2 | 2 / −2 | 2 / −2 | 2,29 | −1,71 | −3,02 | C |
| LR | 3 / −2 | 2 / −1 | 3 / −3 | 2 / −2 | 2,50 | −1,93 | −3,54 | D |
| PP | 2 / −1 | 3 / −3 | 2 / −2 | 3 / −3 | 2,50 | −2,21 | −4,06 | C |
| REN | 2 / −2 | 3 / −3 | 3 / −3 | 3 / −3 | 2,71 | −2,71 | −5,17 | C |
| HOR | 3 / −3 | 2 / −2 | 3 / −3 | 3 / −3 | 2,71 | −2,71 | −5,17 | D |

\* note imputée. Lecture :
- Découpages comparés. K-médoïdes retenus (choix de l'utilisateur) : A = LO, LFI, PCF ; B = DLF, RN, REC ;
  C = ECO, PP, LFH, REN ; D = HOR, LR, NE. Jenks : A = LO, PCF, DLF ; B = LFI, RN, REC ;
  C = ECO, LFH, LR, NE ; D = PP, REN, HOR. Les seuils mettent LFI et REC en B et LR en D, avec
  ECO seule en C. Ward, lien moyen et lien complet laissent ECO seule, ce qui est exclu (pas de
  singleton).
- Les modalités C et D s'opposent sur la défense nationale ou européenne, pas sur l'attachement à
  l'OTAN : tous restent dans l'Alliance. REN, proche de D par son effort militaire, est en C par
  sa défense européenne.
- Reconquête : programme Défense du 17/02/2022 (source datée, pas de texte 2026) ; confiance
  moyenne. LR : tribune du 14/07/2026, source de parti corroborée par Poliscope ; confiance
  moyenne. Le JDD (groupe Bolloré) et Civiqo n'ont pas pu être lus.
- Une fiche externe (Gemini) prêtait au RN un vote contre ReArm Europe : le RN a voté pour le
  16/12/2025.
- Charge croisée de Q14 : aucune (décision du 21/12/2026, section 2.3).

**Exemple : Q17 Politique commerciale** (cadre au 21 décembre 2026 : politique commerciale de
compétence exclusive de l'Union (article 207 du TFUE) ; CETA appliqué à titre provisoire depuis
2017, ratification votée par l'Assemblée le 23/07/2019 et rejetée par le Sénat le 21/03/2024 ;
accord UE-Mercosur appliqué depuis le 01/05/2026 malgré le vote contre de la France ; accords avec
le Mexique (08/07/2026) et l'Indonésie (16/12/2026) approuvés par le Parlement européen ; mécanisme
d'ajustement carbone aux frontières étendu le 15/09/2026). Axe : + rupture avec les accords et
protection aux frontières, − libre-échange assumé.
- **A** : sortir des accords et relever les droits de douane ;
- **B** : refuser les nouveaux accords, protéger le marché à l'échelle européenne ;
- **C** : accepter les accords au cas par cas, sous réciprocité et sauvegardes ;
- **D** : signer de nouveaux accords avec clauses miroirs.

Indicateurs et poids : accords en vigueur (0,75) ; nouveaux accords (1) ; barrières aux frontières
(1) ; principe affiché (0,75 ; trois degrés : +3 refus a priori ou veto, de +1 à −1 accords sous
conditions, −3 libre-échange assumé).

| Parti | En vigueur | Nouveaux | Barrières | Principe | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | — | — | 0 / −1 | 1 / 0 | 0,43 | −0,57 | +6,00 (clause R ; −0,65 sans) | A |
| LFI | 3 / +3 | 3 / +3 | 3 / +3 | 3 / +3 | 3,00 | +3,00 | +6,00 | A |
| DLF | 3 / +3 | 3 / +3 | 3 / +3 | 2 / +2 | 2,79 | +2,79 | +5,37 | A |
| REC | 3 / +2 | 3 / +3 | 3 / +3 | 2 / +2 | 2,79 | +2,57 | +4,96 | A |
| PCF | 3 / +3 | 2 / +3 | 2 / +2 | 2 / +3 | 2,21 | +2,71 | +4,72 | A |
| RN | 3 / +2 | 3 / +2 | 3 / +3 | 2 / +2 | 2,79 | +2,29 | +4,41 | A |
| ECO | 2 / +1 | 3 / +2 | 3 / +2 | 2 / +2 | 2,57 | +1,79 | +3,32 | B |
| PP | 2 / +1 | 3 / +2 | 3 / +1 | 2 / +1 | 2,57 | +1,29 | +2,39 | B |
| LFH | 1 / +1 | 1 / +2* | 3 / +2 | 2 / 0 | 1,79 | +1,36 | +2,16 | B |
| LR | 3 / +2 | 3 / −1 | 3 / +1 | 2 / −1 | 2,79 | +0,21 | +0,41 | C |
| NE | 2 / +1 | 2 / −2 | 2 / +1 | 2 / −3 | 2,00 | −0,71 | −1,19 | C |
| REN | 2 / −1 | 3 / −3 | 2 / +1 | 2 / −1 | 2,29 | −1,00 | −1,76 | D |
| HOR | 2 / −1 | 3 / −3 | 3 / +1 | 2 / −1 | 2,57 | −1,00 | −1,86 | D |

\* note imputée. Lecture :
- Découpages comparés. Ward, lien moyen, lien complet, Jenks et k-médoïdes donnent le même
  découpage, retenu par l'utilisateur. Les seuils laissent LR seul en C (exclu : pas de
  singleton) et placent NE, REN et HOR en D par le niveau 2. Sensibilité aux poids (1/1/1/1,
  0,5/1/1/0,5, 1/1/0,75/0,75) : les seuils gardent le singleton LR ; le découpage retenu est
  stable. REN et HOR (niveau 1 : C) sont des cas limites ; confiance moyenne.
- LO : première application de la clause « position révolutionnaire ». Ses notes (refus du
  protectionnisme, brochure du 26/06/2026 citée par Komune, aucune position sur les accords, pas
  d'élus) la placeraient en C ; la clause porte son score au maximum des autres partis (LFI,
  +6,00) sans le dépasser. Elle n'est plus arrimée à LFI sur cette question.
- LFH : pas d'élus, donc aucun vote. Notes sourcées par le programme (propositions 087, 090,
  091), les chroniques des 25/02 et 06/03/2026 (Polradar) et deux déclarations de 2019 ; note
  du nouvel indicateur 2 imputée par l'utilisateur à partir de la doctrine (évaluation des
  accords à l'unanimité, « libre-échange maîtrisé »). Une fiche externe (Gemini) attribuait à
  Villepin la proposition 241 (OMC, exception culturelle) : elle relève de Debout la France
  (livret « Affaires étrangères », 17/04/2025). Ses affirmations sur un « traité fantôme », un
  message sur X de juillet 2025 et une intervention sur BFMTV de mai 2025 sont restées sans lien
  vérifiable.
- LR : deux votes contre la ratification du CETA (Assemblée 2019, 96 contre 1 ; Sénat 2024, 96
  contre 19) ; d'où 3 / +2 sur les accords en vigueur.
- RN : pas de programme 2027 ; notes fondées sur les programmes de 2024, les déclarations de
  2026 et les votes.
- Pages non lues : Lutte ouvrière (403), La France humaniste (403), Ifri (403), Civiqo (429),
  L'Opinion, Le Monde, Le Figaro, Europe 1 et JDD (murs anti-robots). Elles sont inscrites
  « non lu » et ne fondent aucune note.
- Charge croisée de Q17 : aucune ; une charge de +0,25 vers l'axe économique a été simulée et non
  retenue (décision du 21/12/2026, section 2.3).

**Exemple : Q16 Éducation** (cadre au 20 décembre 2026 : collège unique depuis la loi Haby de
1975 ; instruction obligatoire de 3 à 16 ans et obligation de formation jusqu'à 18 ans depuis la
loi du 26 juillet 2019 ; Parcoursup depuis 2018 ; groupes de besoins validés par le Conseil d'État
le 27 février 2026, facultatifs et limités à la 6e et à la 5e à la rentrée 2026 ; brevet non exigé
pour entrer en seconde, annonce du 17 janvier 2025 ; téléphone interdit au collège, et au lycée à
la rentrée 2026 ; expérimentation de l'uniforme close en 2026 ; écoles privées sous contrat
financées par l'État, loi Debré de 1959 et loi Carle de 2009). Axe : + école commune, égalitaire
et ouverte, − école d'autorité, de sélection au mérite et de libre choix. Les quatre groupes
suivent ce gradient :
- **A** : même parcours pour tous jusqu'à 18 ans, sans sélection à l'université, privé intégré au
  public ou privé de financement s'il ne respecte pas la mixité ;
- **B** : plus de moyens et une mixité sociale imposée aussi au privé, dans le cadre du collège
  unique et de la carte scolaire ;
- **C** : plus d'exigence et d'autorité dans l'école actuelle (groupes de niveau, barème des
  sanctions, établissements autonomes) ;
- **D** : retour à l'autorité et à la sélection au mérite (fin du collège unique, classes de
  niveau, uniforme, histoire de France, libre choix de l'école).

Indicateurs et poids :
- autorité et discipline (1) : cœur du pôle « autoritaire », propre à l'école, l'indicateur le plus
  clivant ;
- sélection et orientation (1) : pôle « élitiste » (collège unique, Parcoursup, groupes de niveau,
  examens d'entrée), le mieux sourcé ;
- mixité et école privée (1) : seul indicateur qui sépare la gauche en interne (intégration du
  privé contre simple obligation de mixité) et le centre de NE (carte scolaire supprimée) ;
- contenus et transmission (0,75) : recoupe Q6 (histoire, culture) et Q7 (éducation à la
  sexualité, laïcité) ; poids réduit pour limiter le double compte ; partis peu engagés (M = 1).

Charges croisées (section 2.3) : 0,5 sur l'axe sociétal (autorité et contenus touchent aux
valeurs) ; 0,25 sur l'axe économique (un indicateur sur quatre relève d'une logique de marché).

| Parti | Autorité | Sélection | Mixité et privé | Contenus | M̄ | Ō | S | Modalité |
|---|---|---|---|---|---|---|---|---|
| LO | 1 / +3 | 3 / +3* | 3 / +3* | 1 / +2* | 2,07 | +2,80 | +4,73 | A |
| LFI | 2 / +3 | 3 / +3 | 2 / +3 | 1 / +2 | 2,07 | +2,80 | +4,73 | A |
| ECO | 1 / +2 | 2 / +2 | 3 / +3 | 1 / +2 | 1,80 | +2,27 | +3,63 | A (cas limite) |
| PCF | 0 / +1* | 2 / +2 | 1 / +2* | 1 / +1 | 1,00 | +1,53 | +2,04 | B |
| LFH | 0 / +1 | 1 / +1 | 2 / +2 | 1 / +1 | 1,00 | +1,27 | +1,69 | B (cas limite) |
| PP | 0 / +1 | 0 / +1* | 2 / +2 | 0 / +1 | 0,53 | +1,27 | +1,49 | B (cas limite) |
| HOR | 1 / −1 | 1 / −1 | 0 / 0* | 1 / −1 | 0,73 | −0,73 | −0,91 | C |
| REN | 2 / −2 | 2 / −2 | 0 / 0* | 1 / −1 | 1,27 | −1,27 | −1,80 | C |
| RN | 2 / −3 | 3 / −2 | 0 / −1* | 1 / −2 | 1,53 | −2,00 | −3,02 | D |
| NE | 1 / −2 | 2 / −3 | 3 / −3 | 1 / −2 | 1,80 | −2,53 | −4,05 | D |
| REC | 2 / −2 | 3 / −3 | 1 / −2* | 2 / −3 | 2,00 | −2,47 | −4,11 | D |
| LR | 2 / −2 | 3 / −3 | 2 / −3 | 1 / −2 | 2,07 | −2,53 | −4,28 | D |
| DLF | 3 / −3 | 3 / −3 | 1 / −1 | 2 / −3 | 2,27 | −2,47 | −4,33 | D |

\* note imputée : pour LO, par la règle appliquée en Q11 à Q13 ; pour PCF, par corrélation avec la
gauche hors LFI ; pour REN, HOR et RN, aucune proposition sur le privé ; pour REC, par corrélation
avec LR et NE (libre choix de l'école). Lecture :
- Découpages comparés. Seuils : A = LO, LFI ; B = ECO, PCF, LFH ; C = PP, HOR, REN ; D = droite.
  Jenks, Ward, lien moyen et k-médoïdes s'accordent sur A = LO, LFI, ECO et B = PCF, PP, LFH
  (ECO est à 1,73 de LO et 2,60 de LFH ; PP à 1,32 de LFH). Ward, lien moyen et k-médoïdes mettent
  RN avec REN et HOR (distance RN-REN 1,94, due à la note imputée sur le privé) ; le lien complet
  laisse HOR seul. L'utilisateur a retenu Jenks : C = REN, HOR ; D = RN, NE, REC, LR, DLF.
- Sensibilité : avec des poids 1, 1, 1, 1 ou 1, 1, 0,75, 0,75, l'ordre des S et le découpage ne
  changent pas ; avec le privé à 0,5, LFH passe sous le seuil de B.
- La sélection à l'université sépare A de B pour PP et LFH, mais pas pour le PCF, qui veut abroger
  Parcoursup ; le PCF reste en B par sa position sur le privé et l'absence de mesure sur l'autorité.

## 2. Calculs

### 2.1 Codage ordinal et distance

Chaque réponse est ramenée sur [0, 1] : A = 0, dernière modalité = 1, position intermédiaire
(« B/C ») = milieu. Ainsi les questions à 4 et à 5 modalités pèsent autant.

La proximité repose sur une distance de Manhattan pondérée et normalisée :

    d(x, p) = Σ w_q |x_q − p_q| / Σ w_q        proximité = 100 × (1 − d)

La distance de Manhattan (« city-block ») est la référence des tests de positionnement pour des
réponses ordinales (Louwerse et Rosema 2014, L03). Les questions qu'un parti ne code pas sont
ignorées pour lui (somme des poids limitée aux questions codées).

### 2.2 Pondération des questions

Le poids d'un thème est réparti également entre ses questions, puis normalisé :

| Thème | Poids | Justification |
|---|---|---|
| Économie et social | 1,0 | Pouvoir d'achat et système social : premières préoccupations (L11, L12, L13). |
| Sociétal et culturel | 1,0 | Immigration parmi les premières préoccupations (L11). |
| Régalien | 1,0 | Délinquance parmi les premières préoccupations (L11). |
| Écologie | 0,8 | Préoccupation importante mais secondaire (L12). |
| International | 0,6 | Enjeux internationaux au second plan pour les électeurs (L12) ; vous souhaitiez réduire leur poids. |

Pondérer par thème plutôt que par question évite qu'un thème pèse plus simplement parce qu'il
compte plus de questions (effet de sélection des questions, L01). Un multiplicateur par question
est possible (`multiplicateurs_questions`), avec une justification obligatoire. Aucun n'est
appliqué : toutes les questions ont un pouvoir discriminant élevé (η² de 0,79 à 1).

### 2.3 Une réponse qui compte sur un autre thème : les charges croisées

Interprétation retenue de votre demande (« une réponse peut pondérer la position d'une autre
réponse, éventuellement dans un autre thème ») : une question peut contribuer, avec un poids
réduit, à l'axe d'un autre thème. C'est la forme rigoureuse de ce lien. Une règle conditionnelle
du type « si A à telle question, alors… » exigerait d'estimer ces interactions sur des données de
répondants, que l'application n'a pas encore ; fixée à la main, elle introduirait un biais du
concepteur.

Deux charges croisées, justifiées par le **clivage transnational** qui associe immigration,
souveraineté nationale et rejet de l'intégration européenne (Hooghe et Marks 2018, L05 ; CHES
2024, L06) :

| Question | Axe touché | Charge | Effet |
|---|---|---|---|
| Q5 Immigration | International | −0,5 | Restreindre l'immigration tire vers le pôle « souveraineté » (active depuis le 21/12/2026). |
| Q13 Exécutif et Justice | International | 0 | Faire primer le droit national sur le droit européen tirerait vers le même pôle (neutralisée). |
| Q10 Rôle de l'État dans la transition | Sociétal | +0,5 | Les contraintes sur les modes de vie tirent vers le pôle « progressisme », leur refus vers le pôle « conservatisme » (active). |
| Q10 Rôle de l'État dans la transition | Économique | +0,5 | Planification et normes contre marché et innovation (active). |
| Q16 Éducation | Sociétal | +0,5 | L'école d'autorité et de transmission nationale tire vers le pôle « conservatisme » (active). |
| Q16 Éducation | Économique | +0,25 | Le libre choix de l'école et l'autonomie tirent vers le pôle « libéralisme » (active). |

Une charge négative inverse le sens de lecture de la question sur l'axe touché.

Les deux charges de Q16 (éducation), ajoutées le 20 décembre 2026, sont actives ; elles relèvent du recoupement entre école, valeurs et marché, pas du clivage transnational. **État au 21 décembre 2026 (fin du thème international) : la charge de Q5 est fixée à −0,5 ; celle de Q13 reste neutralisée (0)**, car elle abaisse la corrélation avec la position sur l'UE (0,94) et rapproche la gauche radicale du centre. Q14 (défense) et Q17 (politique commerciale) n'ont pas de charge croisée ; une charge de Q17 vers l'axe économique (+0,25, libre-échange et libéralisme économique) a été simulée (corrélation économique 0,98 → 1,00) et non retenue, car elle déplacerait DLF, RN et REC vers la redistribution. Les pôles de l'axe international sont renommés « Souveraineté, non-alignement, protection » et « OTAN, intégration UE, libre-échange ». Le mécanisme a été généralisé : `charges_modalites` permet à une modalité précise d'ajouter un point de valeur fixe à la moyenne d'un axe (par exemple Q8-D vers l'axe économique, aussi à 0 pour l'instant). Avec Q17 et la charge de Q5, l'axe International corrèle à 0,98 avec la position sur l'UE du CHES (voir 3.2).

Contrôle
empirique sur les partis présents dans le CHES 2024 (corrélation de rang de l'axe International) :

| Variante (simulation du 21/12/2026, Q14, Q15 et Q17 recodées) | avec la position sur l'UE | avec le nationalisme (inversé) |
|---|---|---|
| Sans charge croisée | 0,92 | 0,21 |
| **Q5 à −0,5 (retenu)** | **0,98** | **0,45** |
| Q5 à −1,0 | 0,97 | 0,46 |
| Q5 et Q13 à −0,5 | 0,94 | 0,47 |

Sur l'axe, Q5 à −0,5 sépare la gauche radicale (LO, LFI, PCF : −0,60) de la droite nationale
(DLF, RN, REC : −1,00), confondues sans charge (−1,00). Simulation précédente (avant la révision
de Q14, Q15 et Q17) : 0,82 / 0,26 sans charge, 0,83 / 0,74 avec Q5 et Q13 à −0,5.

La charge −0,5 intègre la dimension nationaliste sans dégrader la lecture « Europe ». Les charges
croisées n'agissent que sur les axes ; la distance (proximité, familles) reste calculée question
par question pour que chaque réponse compte une seule fois.

### 2.4 Axes normalisés de −1 à +1

Score brut d'un axe = moyenne des réponses du thème, pondérée par les charges. Puis :

    score = 2 × (brut − min des partis) / (max des partis − min des partis) − 1

Les deux partis les plus extrêmes définissent les bornes −1 et +1 : la position est relative à
l'offre partisane. Un répondant au-delà d'un parti extrême est affiché à la borne.

### 2.5 Familles de partis

Classification ascendante hiérarchique en 5 familles. Comparaison des méthodes :

| Méthode | Silhouette | Corrélation cophénétique | Familles |
|---|---|---|---|
| Lien moyen | 0,401 | 0,852 | LO, LFI, PCF / ECO, PP / REN, HOR / LR, NE, DLF, RN, REC / **LFH seul** |
| Lien complet | 0,401 | 0,852 | identique au lien moyen |
| **Ward (retenue)** | **0,429** | 0,846 | LO, LFI, PCF / ECO, PP, LFH / REN, HOR / LR, NE, REC / DLF, RN |

Ward est retenue : meilleure silhouette, aucune famille réduite à un seul parti (les liens moyen
et complet isolent LFH), et une partition conforme à la littérature, qui distingue au sein des
droites un pôle libéral et conservateur (LR, Nouvelle Énergie, Reconquête) et un pôle
national-souverainiste (DLF, RN). Le CHES 2024 place le RN nettement plus au centre
économiquement (1,8 point de moins que LR sur une échelle de 10). Reconquête est un cas limite :
elle est à 88 % de proximité de Nouvelle Énergie comme du RN, et à 87 % de LR. Depuis la révision
de Q2 et Q4 (capitalisation intégrale des retraites, chômage plafonné à douze mois), Ward la range
avec la droite libérale et conservatrice ; Cagé et Piketty (L07) rapprochent aussi l'électorat de
Zemmour de celui de la droite LR. Ward exige des distances euclidiennes : elle est
appliquée aux réponses pondérées (racine des poids), les trois questions non codées de LO étant
remplacées par la médiane.

**État au 21/12/2026 (après la révision de Q1) :** la classification Ward range LFH avec Place publique et les Écologistes (le rétablissement de l'ISF au barème de 2016 la rapproche de PP) ; Renaissance et Horizons forment le Centre libéral. Avant cette révision, Ward rangeait LFH au centre libéral.

La France humaniste est rattachée au social-libéralisme : sur les données, LFH
est proche de Place publique (85 % de proximité), puis de Renaissance (79 %) et des Écologistes
(74 %). Depuis la révision de Q4 (sécurité sociale professionnelle, P60), Ward la place avec
Place publique et les Écologistes ; les liens moyen et complet l'isolent. C'est un cas limite,
à surveiller. Horizons est désormais rangé avec Renaissance (84 % de proximité, contre 83 %
avec LR). Les noms des familles se modifient dans
`parametres.yaml`.

### 2.6 Rattachement du répondant : cohérence garantie

Le répondant est rattaché à la **famille du parti dont il est le plus proche**. Son résultat ne
peut donc jamais contredire son premier parti, ce qui n'est pas garanti par une distance au
centre de la famille ou par un lien complet. Cette règle équivaut au lien simple (*single
linkage*) entre le répondant et chaque famille.

### 2.7 « Profil hybride »

Deux critères, sur l'échelle de distance de 0 à 1 :

- **équidistance** : la deuxième famille est presque aussi proche (écart < 0,005) ;
- **éloignement** : même le parti le plus proche est loin (distance > 0,20, soit une
  proximité inférieure à 80 %). C'est le cas typique des positions contradictoires : avec des
  partis très structurés, un mélange de positions extrêmes opposées ne correspond à aucun parti.

Calibration par simulation (`scripts/calibrer_seuils.py`) sur 1 950 profils « cohérents » (un
parti dont chaque réponse bouge d'un cran avec une probabilité de 35 %) et 1 950 profils
« contradictoires » (économie et écologie d'une famille, autres thèmes d'une famille éloignée).
Règle : détecter au moins 85 % des profils contradictoires, puis maximiser les profils cohérents
bien classés.

| Seuils | Cohérents bien classés | Contradictoires signalés | Réponses aléatoires signalées |
|---|---|---|---|
| **0,005 / 0,20 (retenu)** | **96 %** | **89 %** | 97 % |
| 0,01 / 0,20 (précédent) | 96 % | 89 % | 97 % |
| 0,005 / 0,18 | 95 % | 93 % | 99 % |

Ces seuils reposent sur des répondants simulés : ils devront être recalibrés avec les réponses
réelles des premiers utilisateurs (« validation dynamique » de Germann et al., L04).

### 2.8 Tendance

Un axe donne une « tendance » quand le score du répondant (ou d'un parti, comparé aux autres
partis de sa famille) dépasse le plus haut score de sa famille ou passe sous le plus bas. Les
adjectifs sont dans `parametres.yaml`. Pas de tendance pour un profil hybride.

## 3. Validation

### 3.1 Cohérence interne

- Chaque parti, pris comme répondant, est rattaché à sa propre famille, sans « hybride ».
- Pouvoir discriminant des questions (η², part des écarts entre partis expliquée par leur
  famille) : de 0,79 (droits et mœurs) à 1 (travail).
- Redondances (corrélation > 0,95 entre deux questions d'un même thème) : sécurité sociale /
  dépenses publiques (0,98), impôts des plus riches / travail (0,97), immigration / culture
  (0,98), transition et énergie / pesticides (0,97). Avec 13 partis très structurés, presque toutes
  les questions sont corrélées (König et Jäckle, L08) ; ces questions restent utiles pour les
  répondants, dont les opinions sont moins alignées que celles des partis.

### 3.2 Validation externe : Chapel Hill Expert Survey 2024 (L06)

Corrélations de rang entre les axes de l'application et les positions estimées par les experts
du CHES, pour les 9 partis communs (le PS sert d'approximation pour Place publique) :

| Axe | Variable CHES | rho |
|---|---|---|
| Économie et social | lrecon (gauche-droite économique) | 0,97 |
| Sociétal et culturel | galtan (libertaire-autoritaire) | 0,97 |
| Écologie | environment | 0,96 |
| Régalien | civlib_laworder | 0,96 |
| International | eu_position | 0,82 |

Les positions obtenues à partir des programmes concordent avec le jugement indépendant des
experts. L'axe International est le moins concordant, parce qu'il mêle l'OTAN, l'UE et la
souveraineté ; c'est attendu. `scripts/valider.py` recalcule ces corrélations à chaque
modification.

## 4. Limites

- Réponses ordinales traitées comme des intervalles réguliers.
- 195 codages, dont 49 en confiance faible et 3 non codés (LO sur les pesticides, la justice et
  l'UE) : la notice les signale en priorité pour vérification.
- Plusieurs positions viennent de comparateurs (Repère 2027, Voter en 2027) qui renvoient à
  des sources primaires datées ; les programmes évoluent pendant la campagne.
- Poids des thèmes et seuils : choix documentés, à réviser avec des données d'utilisateurs.
- Le test mesure une proximité d'opinions ; il ne prédit pas un vote.
