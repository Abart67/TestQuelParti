# Méthodologie de la Cartographie politique

Ce document justifie les choix de conception du questionnaire et des calculs. Les références
(codes `L..`, `R..`, `P..`) renvoient à `donnees/sources.csv` ; la justification de chaque
position de parti est dans `NOTICE_CODAGE.md` et dans les notices .odt du dossier `notice/`.

## 1. Le questionnaire

### 1.1 Principes

- **Pouvoir discriminant.** Le choix des questions détermine largement le résultat d'un test de positionnement
  (Walgrave et al. 2009, L01 ; Lefevere et Walgrave 2014, L02). Chaque question porte sur un enjeu où les
  partis se distinguent réellement.
- **Trois niveaux.** 5 thèmes, 17 sujets (S1 à S17) et 67 questions (S1.1 à S17.4).
- **Une position par question.** Chaque question repose sur une mesure
  test, c'est-à-dire une décision concrète, et propose quatre positions idéal-typiques, de A à D.
- **Idéaux-types.** Chaque position accentue une logique cohérente, au sens de Max Weber. Un parti n'a pas à la
  remplir entièrement : il reçoit la lettre dont il est le plus proche.
- **Pas de case neutre.** B défend l'existant ou le change dans un sens progressiste ; C le conserve ou le change
  dans un sens conservateur.
- **International.** S14, S15 et S17 vont du retrait (A) à l'intégration (D), et non de la gauche à la droite.

Le texte complet du questionnaire et des règles est dans `notice/ideaux-types-2027.odt` ; les positions des partis,
dans `notice/positions-partis-2027.odt`. Les versions précédentes et leur méthode sont dans `../archives/`.

### 1.2 Position, moyens et confiance d'un parti

- **Orientation** : direction défendue (A = −2, B = −1, C = 1, D = 2). Elle seule donne la lettre.
- **Moyens** : force de l'outil proposé, sur la même échelle (±2 outil de rupture, ±1 outil mesuré).
- **Note** = 0,75 × orientation + 0,25 × moyens ; sans outil connu, l'orientation compte seule.
- **Confiance** : solide pour une source directe de 2025 ou 2026 ; faible pour une position déduite, plus ancienne ou
  indirecte. Dans l'ordre des preuves : programme publié, déclaration datée du candidat, déclaration d'un
  responsable, vote des élus, déduction.
- **Lutte ouvrière** : ses cases sans position sont alignées sur la plus proche de A entre LFI et le PCF (clause
  « position révolutionnaire ») ; sur S9.4, sa position B est déduite de ses propres textes.

### 1.3 Règles d'expérience utilisateur (téléphone)

- **Aucun défilement** sur l'accueil, le choix du questionnaire et les questions : la mesure, les quatre réponses et les
  boutons tiennent à l'écran (mesuré par `scripts/mesurer_ecrans.js`, de 320 × 568 à 412 × 732).
- **Cartes de même taille** pour les quatre réponses d'une question, texte centré verticalement : aucune réponse ne ressort par
  sa taille.
- **Ni lettre ni ordre A à D visibles**, pour ne pas suggérer un classement des réponses.
- **« Précisions »** ouvre l'explication des quatre réponses sans en sélectionner une.
- **Formulations neutres et de longueur comparable** (Van Camp et al., L10).
- **Durée.** 67 réponses : la longueur est une cause connue de fatigue et d'abandon (Bachmann et al. 2024, L14). Un
  questionnaire réduit de 17 questions est donc proposé (§ 2.10).

## 2. Calculs

### 2.1 Codage ordinal et distance

Les réponses valent −2, −1, 1 et 2 : l'écart entre B et C est deux fois plus grand qu'entre A et B, puisqu'il n'y a
pas de case neutre. La note d'un parti est sur la même échelle (§ 1.2). Tout est ensuite ramené sur [0, 1].

La proximité repose sur une distance de Manhattan pondérée et normalisée :

    d(x, p) = Σ w_q |x_q − p_q| / Σ w_q        proximité = 100 × (1 − d)

La distance de Manhattan (« city-block ») est la référence des tests de positionnement pour des
réponses ordinales (Louwerse et Rosema 2014, L03). Les questions qu'un parti ne code pas sont
ignorées pour lui (somme des poids limitée aux questions codées).

### 2.2 Pondération des questions

Le poids d'un thème est réparti également entre ses sujets, puis entre les questions de chacun, et normalisé :

| Thème | Poids | Justification |
|---|---|---|
| Économie et social | 1,0 | Pouvoir d'achat et système social : premières préoccupations (L11, L12, L13). |
| Sociétal et culturel | 1,0 | Immigration parmi les premières préoccupations (L11). |
| Régalien | 1,0 | Délinquance parmi les premières préoccupations (L11). |
| Écologie | 0,8 | Préoccupation importante mais secondaire (L12). |
| International | 0,6 | Enjeux internationaux au second plan pour les électeurs (L12) ; vous souhaitiez réduire leur poids. |

Pondérer par thème plutôt que par question évite qu'un thème pèse plus simplement parce qu'il
compte plus de questions (effet de sélection des questions, L01). Un multiplicateur par sujet
est possible (`multiplicateurs_sujets`), avec une justification obligatoire. Aucun n'est appliqué.

### 2.3 Une réponse qui compte sur un autre thème : les charges croisées

Interprétation retenue de votre demande (« une réponse peut pondérer la position d'une autre
réponse, éventuellement dans un autre thème ») : un sujet peut contribuer, avec un poids
réduit, à un autre thème. C'est la forme rigoureuse de ce lien. Une règle conditionnelle
du type « si A à telle question, alors… » exigerait d'estimer ces interactions sur des données de
répondants, que l'application n'a pas encore ; fixée à la main, elle introduirait un biais du
concepteur.

Charges en vigueur (`parametres.yaml`). Celle de S5 est justifiée par le **clivage transnational**, qui associe
immigration, souveraineté nationale et rejet de l'intégration européenne (Hooghe et Marks 2018, L05 ; CHES 2024, L06) :

| Sujet | Thème touché | Charge | Effet |
|---|---|---|---|
| S5 Immigration | International | −0,5 | Restreindre l'immigration tire vers le pôle « souveraineté » (active depuis le 21/12/2026). |
| S13 Exécutif et Justice | International | 0 | Faire primer le droit national sur le droit européen tirerait vers le même pôle (neutralisée). |
| S10 Rôle de l'État dans la transition | Sociétal | +0,5 | Les contraintes sur les modes de vie tirent vers le pôle « progressisme », leur refus vers le pôle « conservatisme » (active). |
| S10 Rôle de l'État dans la transition | Économique | +0,5 | Planification et normes contre marché et innovation (active). |
| S16 Éducation | Sociétal | +0,5 | L'école d'autorité et de transmission nationale tire vers le pôle « conservatisme » (active). |
| S16 Éducation | Économique | +0,25 | Le libre choix de l'école et l'autonomie tirent vers le pôle « libéralisme » (active). |

Une charge négative inverse le sens de lecture du sujet sur le thème touché.

Les charges de S10 et S16 relèvent du recoupement entre transition, école, valeurs et marché. La charge d'un sujet
est répartie entre ses questions. Les charges croisées agissent sur les thèmes, donc sur les
familles (§ 2.5), dont le découpage serait le même sans elles ; la distance (proximité) reste calculée question par
question, pour que chaque réponse compte une seule fois. Les
simulations qui ont fixé ces valeurs en décembre 2026 portaient sur l'ancien questionnaire (`../archives/`) ; la
validation externe (§ 3.2) reste bonne avec le nouveau.

### 2.4 Scores par thème, normalisés de −1 à +1

Score brut d'un thème = moyenne des réponses du thème, pondérée par les charges. Puis :

    score = 2 × (brut − min des partis) / (max des partis − min des partis) − 1

Les deux partis les plus extrêmes définissent les bornes −1 et +1 : la position est relative à
l'offre partisane. Un répondant au-delà d'un parti extrême est affiché à la borne.

### 2.5 Familles de partis

Classement global en 4 familles, validé par l'utilisateur le 30 décembre 2026 : classification ascendante hiérarchique de
Ward sur les 5 thèmes centrés et réduits, chaque thème comptant autant (réglage `base: themes`).

| Famille | Partis |
|---|---|
| Gauche de rupture | LO, LFI, PCF |
| Social-libéralisme | ECO, PP, LFH |
| Droite libérale | REN, HOR, LR, NE |
| Droite nationaliste | DLF, RN, REC |

- **Deux dimensions.** Une ACP sur les 5 thèmes donne un clivage gauche-droite (77 % de la variance : économie, sociétal,
  écologie et régalien, corrélés entre eux de 0,90 à 0,99) et le thème international (21 %).
- **Deux méthodes, un résultat.** Les k-médoïdes (k = 4, optimum exact) donnent les mêmes classes.
- **Pourquoi 4.** Les fusions se font à 1,79 puis à 3,45 : la coupure à 4 passe dans un large écart. À 5 familles, elle
  passait entre 1,48 et 1,79.
- **Solidité.** Quand on déplace les positions « Faible » d'une lettre ou qu'on retire au sort des questions, le
  découpage ressort à l'identique dans 95 à 96 % des cas (Ward) et 75 à 80 % (k-médoïdes). LR est le cas limite : les
  k-médoïdes le placent avec DLF, RN et REC dans 19 à 24 % des cas. Les Écologistes sont en bordure de leur famille.
- **Autre calcul possible.** Sur les 67 questions pondérées (`base: reponses`, en vigueur jusqu'au 30 décembre 2026),
  4 familles placeraient REC avec REN, HOR, LR et NE. Les 5 familles étaient alors : LO, LFI, PCF ; ECO, PP, LFH ;
  REN, HOR ; LR, NE, REC ; DLF, RN.

Les noms, choisis par l'utilisateur, et les descriptions se modifient dans `parametres.yaml`. Chaque description ne retient
que des positions communes à tous les partis de la famille.

### 2.6 Rattachement du répondant : cohérence garantie

Le répondant est rattaché à la **famille du parti dont il est le plus proche**. Son résultat ne
peut donc jamais contredire son premier parti, ce qui n'est pas garanti par une distance au
centre de la famille ou par un lien complet. Cette règle équivaut au lien simple (*single
linkage*) entre le répondant et chaque famille. Quand deux partis sont exactement à la même distance, le premier est celui
dont les scores sur les 5 thèmes sont les plus proches de ceux du répondant ; sa famille est retenue.

**Pourcentage d'appartenance** (validé par l'utilisateur le 30 décembre 2026) : 100 % répartis entre les 4 familles.
Avec *d* la distance au parti le plus proche de chaque famille, la part d'une famille est

    part = (1 / d²) / somme des (1 / d²) des 4 familles

C'est le degré d'appartenance des k-médoïdes flous (paramètre de flou m = 2). La famille affichée a donc toujours la part la
plus élevée ; un répondant identique à un parti obtient 100 %. Les entiers affichés sont arrondis aux plus forts restes
pour totaliser 100. Ce pourcentage dépend des 4 familles entre elles : ce n'est pas une proximité.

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

| Seuils | Cohérents bien classés | Contradictoires signalés |
|---|---|---|
| **0,005 / 0,20 (retenu)** | **99,9 %** | **93 %** |
| 0,005 / 0,22 (proposé par la règle) | 100 % | 86 % |
| 0,005 / 0,18 | 99 % | 98 % |

Calcul du 30/12/2026 avec les 4 familles. Le seuil d'éloignement de 0,18 ferait légèrement mieux ; il n'est
pas adopté.

Ces seuils reposent sur des répondants simulés : ils devront être recalibrés avec les réponses
réelles des premiers utilisateurs (« validation dynamique » de Germann et al., L04).

### 2.8 Tendances

- **Répondant** : pourcentages d'appartenance aux trois autres familles (§ 2.6), par ordre décroissant, profil hybride compris.
- **Parti** (page « Profil des partis ») : un thème donne une « tendance » quand le score du parti dépasse le plus haut score
  des autres partis de sa famille ou passe sous le plus bas. Les adjectifs sont dans `parametres.yaml`.

### 2.9 Carte des partis

Plan des deux premières composantes de l'ACP du § 2.5 (98 % de la variance des 5 thèmes), avec une enveloppe par famille.

- **Répondant** : point supplémentaire. Ses scores par thème sont centrés et réduits avec la moyenne et l'écart-type des
  13 partis, puis projetés : il n'influe ni sur les composantes ni sur les familles.
- **Cercle de corrélation** : tracé sans les vecteurs et agrandi jusqu'à entourer les partis ; c'est un repère, sans échelle.
- **Lisibilité** : les étiquettes qui se touchent sont écartées de quelques pixels. Quand l'icône du répondant est décalée,
  un point relié à l'icône marque sa position exacte.
- **Écart possible avec l'encart** : la carte résume les 5 thèmes, la famille du répondant se calcule sur les 67
  questions. Sur 800 répondants simulés proches d'une famille, l'icône était toujours plus près d'un parti de cette
  famille ; pour les profils hybrides, elle peut être plus près d'une autre.

### 2.10 Questionnaire réduit

Le répondant choisit entre les 67 questions et une version réduite de 17 questions, une par sujet (validé par l'utilisateur le
31 décembre 2026).

- **Tirage.** Une question au hasard dans chaque sujet, avec la même chance pour chacune. Il est fait au départ, reste le même
  jusqu'à la fin et change quand on recommence.
- **Partis inchangés.** Leurs scores, les bornes de chaque thème, les familles et la carte restent calculés sur les 67 questions.
- **Répondant.** Chaque sujet garde son poids : le score d'un thème est la moyenne d'une question par sujet, avec les charges du
  § 2.3 pour les seules questions posées, puis la même normalisation et la même projection.
- **Proximité.** Réponses et positions des partis sont comparées sur les 17 questions posées. Deux autres calculs ont été
  essayés (position moyenne du parti sur chaque sujet, scores des 5 thèmes) : ils retrouvent moins souvent le résultat complet.
- **Fiabilité**, sur 3 120 répondants simulés et 20 tirages chacun, par rapport aux 67 questions :

| Répondants simulés | Même famille | Même premier parti |
|---|---|---|
| Proches d'un parti | 99 % | 90 % |
| Mélange de deux partis | 76 % | 57 % |

- **Profil hybride.** Les seuils du § 2.7 sont gardés : 96,5 % des profils cohérents bien classés, 89,5 % des profils
  contradictoires signalés.
- **Limite.** L'écologie n'a que deux sujets : son score repose sur deux réponses. Le résultat signale donc qu'un autre tirage
  peut en donner un différent.

## 3. Validation

### 3.1 Cohérence interne

- Chaque parti, pris comme répondant, est rattaché à sa propre famille, sans « hybride ».
- Pouvoir discriminant (η², part des écarts entre partis expliquée par leur famille) : de 0,56 (S2.3)
  à 0,98 ; de 0,89 à 0,96 selon les thèmes.
- Redondances : une cinquantaine de paires de questions d'un même thème sont corrélées à plus de 0,95. Avec
  13 partis très structurés, c'est attendu (König et Jäckle, L08) ; ces questions restent utiles pour les
  répondants, dont les opinions sont moins alignées que celles des partis.

### 3.2 Validation externe : Chapel Hill Expert Survey 2024 (L06)

Corrélations de rang entre les thèmes de l'application et les positions estimées par les experts
du CHES, pour les 9 partis communs (le PS sert d'approximation pour Place publique) :

| Thème | Variable CHES | rho |
|---|---|---|
| Économie et social | lrecon (gauche-droite économique) | 1,00 |
| Sociétal et culturel | galtan (libertaire-autoritaire) | 0,97 |
| Écologie | environment | 0,97 |
| Régalien | civlib_laworder | 0,96 |
| International | eu_position | 0,95 |

Les positions obtenues à partir des programmes concordent avec le jugement indépendant des
experts. `scripts/valider.py` recalcule ces corrélations à chaque modification (valeurs du 28/12/2026).

## 4. Limites

- L'écart entre deux réponses est fixé par convention (−2, −1, 1, 2).
- 871 positions, dont 678 solides et 193 faibles, aucune non classée (29 décembre 2026). Une partie des positions
  de Reconquête date de 2022 ou de 2024, faute de programme 2027.
- Plusieurs positions viennent de comparateurs qui renvoient à des sources primaires datées ; les programmes
  évoluent pendant la campagne.
- Poids des thèmes et seuils : choix documentés, à réviser avec des données d'utilisateurs.
- Le test mesure une proximité d'opinions ; il ne prédit pas un vote.
