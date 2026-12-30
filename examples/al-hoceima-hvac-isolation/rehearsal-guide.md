# Script oral complet (12 minutes) — Français facile, mot à mot

> **Version PowerPoint verrouillée (conservée telle quelle) :** `Soutenance_CVC_Chambre_Isolement_AlHoceima_FINAL.pptx` *(11 diapos principales + Merci + 3 annexes A1–A3)*  
> **Présenté par :** Abderrahmane El Haimar · **Encadré par :** Pr. HLIMI Mohamed (ENSA Al Hoceïma — GEER)  
> **Durée exacte vérifiée :** **12 minutes pile** *(1 396 mots parlés · ~11 min de parole calme à 125–130 mots/min + ~1 min de clics et pauses)*  
> **Mode d'emploi :** Lis simplement les paragraphes en texte normal : c'est **exactement ce que tu dois dire à voix haute**, en français simple et naturel, sans aucune liste à puces. Les repères **`👉 [CLIC N]`** t'indiquent le moment exact où tu cliques.

---

## Tableau de chronométrage (Total = 12 min 00 s)

| Diapo | Sujet | Clics | Mots | Temps réel | Chrono cumulé |
|---|---|---:|---:|---:|---:|
| **01** | Couverture & introduction | 0 | 81 | 0 min 42 s | 00:42 |
| **02** | Plan de la présentation | 0 | 69 | 0 min 36 s | 01:18 |
| **03** | Contexte hospitalier et climat | 2 | 162 | 1 min 24 s | 02:42 |
| **04** | Enveloppe thermique et consignes | 2 | 119 | 1 min 01 s | 03:43 |
| **05** | Architecture CVC et confinement | 3 | 172 | 1 min 29 s | 05:12 |
| **06** | Comparaison des variantes thermiques | 2 | 120 | 1 min 02 s | 06:14 |
| **07** | Bilan thermique : poids de l'air neuf | 1 | 134 | 1 min 09 s | 07:23 |
| **08** | Cycle psychrométrique d'été | 2 | 140 | 1 min 12 s | 08:35 |
| **09** | Cycle psychrométrique d'hiver | 2 | 118 | 1 min 01 s | 09:36 |
| **10** | Bilan énergétique annuel | 2 | 129 | 1 min 07 s | 10:43 |
| **11** | Conclusion et perspectives | 2 | 134 | 1 min 09 s | 11:52 |
| **12** | Merci | 0 | 18 | 0 min 08 s | **12:00** |

---

## Script exact à dire (Diapositive par Diapositive)

---

### Diapositive 01 — Couverture *(0 clic · ~0 min 45 s)*

**[À L'ÉCRAN : Diapositive de titre]**

Bonjour Messieurs les membres du jury. Je m'appelle Abderrahmane El Haimar, étudiant en Génie Énergétique et Énergies Renouvelables à l'ENSA d'Al Hoceïma.

Je vais vous présenter mon projet, encadré par le Professeur Mohamed Hlimi, qui porte sur le dimensionnement CVC et la simulation énergétique d'une chambre d'isolement à pression négative à Al Hoceïma, sous Carrier HAP 6.2.

Notre objectif est double : garantir une sécurité sanitaire totale 24 heures sur 24, et maîtriser la consommation énergétique dans un climat côtier humide.

*(Passe à la diapositive 2)*

---

### Diapositive 02 — Plan *(0 clic · ~0 min 35 s)*

**[À L'ÉCRAN : Frise horizontale 01 › 02 › 03 › 04]**

Ma présentation s'organise en quatre étapes. D'abord, je présenterai le contexte hospitalier, le climat d'Al Hoceïma et l'enveloppe de la chambre. Ensuite, je montrerai l'architecture CVC et le principe du confinement. Dans une troisième partie, nous verrons le dimensionnement thermique, le poids de l'air neuf et les cycles psychrométriques été et hiver. Enfin, nous analyserons le bilan énergétique annuel avant de conclure sur les équipements retenus et les perspectives.

*(Passe à la diapositive 3)*

---

### Diapositive 03 — Contexte hospitalier et climat *(2 clics · ~1 min 15 s)*

**[À L'ÉCRAN : Les 4 grands chiffres en haut]**

Commençons par le contexte. Cette chambre d'isolement est petite : 20 mètres carrés pour 60 mètres cubes. Mais les normes hospitalières imposent trois règles strictes : une dépression permanente inférieure ou égale à moins 2,5 pascals, un renouvellement de 13,3 volumes par heure — soit 800 mètres cubes par heure, au-dessus du minimum de 12 — et 100 % d'air neuf sans aucun recyclage.

**👉 [CLIC 1 → Bloc gauche : Exigences hospitalières & cascade de pression]**

Pour empêcher l'air contaminé de sortir, on place un sas tampon à zéro pascal entre le couloir et la chambre. Comme on souffle 800 mètres cubes par heure et qu'on en extrait 900, 100 mètres cubes par heure entrent en continu du sas vers la chambre. L'air est filtré en G4 et F9 au soufflage, et en filtre absolu HEPA H14 à l'extraction.

**👉 [CLIC 2 → Bloc droit : Climat d'Al Hoceïma]**

Côté météo, Al Hoceïma a un climat côtier doux — 30 degrés en été, 6 degrés en hiver — mais avec un air marin humide toute l'année. C'est cette humidité qui va peser le plus.

*(Passe à la diapositive 4)*

---

### Diapositive 04 — Enveloppe thermique et consignes *(2 clics · ~1 min 05 s)*

**[À L'ÉCRAN : Maquette 3D Z01 et tableau de l'enveloppe à gauche]**

Voici comment la chambre, appelée zone Z01, est modélisée dans HAP. Comme elle est encastrée dans un hôpital climatisé, un seul mur donne dehors : la façade Ouest avec sa fenêtre. Les autres parois donnent sur des locaux climatisés ; elles sont donc quasi adiabatiques, sans infiltration, avec des marges HAP laissées à zéro pour cent pour voir les besoins réels.

**👉 [CLIC 1 → Consignes hygrothermiques en haut à droite]**

Les consignes sont tenues 24 heures sur 24 : 24 degrés et au maximum 50 % d'humidité en été, 21 degrés et au minimum 45 % en hiver, à débit constant de 222 litres par seconde en tout air neuf.

**👉 [CLIC 2 → Apports internes en bas à droite]**

Les apports internes restent faibles : un patient au repos, 240 watts d'éclairage et 300 watts d'appareils médicaux.

*(Passe à la diapositive 5)*

---

### Diapositive 05 — Architecture CVC et confinement *(3 clics · ~1 min 30 s)*

**[À L'ÉCRAN : Coupe 3D animée du système]**

Regardons maintenant le fonctionnement complet de l'installation. Sur cette coupe animée, l'air circule toujours de la gauche vers la droite en trois étapes.

**👉 [CLIC 1 → Bloc 01 · CTA hygiénique à gauche]**

À gauche, en bleu, la centrale de traitement d'air aspire 800 mètres cubes par heure d'air neuf extérieur. Elle le filtre en G4 et F9, puis le traite selon la saison grâce à la batterie froide, la batterie chaude, le post-chauffage et l'humidificateur vapeur, avant de le souffler par le plafond.

**👉 [CLIC 2 → Bloc 02 · Confinement & sas au centre]**

Au centre, en vert, comme on extrait plus qu'on ne souffle, 100 mètres cubes par heure passent en permanence du sas vers la chambre. Ça maintient la dépression à moins 2,5 pascals, surveillée en temps réel par un capteur avec alarme.

**👉 [CLIC 3 → Bloc 03 · Extraction BIBO à droite]**

À droite, en rouge, l'air est repris en bas près du lit, à 30 centimètres du sol, pour capter les aérosols sans qu'ils remontent vers les soignants. Les 900 mètres cubes par heure traversent un caisson sécurisé BIBO avec filtre HEPA H14 — qui permet de changer le filtre sans danger — avant d'être rejetés verticalement dehors.

*(Passe à la diapositive 6)*

---

### Diapositive 06 — Comparaison des variantes thermiques *(2 clics · ~1 min 05 s)*

**[À L'ÉCRAN : Barres grises — Cas initial (parois exposées)]**

Passons aux résultats HAP 6.2. Pour tester l'effet de l'isolation, j'ai d'abord simulé en gris un cas initial où tous les murs donnent dehors.

**👉 [CLIC 1 → Barres bleues — Cas retenu (adiabatique)]**

En bleu, voici notre cas réaliste avec les murs intérieurs adiabatiques. À gauche, les besoins propres de la chambre baissent nettement. Mais regardez au milieu : la batterie froide reste exactement bloquée à 6,2 kilowatts !

**👉 [CLIC 2 → Badge « = 0 % d'écart ! » et 3 cartes à droite]**

On réduit donc les besoins de la pièce de 28 % en froid et 44 % en chaud, mais on a zéro pour cent d'écart sur la batterie froide. Pour le reste, on obtient 4,3 kilowatts en chaud, 2,3 kilowatts de post-chauffage et 3,96 kilogrammes par heure de vapeur. Pourquoi la batterie froide ne change-t-elle pas ? Voyons la réponse.

*(Passe à la diapositive 7)*

---

### Diapositive 07 — Bilan thermique : poids de l'air neuf *(1 clic · ~1 min 05 s)*

**[À L'ÉCRAN : Anneau gauche — Pic d'été (70 % air neuf)]**

Voici la réponse. À gauche, au pic d'été, sur une charge totale de 4,4 kilowatts, le traitement de l'air neuf extérieur en bleu représente déjà 70 % du bilan, entre la température et l'humidité. La chambre elle-même ne pèse que 25 %, et le ventilateur 5 %.

**👉 [CLIC 1 → Anneau droit — Pic d'hiver (96 % air neuf) + synthèse]**

Et à droite, en hiver, c'est encore plus marquant : sur 7,1 kilowatts, l'air neuf grimpe à 96 % de toute la charge, contre seulement 4 % pour la chambre !

C'est donc très clair : en 100 % air neuf sans recyclage, la pièce pèse très peu face au renouvellement d'air. En été, la batterie froide doit toujours refroidir le même air extérieur jusqu'à 13 degrés pour le sécher : c'est pour ça qu'elle reste bloquée à 6,2 kilowatts. Suivons maintenant ce cycle d'été en détail.

*(Passe à la diapositive 8)*

---

### Diapositive 08 — Cycle psychrométrique d'été *(2 clics · ~1 min 10 s)*

**[À L'ÉCRAN : Diagramme psychrométrique d'été animé à gauche]**

Ce diagramme animé montre le chemin exact de l'air au pic d'été, en juin à 15 heures, depuis l'extérieur jusqu'à la chambre.

**👉 [CLIC 1 → Étapes 1 à 4 à droite]**

Au point 1, l'air neuf entre chaud et humide à 30,2 degrés et 11,5 grammes d'eau par kilogramme. Pour retirer l'humidité en trop, la batterie froide le refroidit très bas, jusqu'à 13 degrés au point 2 : l'eau condense et l'air est séché à 9,3 grammes par kilogramme, ce qui demande les 6,2 kilowatts de froid. Après le petit réchauffement du ventilateur au point 3 à 13,7 degrés, cet air serait trop glacé pour un patient. Le post-chauffage le réchauffe donc à humidité constante jusqu'à 20,1 degrés au point 4.

**👉 [CLIC 2 → Étape 5 · Consigne validée]**

Une fois dans la chambre, l'air capte les apports internes et atteint pile le point 5 : 24 degrés et 50 % d'humidité. Voyons maintenant le cycle d'hiver.

*(Passe à la diapositive 9)*

---

### Diapositive 09 — Cycle psychrométrique d'hiver *(2 clics · ~1 min 00 s)*

**[À L'ÉCRAN : Diagramme psychrométrique d'hiver animé à droite]**

En hiver extrême, le fonctionnement est exactement l'inverse de l'été.

**👉 [CLIC 1 → Étapes 1 à 4 à gauche]**

Au point 1, l'air extérieur arrive froid et trop sec : 5,9 degrés pour seulement 2,9 grammes d'eau par kilogramme. La batterie chaude le chauffe d'abord jusqu'à 21,7 degrés au point 2, puis le ventilateur l'amène à 22,4 degrés au point 3. Comme l'air est alors beaucoup trop sec pour le patient, l'humidificateur injecte de la vapeur d'eau au point 4 pour remonter à 7 grammes par kilogramme, ce qui demande 3,96 kilogrammes de vapeur par heure.

**👉 [CLIC 2 → Étape 5 · Consigne validée]**

Dans la chambre, l'air compense les faibles pertes du mur Ouest et arrive exactement au point 5 : 21,1 degrés et 45 % d'humidité. Regardons maintenant le bilan sur toute l'année.

*(Passe à la diapositive 10)*

---

### Diapositive 10 — Bilan énergétique annuel *(2 clics · ~1 min 20 s)*

**[À L'ÉCRAN : Les 4 KPIs en haut]**

Sur une année complète de 8 760 heures, la chambre consomme 22 035 kilowattheures, soit environ 2 644 dollars par an. Le groupe d'eau glacée est performant avec un COP de 4,33. Mais regardez le deuxième chiffre : 49,3 % de l'électricité — presque la moitié — part uniquement dans le post-chauffage.

**👉 [CLIC 1 → Graphique en barres horizontales à gauche]**

À gauche, la barre rouge du post-chauffage dépasse 10 800 kilowattheures, soit plus du double de la consommation du groupe froid.

**👉 [CLIC 2 → Courbe mensuelle Jan → Déc à droite]**

À droite, on comprend pourquoi : à Al Hoceïma, l'air marin reste humide toute l'année. Pour tenir la limite de 50 % d'humidité, la batterie froide déshumidifie douze mois sur douze. Le post-chauffage tourne donc tous les mois et culmine en janvier, quand les apports de la pièce sont les plus faibles. Terminons avec la conclusion.

*(Passe à la diapositive 11)*

---

### Diapositive 11 — Conclusion et perspectives *(2 clics · ~1 min 00 s)*

**[À L'ÉCRAN : Bandeau des 4 équipements retenus en haut]**

Avec une marge catalogue de 10 à 15 % sur les calculs HAP, nous retenons quatre équipements : un groupe froid d'environ 7 kilowatts, une batterie chaude d'environ 5 kilowatts, un post-chauffage de 2,5 à 3 kilowatts et un humidificateur vapeur de 4 kilogrammes par heure.

**👉 [CLIC 1 → Les 3 cartes de conclusion]**

Trois points sont à retenir. Le confinement sanitaire est validé 24 heures sur 24 avec le sas et le filtre HEPA H14. Le post-chauffage est clairement le poste critique à optimiser. En perspectives, il faudra simuler une récupération de chaleur à eau glycolée — sans contact entre les flux d'air —, intégrer le ventilateur BIBO réel et asservir la pression.

**👉 [CLIC 2 → Bandeau de synthèse final en bas]**

En une phrase : en climat côtier humide, l'enjeu énergétique d'une chambre d'isolement 100 % air neuf, c'est avant tout la maîtrise de la déshumidification et du post-chauffage.

*(Passe à la diapositive 12)*

---

### Diapositive 12 — Merci *(0 clic · ~0 min 10 s)*

**[À L'ÉCRAN : Merci pour votre attention + boutons Annexes A1–A3]**

Je vous remercie beaucoup pour votre attention, et je suis à votre disposition pour répondre à vos questions.

---

## Bonus — Phrases prêtes si le jury demande une Annexe (Q&R)

- **Annexe A1 · Horaire (Diapo 13) :**
  > « Sur une journée type de juillet, la batterie froide varie entre 4,3 kilowatts le matin et 6,2 kilowatts vers 15–16 heures. Mais le post-chauffage reste actif 24 heures sur 24, entre 1,5 et 2,1 kilowatts, surtout la nuit quand les apports solaires tombent. »

- **Annexe A2 · Confort (Diapo 14) :**
  > « Sur les 8 760 heures simulées, on a zéro heure hors consigne et une température très stable entre 20,9 et 22 degrés. La chaudière ne consomme presque rien (2 kilowattheures par an) parce que la batterie froide déshumidifie presque toute l'année et c'est le post-chauffage électrique qui réchauffe ensuite. »

- **Annexe A3 · Solveur (Diapo 15) :**
  > « J'ai revérifié indépendamment les cinq états été et hiver dans mon propre solveur Excel avec la formule de Magnus-Tetens à 101,3 kilopascals : tous les points coïncident exactement avec Carrier HAP 6.2. »

---

## Questions fréquentes du jury — Réponses simples prêtes à dire

1. **« C'est quoi un sas et d'où viennent les 100 m³/h ? »**
   > « C'est une petite pièce tampon à deux portes entre le couloir et la chambre. Comme on extrait 900 mètres cubes par heure pour 800 soufflés, les 100 mètres cubes par heure manquants entrent en continu du sas vers la chambre, ce qui empêche l'air contaminé de sortir vers le couloir. »

2. **« Pourquoi la batterie froide reste-t-elle à 6,2 kW quand on isole les murs ? »**
   > « Parce qu'en 100 % air neuf sans recyclage, elle reçoit toujours le même débit d'air extérieur à 30,2 degrés et doit toujours le descendre à 13 degrés pour le sécher. Même débit, même entrée, même sortie : sa puissance reste donc fixe à 6,2 kilowatts, et c'est le post-chauffage derrière qui s'adapte à l'isolation des murs. »

3. **« Comment réduire les 49 % de post-chauffage sans risque sanitaire ? »** *(→ Démo possible sur `Simulateur_CVC_AlHoceima.html`)*
   > « Grâce à une boucle de récupération à eau glycolée entre l'air extrait et l'air neuf : seul le liquide circule entre deux batteries séparées, donc zéro contact entre les flux d'air et zéro contamination croisée. Si le protocole médical le permet, on peut aussi assouplir la limite d'humidité vers 55 ou 60 %. »

4. **« Pourquoi souffler au plafond et reprendre en bas à 30 cm près du lit ? »**
   > « Pour créer un balayage propre du haut vers le bas qui pousse les aérosols vers la grille basse près du lit, loin du visage des soignants, avant filtration absolue HEPA H14 en caisson BIBO. »

5. **« D'où viennent les puissances finales ~7 kW, ~5 kW, 2,5–3 kW et 4 kg/h ? »**
   > « Ce sont les puissances exactes calculées par HAP avec 0 % de marge — 6,2 kW, 4,3 kW, 2,3 kW et 3,96 kg/h — majorées de 10 à 15 % pour choisir les tailles catalogues constructeurs. »
