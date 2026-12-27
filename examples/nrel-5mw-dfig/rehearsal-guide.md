# Guide de répétition & soutenance — Modélisation électromécanique d'une éolienne NREL 5 MW à génératrice MADA (DFIG)

> **Durée cible configurée :** ~20 minutes *(estimation approximative basée sur 130 mots/min et le poids technique de chaque diapositive ; durée brute des notes actuelles ≈ 6.1 min avant développements oraux et questions)*.
> **Mode :** `academic-defense` · **Nombre de diapositives :** 10

---

## Diapositive 01 — Modélisation électromécanique d'une éolienne NREL 5 MW DFIG
- **Temps conseillé :** `1 min 14 s` *(gabarit `01-title`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (cadrage / synthèse sans micro-animation)
- **Message principal à faire passer :** Modélisation électromécanique d'une éolienne NREL 5 MW DFIG
- **Trame orale & explication technique :** Diapositive de couverture académique (ENSA Al Hoceïma, Filière Génie Énergétique et Énergies Renouvelables). Présenter le périmètre : modélisation complète de l'éolienne de référence NREL 5 MW couplée à une génératrice asynchrone à double alimentation (MADA/DFIG) et évaluation critique des scénarios de vent S1 à S4 issus du rapport source.
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *Plan de l'étude électromécanique NREL 5 MW DFIG*. »
- **Question probable du jury :** *Pourquoi avoir choisi l'éolienne de référence NREL 5 MW couplée à une MADA (DFIG) plutôt qu'une machine synchrone à aimants permanents (PMSG) ?*
- **Réponse technique suggérée :** La NREL 5 MW est un benchmark international ouvert (Jonkman et al., 2009) largement documenté, et la MADA permet la vitesse variable tout en limitant la puissance des convertisseurs RSC/GSC à environ 25–30 % de la puissance nominale, ce qui réduit le coût et les pertes.

## Diapositive 02 — Plan de l'étude électromécanique NREL 5 MW DFIG
- **Temps conseillé :** `1 min 24 s` *(gabarit `17-plan`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (cadrage / synthèse sans micro-animation)
- **Message principal à faire passer :** Plan de l'étude électromécanique NREL 5 MW DFIG
- **Trame orale & explication technique :** Plan structuré de la soutenance en six axes séquentiels (01 à 06), corrigeant le saut de numérotation observé sur le plan du PDF source (où l'axe 03 avait été omis entre 02 et 04). Présenter brièvement le fil conducteur : système de référence, modélisation aérodynamique, conversion MADA, architecture Simulink, résultats et limites, puis conclusions et traçabilité.
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *La turbine NREL 5 MW ancre le modèle sur six paramètres nominaux*. »
- **Question probable du jury :** *Quel est le fil conducteur logique entre la modélisation aérodynamique et les scénarios Simulink S1–S4 ?*
- **Réponse technique suggérée :** Chaque bloc alimente le suivant : les paramètres géométriques fixent la puissance disponible, les courbes Cp(λ, β) pilotent le couple mécanique transmis par le multiplicateur G = 97 à la DFIG, et les scénarios S1–S4 testent la régulation globale en dessous et au-dessus de 11,4 m/s.

## Diapositive 03 — La turbine NREL 5 MW ancre le modèle sur six paramètres nominaux
- **Temps conseillé :** `2 min 24 s` *(gabarit `07-bento-overview`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (diapositive conceptuelle / texte)
- **Message principal à faire passer :** La turbine NREL 5 MW ancre le modèle sur six paramètres nominaux
- **Trame orale & explication technique :** Paramètres nominaux vérifiés à partir du tableau p. 3 du PDF source. Vérification géométrique importante : la Figure 1 du PDF source indique par erreur 'Rayon du moyeu : 3 m' avec une longueur de pale de 61,5 m et un diamètre rotor de 126 m (R = 63 m). En réalité, R − L_pale = 63 − 61,5 = 1,5 m : le rayon du moyeu est 1,5 m et son diamètre est 3 m (confirmé par Jonkman et al., 2009). Vitesse génératrice nominale calculée : Ng = 97 × 12,1 = 1 173,7 tr/min.
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *La puissance captée évolue comme le cube de la vitesse du vent*. »
- **Question probable du jury :** *Votre source indiquait un rayon de moyeu de 3 m ; comment avez-vous vérifié la cohérence géométrique ?*
- **Réponse technique suggérée :** Avec un diamètre rotor de 126 m (R = 63 m) et une longueur de pale de 61,5 m, le rayon du moyeu vaut exactement R − L_pale = 1,5 m ; 3 m correspond au diamètre du moyeu, ce qui est confirmé par le rapport NREL/TP-500-38060.

## Diapositive 04 — La puissance captée évolue comme le cube de la vitesse du vent
- **Temps conseillé :** `2 min 14 s` *(gabarit `05-governing-equation`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (diapositive conceptuelle / texte)
- **Message principal à faire passer :** La puissance captée évolue comme le cube de la vitesse du vent
- **Trame orale & explication technique :** Formules fondamentales de l'extraction éolienne (PDF p. 4). La puissance cinétique disponible dans la veine d'air vaut P_vent = 0,5 * rho * A * v^3. Au point nominal (D = 126 m => A = pi * 63^2 = 12 469 m², v = 11,4 m/s, et en supposant rho = 1,225 kg/m³ en conditions ISO niveau de la mer), on obtient P_vent = 11,31 MW. En appliquant Cp,max = 0,4659, la puissance aérodynamique captée atteint 5,27 MW, cohérente avec 5,0 MW électriques après rendement mécanique/électrique (~95 %).
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *Le calage β réduit Cₚ pour écrêter la puissance par vent fort*. »
- **Question probable du jury :** *Quelle est la sensibilité de la puissance disponible aux hypothèses sur la masse volumique de l'air ρ ?*
- **Réponse technique suggérée :** P_vent est proportionnelle à ρ (1,225 kg/m³ en conditions ISO niveau de la mer) et surtout au cube de la vitesse du vent v³ : une variation de 10 % sur v entraîne +33 % sur P_vent, bien supérieure aux écarts de densité thermique.

## Diapositive 05 — Le calage β réduit Cₚ pour écrêter la puissance par vent fort
- **Temps conseillé :** `1 min 57 s` *(gabarit `11-sensitivity-analysis`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (diapositive conceptuelle / texte)
- **Message principal à faire passer :** Le calage β réduit Cₚ pour écrêter la puissance par vent fort
- **Trame orale & explication technique :** Analyse paramétrique du coefficient de puissance Cp(lambda, beta). Le PDF source (p. 5, Fig. 2) documente un maximum Cp,max = 0,4659 à lambda = 7,5 et beta = 0°, soit 78,6 % de la limite théorique de Betz (16/27 = 0,5926). Les courbes tracées ici proviennent d'un modèle analytique standard calibré exactement sur ce pic source pour illustrer la sensibilité à l'angle de calage beta (0° à 20°). Au régime nominal (11,4 m/s, 12,1 tr/min), lambda_nom = 7,00.
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *La MADA répartit la puissance entre stator direct et convertisseur rotor*. »
- **Question probable du jury :** *Pourquoi le modèle ne peut-il jamais atteindre la limite théorique de Betz (0,5926) ?*
- **Réponse technique suggérée :** La limite de Betz suppose un disque actuateur idéal sans traînée ni pertes en bout de pale ; les effets visqueux, la rotation du sillage et le nombre fini de pales limitent l'optimum pratique de la NREL 5 MW à Cp,max = 0,4659 (78,6 % de Betz).

## Diapositive 06 — La MADA répartit la puissance entre stator direct et convertisseur rotor
- **Temps conseillé :** `2 min 27 s` *(gabarit `03-hero-visual`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (diapositive conceptuelle / texte)
- **Message principal à faire passer :** La MADA répartit la puissance entre stator direct et convertisseur rotor
- **Trame orale & explication technique :** Principe de la génératrice asynchrone à double alimentation (MADA / DFIG, PDF p. 7–8). Le stator est raccordé directement au réseau électrique, tandis que le rotor bobiné est alimenté via deux convertisseurs dos à dos (RSC côté rotor, GSC côté réseau) reliés par un bus continu. Cette architecture ne dimensionne les convertisseurs que pour la puissance de glissement (environ 25 à 30 % de la puissance nominale). Le signe du glissement s = (omega_s - omega_g) / omega_s définit trois régimes : hyposynchrone (s > 0, rotor absorbe), synchrone (s = 0), hypersynchrone (s < 0, rotor injecte).
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *L'architecture couple modèle aérodynamique, arbre 1 masse et DFIG d-q*. »
- **Question probable du jury :** *Comment circule l'énergie dans le rotor en régime hyposynchrone par rapport au régime hypersynchrone ?*
- **Réponse technique suggérée :** En hyposynchrone (s > 0, ωg < ωs), la voie rotorique absorbe de la puissance du réseau via GSC/RSC pour maintenir le synchronisme du champ ; en hypersynchrone (s < 0, ωg > ωs), le stator et le rotor injectent tous deux de la puissance active vers le réseau.

## Diapositive 07 — L'architecture couple modèle aérodynamique, arbre 1 masse et DFIG d-q
- **Temps conseillé :** `1 min 57 s` *(gabarit `08-methodology-assumptions`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (diapositive conceptuelle / texte)
- **Message principal à faire passer :** L'architecture couple modèle aérodynamique, arbre 1 masse et DFIG d-q
- **Trame orale & explication technique :** Synthèse des sous-systèmes Simulink documentés aux pages 9 à 13 du PDF source (Wind_Profile, Wind_and_Aerodynamics, Mechanical_Drivetrain, DFIG_Generator_dq, Pitch_Controller, DFIG_Torque_Controller). Correction physique majeure par rapport à la Figure 7 du PDF source : sur le schéma original, la flèche 'Commande de pitch' pointait à tort vers la génératrice DFIG. Elle est ici reconnectée à sa cible physique réelle, le Modèle aérodynamique (variation de l'angle de calage beta des pales), tandis que la Commande de couple agit sur la DFIG.
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *Le pitch stabilise 5,0 MW en S3–S4 mais laisse un dépassement en S2*. »
- **Question probable du jury :** *Quelles sont les conséquences principales de l'hypothèse d'une transmission mécanique à 1 masse ?*
- **Réponse technique suggérée :** Le modèle 1 masse capture correctement le bilan énergétique moyen mais néglige les modes propres de torsion entre l'arbre lent et l'arbre rapide, qui deviennent critiques lors des rafales brusques ou des défauts réseau.

## Diapositive 08 — Le pitch stabilise 5,0 MW en S3–S4 mais laisse un dépassement en S2
- **Temps conseillé :** `2 min 35 s` *(gabarit `10-results-dashboard`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (diapositive conceptuelle / texte)
- **Message principal à faire passer :** Le pitch stabilise 5,0 MW en S3–S4 mais laisse un dépassement en S2
- **Trame orale & explication technique :** Synthèse strictement fidèle des quatre scénarios de vent simulés sous Simulink (PDF source p. 14–16). Aucune série temporelle n'a été inventée : seuls les régimes établis documentés dans les graphiques et la conclusion du PDF sont comparés. S1 (vent constant 10,6 m/s) se stabilise vers 4,14 MW avec beta ~ 0,06°. S2 (échelon 11,4 -> 12,0 m/s) se stabilise à 5,64 MW (+12,8 % au-dessus de la cible 5,00 MW) avec beta ~ 1,4°. S3 (échelon 11,4 -> 15,0 m/s) et S4 (rampe 11,4 -> 15,0 m/s) régulent correctement autour de 5,00 MW grâce à un calage soutenu (beta ~ 10,4° à 10,5°).
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *Le dépassement de 5,64 MW en S2 révèle un réglage incomplet de la boucle*. »
- **Question probable du jury :** *Pourquoi la puissance exportée se stabilise-t-elle à 5,64 MW en S2 alors que S3 et S4 régulent bien à 5,00 MW ?*
- **Réponse technique suggérée :** En S2 (12,0 m/s, juste au-dessus du nominal 11,4 m/s), l'angle de calage atteint seulement ~1,4°, insuffisant pour écrêter l'excédent aérodynamique sans limitation active stricte ; à 15,0 m/s (S3/S4), la boucle pitch s'ouvre à ~10,4°–10,5° et ramène la puissance à 5,00 MW.

## Diapositive 09 — Le dépassement de 5,64 MW en S2 révèle un réglage incomplet de la boucle
- **Temps conseillé :** `2 min 03 s` *(gabarit `13-limitations-uncertainty`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (cadrage / synthèse sans micro-animation)
- **Message principal à faire passer :** Le dépassement de 5,64 MW en S2 révèle un réglage incomplet de la boucle
- **Trame orale & explication technique :** L'intégrité d'ingénierie impose de mettre en avant les limites du modèle. Le dépassement confirmé en S2 (5,64 MW contre 5,00 MW visés, soit +12,8 % calculés) indique que le régulateur de calage et le limiteur de puissance n'écrêtent pas suffisamment juste au-dessus du vent nominal (12,0 m/s). S'ajoutent trois limites structurelles : modèle mécanique à 1 masse (ignore les modes de torsion), convertisseurs RSC/GSC non modélisés en détail, et absence de validation quantitative directe contre le benchmark FAST/OpenFAST de Jonkman et al.
- **Transition vers la suite :** « Après avoir établi ce point, passons à : *Un modèle fonctionnel prêt pour l'écrêtage actif et la validation NREL*. »
- **Question probable du jury :** *Quelle est la priorité numéro un pour rendre ce modèle exploitable en ingénierie industrielle ?*
- **Réponse technique suggérée :** Implémenter une limitation active stricte à 5,00 MW en zone de transition (11,4–12,5 m/s) pour supprimer le dépassement +12,8 % en S2, puis intégrer les convertisseurs RSC/GSC et valider les transitoires face à OpenFAST.

## Diapositive 10 — Un modèle fonctionnel prêt pour l'écrêtage actif et la validation NREL
- **Temps conseillé :** `1 min 45 s` *(gabarit `15-conclusion-next-steps`)*
- **Repères d'animation (clic manuel) :** 0 clic — affichage immédiat (cadrage / synthèse sans micro-animation)
- **Message principal à faire passer :** Un modèle fonctionnel prêt pour l'écrêtage actif et la validation NREL
- **Trame orale & explication technique :** Conclusion structurée en deux volets : les acquis validés (chaîne électromécanique complète NREL 5 MW–DFIG opérationnelle sous MATLAB/Simulink, régulation efficace à 15 m/s) et la feuille de route technique priorisée en trois étapes concrètes : (1) implémenter une limitation active de puissance à 5,0 MW en zone de transition S2, (2) intégrer les convertisseurs RSC/GSC et le bus DC, et (3) valider les transitoires face aux données de référence Jonkman/NREL.
- **Transition vers la suite :** « Je vous remercie de votre attention et reste à votre disposition pour vos questions. »
- **Question probable du jury :** *Comment validez-vous quantitativement les prochaines évolutions du modèle ?*
- **Réponse technique suggérée :** En comparant les courbes de puissance, vitesse rotor et angle de calage obtenues sous Simulink aux résultats de référence publiés par Jonkman et al. (2009) sous FAST/OpenFAST sur des profils de vent identiques.

---

## Points techniques clés à être prêt à défendre (traçabilité interne)

| ID | Affirmation / Valeur | Statut interne | Justification |
|---|---|---|---|
| P1 | Puissance nominale 5 MW, D = 126 m, H moyeu = 90 m, v nom = 11,4 m/s, N r = 12,1 tr/min, G = 97 | `SOURCE` | PDF source, p. 3 (Tableau paramètres NREL 5 MW) |
| P2 | Rayon du moyeu vérifié = 1,5 m (diamètre moyeu = 3 m) ; pale = 61,5 m ; R = 63 m | `CALCULATED` | R_hub = D/2 - L_blade = 63 - 61.5 = 1.5 m |
| P3 | Surface balayée A = 12 469 m² ; ωr = 1,267 rad/s ; λ nom = 7,00 ; Ng = 1 173,7 tr/min | `CALCULATED` | A = pi*63^2; omega_r = 2*pi*12.1/60; lambda = 63*omega_r/11.4; Ng = 97*12.1 |
| P4 | Masse volumique de l'air ρ = 1,225 kg/m³ (conditions standard ISO niveau de la mer) | `ASSUMED` | Hypothèse aérodynamique standard pour la vérification numérique de P vent |
| P5 | Puissance cinétique disponible au nominal P vent = 11,31 MW ; P aéro(Cp,max) = 5,27 MW | `CALCULATED` | 0.5 * 1.225 * 12468.98 * 11.4^3 / 1e6 = 11.31 MW |
| P6 | Optimum aérodynamique Cp,max = 0,4659 à λ = 7,5 et β = 0° ; limite de Betz 16/27 = 0,5926 | `SOURCE` | PDF source, p. 5 (Figure 2) |
| P7 | Famille de courbes paramétriques Cp(λ, β) pour β ∈ {0°, 5°, 10°, 15°, 20°} | `CALCULATED` | Modèle analytique Heier/Slootweg calibré exactement sur le pic source Cp,max = 0,4659 à λ = 7,5. |
| P8 | Architecture MADA (DFIG) et régimes de glissement s > 0, s = 0, s < 0 | `ILLUSTRATIVE` | PDF source, p. 7–8 (schéma vectoriel éditable) |
| P9 | Architecture MATLAB/Simulink (transmission 1 masse, DFIG repère d-q, commandes pitch et couple) | `SOURCE` | PDF source, p. 9–13 (câblage pitch corrigé vers le modèle aérodynamique) |
| P10 | Scénarios S1 (4,14 MW), S2 (5,64 MW, +12,8 %), S3 (~5,00 MW, β ≈ 10,4°), S4 (~5,00 MW, β ≈ 10,5°) | `DIGITIZED` | PDF source, p. 14–16 (valeurs stabilisées uniquement ; aucune série temporelle synthétisée) |
