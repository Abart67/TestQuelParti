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
  modalités vont de la rupture à gauche (A) à la rupture à droite (D), en passant par le statu
  quo progressiste (B) et le statu quo conservateur (C). Le mécanisme est détaillé en 1.4.
- **Thèmes inchangés** : Économie et social, Sociétal et culturel, Écologie, Régalien,
  International.

### 1.2 Révision des questions (15 → 16, puis fusion en 15 questions)

| Décision | Question | Raison |
|---|---|---|
| Ajoutée | Retraites (Q2) | Enjeu le plus clivant de 2023-2027 (60, 62, 64-65 ans, points) et très compréhensible (R01). |
| Révisée | Retraites (Q2) | La question combine désormais trois indicateurs : âge de départ, financement (répartition seule, socle de répartition avec capitalisation complémentaire, capitalisation obligatoire comme pilier) et mécanismes d'ajustement (décote, pénibilité, points, espérance de vie). Le financement des dépenses publiques reste traité par Q3. Recodage : RN de B à C (pilier de capitalisation obligatoire, P35-P36), ECO de A/B à B ; sources ajoutées pour LO, PCF, PP, LFH, NE et REC (P37-P45). Une version à 5 modalités a été écartée : en réservant le pôle à REC, elle rapprochait HOR, LR et NE du centre et modifiait trois familles. |
| Renommée | Sécurité sociale (Q2) | Titre de la question retraites renommé « Sécurité sociale ». |
| Révisée | Travail (Q4) | Indicateur principal : pouvoir des salariés face à celui des employeurs. Les sous-indicateurs sont regroupés en trois blocs corrélés : cotisations sociales (hausse ou baisse) et durée du travail ; règles du contrat (CDI, licenciement, place de l'accord d'entreprise face au code du travail) ; assurance chômage. Le SMIC est retiré : une hausse du SMIC se défend aussi bien par une hausse des cotisations patronales que par une baisse des prélèvements sur les salaires, et ne permet donc pas de classer. Classement en quatre groupes : rupture à gauche (LO, LFI, PCF : A), statu quo progressiste (ECO, PP, LFH : B), statu quo conservateur (REN, HOR, DLF, RN : C), rupture à droite (LR, NE, REC : D). Recodage : HOR de D à C (35 heures légales, CDI et règles de licenciement maintenus, P71), DLF et RN de B à C (baisse ou exonération de cotisations, 35 heures maintenues, P78, P80) ; ECO, LFH et REC confirmés ; sources ajoutées P46-P88. |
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
- **Durée.** 15 questions, environ 5 minutes, avec barre de progression et nom du thème. La
  longueur du questionnaire est une cause connue de fatigue et d'abandon dans ces outils, au point
  que certains (Smartvote) proposent une version courte (Bachmann et al. 2024, L14).
- **Lien questions-résultats.** La page Résultats montre les 3 points d'accord et de désaccord
  avec le parti le plus proche ; la page de chaque parti explique son codage (« Pourquoi ce
  codage ? »).

### 1.4 Règle de classement des modalités

**Principe.** Le classement porte avant tout sur les moyens plutôt que sur les buts : deux
partis qui visent le même objectif sont départagés par la façon d'y parvenir. Exemple : sur Q4,
une même hausse du SMIC passe soit par la hausse des cotisations patronales, soit par la baisse
des prélèvements sur les salaires ; le SMIC seul ne permet donc pas de classer.

| Modalité | Groupe | Rapport au cadre actuel |
|---|---|---|
| A | Rupture à gauche | Changer le cadre actuel |
| B | Statu quo progressiste | Agir au sein du cadre pour le réformer, recherche de compromis |
| C | Statu quo conservateur | Agir au sein du cadre pour le réformer, recherche de compromis |
| D | Rupture à droite | Changer le cadre actuel |

**Deux indicateurs.** Pour chaque question, chaque parti reçoit :

- une note de **méthode M** (0 maintenir, 1 ajuster des paramètres, 2 réformer une institution
  en gardant sa structure ou par la négociation, 3 changer le cadre : interdiction générale,
  création ou suppression d'un système, hiérarchie des normes, Constitution, traité). Elle est
  **absolue** : le critère est surtout juridique, donc stable. Un parti ayant plusieurs mesures
  reçoit la **médiane**, pour qu'une mesure isolée ne le fasse pas basculer ;
- une note d'**objectif O**, **relative** : 0 est le cadre actuel, 3 l'objectif le plus éloigné
  du cadre parmi les partis du même côté. Juger la radicalité relativement aux autres partis
  garantit que chaque côté a son pôle, donc des modalités A et D structurées.

**Combinaison.** R = 2 × M + O : les moyens comptent double. Un simple ajustement de paramètres
n'est jamais une rupture ; une réforme structurelle (M = 2) le devient seulement si son objectif
est le plus éloigné (O = 3) ; un changement de cadre qui sert à conserver l'existant (M = 3,
O = 0) reste un statu quo. De chaque côté, la coupure entre rupture et statu quo passe au plus
grand écart de R entre deux partis voisins, dans la bande de 5 à 8 (à défaut, R ≥ 7). Chaque
modalité doit compter au moins un parti. Un parti ne change de groupe que si son R franchit la
coupure d'au moins un point ou sur une nouvelle source (hystérésis) ; un R à un point de la
coupure est un cas limite.

**Sources.** Les notes reposent sur les sources habituelles (programmes, déclarations,
comparateurs, presse). Un consensus scientifique et journalistique (au moins deux sources de
recherche, d'expertise publique ou de presse de référence, indépendantes et d'orientations
différentes) corrige une note seulement à la marge : quand un parti décrit sa mesure ou le
cadre de façon nettement contraire à la réalité objective (écart d'au moins deux crans). Le
cadre de référence est établi par les textes en vigueur, jamais par un parti. Sont exclus du
consensus les médias sanctionnés par le régulateur pour manquement au pluralisme ou dont
l'ingérence de l'actionnaire est documentée, quelle que soit leur orientation (à ce jour, le
groupe Bolloré : CNews, Europe 1, JDD, Paris Match, titres de Prisma Media), et les organes
liés à un parti. Ce choix s'appuie sur des faits publics (décision du Conseil d'État de février
2024 sur le pluralisme de CNews, non-renouvellement de la fréquence de C8, grève du JDD en
2023) ; il est appliqué selon un critère général pour rester neutre entre les camps.

**Exemple : Q4 Travail** (cadre de décembre 2026 : 35 heures légales, primauté de l'accord
d'entreprise sur les horaires, CDI et barème prud'homal, règles de l'assurance chômage de 2023
à 2025, allègements généraux de cotisations ; côté décidé par la hausse ou la baisse des
cotisations).

| Parti | Côté | M | O | R | Modalité |
|---|---|---|---|---|---|
| LO, LFI, PCF | gauche | 3 | 3 | 9 | A |
| ECO | gauche | 2 | 2 | 6 | B |
| PP, LFH | gauche | 2 | 1 | 5 | B |
| NE | droite | 3 | 3 | 9 | D |
| LR, REC | droite | 2 | 3 | 7 | D (cas limites) |
| HOR | droite | 1 | 2 | 4 | C |
| REN, DLF, RN | droite | 1 | 1 | 3 | C |

Coupures : entre 9 et 6 à gauche, entre 7 et 4 à droite. Aucune correction par le consensus.
Le classement est identique au codage existant. Reconquête dépend de la lecture de ses mesures
sur le chômage (réforme de structure, M = 2, ou paramètres, M = 1, qui la placerait en C).

Hiérarchie des normes (loi El Khomri de 2016 et ordonnances de 2017, qui donnent la primauté à
l'accord d'entreprise sur l'accord de branche, notamment pour le temps de travail ; P104 à P106) :
- **LFI, PCF, ECO** abrogent la loi El Khomri et les ordonnances pour rétablir le principe de
  faveur (P98, P99). Pour les Écologistes, la mesure ne change pas la médiane (M = 2) : B.
- **Place publique** redonne la priorité aux accords de branche par la loi ordinaire, sans
  abrogation en bloc (Acte I, octobre 2026, P93, P94). C'est un retour ciblé (M = 2) qui confirme
  son côté, que la baisse de la CSG rendait incertain : B, confiance haute.
- **Rassemblement national** : opposition de principe en 2016-2017 (« la loi et l'accord de
  branche doivent prévaloir », P102, P103), mais pas d'abrogation dans le programme 2027 (P99,
  P100) et annonce de la suppression de « milliers de normes inutiles » pour les entreprises
  (P101). La hiérarchie des normes revient au cadre actuel ; seul le chômage (annulation de la
  réforme de 2024) va vers la gauche. C, sans ambiguïté sur le côté.

Tableau des positions codées (code par sous-indicateur ; « — » : les sources ne disent rien) :

| Parti | Cotisations | Temps de travail | Contrat et licenciement | Hiérarchie des normes | Chômage | Modalité |
|---|---|---|---|---|---|---|
| LO | — | A | A | — | A | A |
| LFI | — | B | A | A | A | A |
| PCF | — | A | A | A | A | A |
| ECO | B | B | B | A | B | B |
| PP | C | B | B | B | B | B |
| LFH | — | B | B | B | B | B |
| REN | C | C | C | C | C | C |
| HOR | C | C | C | C | C | C |
| DLF | C | C | C (1) | C | — | C |
| RN | C | C | C (1) | C | B | C |
| LR | D | D | D | D | C | D |
| NE | D | D | D | D | — | D |
| REC | C | — | D | — | D | D |

(1) La fin de la directive sur les travailleurs détachés (DLF), la priorité nationale et la taxe
sur l'embauche de travailleurs extra-communautaires (RN) changent le cadre mais portent sur la
nationalité des salariés, non sur le rapport de force entre salariés et employeurs : hors axe.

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
| Q5 Immigration | International | −0,5 | Restreindre l'immigration tire vers le pôle « souverainisme ». |
| Q13 Juges et État de droit | International | −0,5 | Faire primer le droit national sur le droit européen tire vers le même pôle. |

Une charge négative inverse le sens de lecture de la question sur l'axe touché.

**État actuel : ces deux charges sont neutralisées (0)** dans `parametres.yaml`, en attendant une décision ; −0,5 est la valeur qui avait été validée. Le mécanisme a été généralisé : `charges_modalites` permet à une modalité précise d'ajouter un point de valeur fixe à la moyenne d'un axe (par exemple Q8-D vers l'axe économique, aussi à 0 pour l'instant). Avec les charges à 0, l'axe International corrèle à 0,82 avec la position sur l'UE du CHES (voir 3.2).

Contrôle
empirique sur les partis présents dans le CHES 2024 (corrélation de rang de l'axe International) :

| Variante | avec la position sur l'UE | avec le nationalisme (inversé) |
|---|---|---|
| Sans charge croisée | 0,82 | 0,26 |
| **Charges −0,5 (retenu)** | **0,83** | **0,74** |
| Charges −1,0 | 0,78 | 0,86 |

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

La France humaniste est rattachée à la gauche réformiste et écologiste : sur les données, LFH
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
