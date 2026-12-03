# Note d'hypothèses – Maison R+1 (RDC familial + 2 appartements F2) – Djibouti

**Projet :** maison_r1_2apparts — **Phase :** Avant-projet sommaire (APS), indice A — **Date :** 03/12/2026
**Maître d'ouvrage :** à compléter — **Lieu :** Djibouti (parcelle à préciser)
**Établi par :** Ingénieur génie civil (IA) — **Vérifié par :** ………

> **AVERTISSEMENT – AVANT-PROJET.** Ce dossier est une étude d'avant-projet établie à partir d'un croquis manuscrit.
> Le prédimensionnement est indicatif. Plans, quantités et ferraillages **doivent être vérifiés et complétés par un
> ingénieur qualifié / bureau d'études structure avant toute exécution**. Les prix sont des **estimations** à actualiser
> par consultation d'entreprises.

---

## 1. Documents produits

| Fichier | Contenu |
|---|---|
| `Plans_maison_r1_2apparts.dxf` | 13 planches (voir § 8), DXF R2010, unités en mètres, échelle 1:1 |
| `DQE_maison_r1_2apparts.xlsx` | Page de garde, avant-métré (formules visibles), DQE (13 lots), récapitulatif HT / TVA / TTC |
| `Planning_maison_r1_2apparts.xlsx` | Planning (WORKDAY.INTL, vendredi chômé), Gantt hebdomadaire, rendements, ressources |
| `apercu_plans.png`, `apercu_RDC.png`, `apercu_R1.png` | Aperçus des plans |
| `donnees_projet.json` | Source unique des dimensions, lue par tous les scripts |
| `geometrie.py`, `generer_plans.py`, `generer_dqe.py`, `generer_planning.py` | Scripts de génération (relancer après toute modification du JSON) |

---

## 2. Lecture du croquis

- **Document :** croquis manuscrit du RDC (`croquis/croquis_RDC_R1.jpg`). La photo est tournée de 90° ; elle a été lue après redressement.
- **Type d'ouvrage :** maison individuelle en maçonnerie et ossature béton armé. Le croquis montre le RDC ; le R+1 est conçu à la demande du client (2 appartements identiques, escalier extérieur sur la façade gauche).
- **Emprise :** 12,00 m × 8,00 m, soit 96,00 m² au sol et 192,00 m² de plancher brut sur 2 niveaux.
- **Repère des plans :** origine au nu extérieur de l'angle façade principale / façade gauche. X suit la façade principale (0 à 12 m), Y va vers l'arrière (0 à 8 m).
- **Façades :**
  - disponibles (ouvertures possibles) : façade principale (Y = 0, 12 m) et façade gauche (X = 0, 8 m) ;
  - mitoyennes (aucune ouverture) : arrière (Y = 8) et droite (X = 12).

### Cotes lues sur le croquis

| Élément | Cote écrite | Cote retenue |
|---|---|---|
| Longueur (façade principale / arrière) | 12 m | 12,00 m hors tout |
| Profondeur (côté droit) | 8 m | 8,00 m hors tout |
| Façade gauche | 2 + 2 + 4 = 8 m | WC/douche 2 m, cuisine 2 m, chambre parentale 4 m |
| Long de la façade principale | 2 m puis 4 m | WC/douche 2 m, hall 4 m |
| Chambres 1 et 2 | environ 2 m de large (peu lisible) | réorganisées en 2 × 3 m (voir § 3) – **À CONFIRMER** |
| Épaisseurs des murs | non indiquées | extérieurs 20 cm, refends 15 cm, cloisons 10 cm – **À CONFIRMER** |
| Hauteurs | non indiquées | HSP 2,80 m, hauteur d'étage 3,06 m – **À CONFIRMER** |

---

## 3. RDC – adaptations du croquis

Les surfaces du RDC sont nettes, murs et poteaux déduits. Elles sont calculées dans `geometrie.py` et reprises à l'identique dans le DXF et l'avant-métré.

| Pièce | Surface (m²) | Remarque |
|---|---|---|
| WC / douche | 3,06 | Angle avant gauche, châssis F5 sur chaque façade |
| Cuisine | 3,28 | Fenêtre F4 sur la façade gauche, le long de l'escalier : verre imprimé |
| Hall d'entrée | 14,43 | Porte d'entrée PE1, fenêtre F3 |
| Chambre parentale | 15,73 | Fenêtre F3 sur la façade gauche, sous le palier de l'escalier |
| Salon | 26,90 | Aucune façade : voir ci-dessous |
| Chambre 2 | 10,62 | Fenêtre F1 en façade principale |
| Chambre 1 | 10,15 | Fenêtre F1 en façade principale, accès par le salon |
| **Total RDC** | **84,17** | |

**Points signalés et solutions retenues :**

1. **Chambres d'environ 2 m de large.** Une largeur de 2 m est insuffisante : un lit et une circulation demandent au moins 2,70 m. Les chambres 1 et 2 sont donc placées côte à côte le long de la façade principale, avec 3 m × 4 m chacune. Chaque chambre a ainsi sa fenêtre. La chambre 1 s'ouvre sur le salon. **À CONFIRMER avec le client.**
2. **Salon sans façade** (arrière et droite mitoyens). Trois dispositifs sont combinés :
   - une porte vitrée PV de 1,20 m à 2 vantaux entre le hall et le salon, qui apporte la lumière de la façade principale ;
   - un **lanterneau ouvrant LT** de 1,00 × 1,00 m dans le plancher haut du RDC ;
   - une **courette** de 1,90 × 1,40 m à ciel ouvert au R+1 (angle arrière droit), qui permet l'éclairage zénithal et la ventilation par tirage thermique ;
   - en complément, un extracteur d'air mécanique dans le salon.
   La courette sert aussi à ventiler la SDB B. **À CONFIRMER** : acceptation par le client et conformité au règlement d'urbanisme.
3. **Cloison chambre parentale / salon à X = 4,50 m.** Elle dégage un passage entre le hall et le salon. **À CONFIRMER.**
4. **Intimité de la cuisine (F4).** La fenêtre longe l'escalier extérieur ; elle reçoit un verre imprimé et une grille.

---

## 4. R+1 – aménagement retenu (2 appartements F2 identiques)

Les deux appartements sont disposés en miroir de part et d'autre de l'axe X = 6,00 m. Les pièces de vie sont en façade principale. Les pièces de service et la circulation sont côté arrière (mitoyen, sans fenêtre).

```
 Y=8  +-------------------------------------------------------+-----------+
      |  PALIER EXT.  →  PP   COULOIR COMMUN (11,05 m²)       | COURETTE  |
      |  (escalier)           largeur ~1,20 m                 | 1,83 m²   |
 Y=6,6+---------+--------+-----------------+--------+--------+-----------+
      | SDB/WC A| Entrée |                 | Entrée | SDB/WC B          |
      | 4,04 m² | A      |  Séjour + cuis. | B      | 4,04 m²           |
      |  (F5 ←) | 3,51m² |  A    |    B    | 3,51m² |  (F5 → courette)  |
 Y=4  +---------+--+-----+ 16,99 | 16,99   +-----+--+-------------------+
      | Chambre A  |       m²    |   m²          |   Chambre B         |
      | (F3 ←)     |             |               |                     |
      | 10,15 m²   |             |               |   10,15 m²          |
      |   F1       |     F2      |     F2        |      F1             |
 Y=0  +------------+-------------+---------------+---------------------+
     X=0          X=3          X=6            X=9                  X=12
                    FAÇADE PRINCIPALE (Y = 0)
 Escalier extérieur le long de la façade gauche (X = -1,20 à 0), départ à Y = 1,66,
 arrivée sur le palier arrière (Y = 6,70 à 8,00) puis porte palière PP (façade gauche).
```

| Local | Appartement A (m²) | Appartement B (m²) |
|---|---|---|
| Séjour + cuisine ouverte | 16,99 | 16,99 |
| Chambre | 10,15 | 10,15 |
| Entrée | 3,51 | 3,51 |
| SDB / WC | 4,04 | 4,04 |
| **Total par appartement** | **34,69** | **34,69** |
| Couloir commun | 11,05 | |
| Courette (extérieure, étanchée) | 1,83 | |
| **Total R+1 (pièces + couloir + courette)** | **82,26** | |

**Ouvertures du R+1** (façades disponibles uniquement) :
- Façade principale : chambre A (F1 de 1,20 m), séjour A (F2 de 1,60 m), séjour B (F2 de 1,60 m), chambre B (F1 de 1,20 m).
- Façade gauche : chambre A (seconde fenêtre F3 de 1,00 m, au-dessus du départ de l'escalier), SDB A (châssis haut F5, verre imprimé) et porte palière PP de 0,90 m sur le palier.
- SDB B : châssis haut F5 ouvrant sur la courette.
- Portes d'appartement : PA, en bois plein, sur le couloir commun.

**Limites à signaler :**
- La SDB B n'a pas de façade : elle prend jour et air uniquement sur la courette (châssis F5). Un extracteur est prévu au DQE.
- Les cuisines ouvertes sont en fond de séjour. Des hottes aspirantes sont prévues au DQE.
- La seconde fenêtre de la chambre A (F3) donne sur l'escalier commun : un verre imprimé ou un brise-vue est à prévoir pour l'intimité.

**À CONFIRMER.**

---

## 5. Escalier extérieur (façade gauche)

- Volée droite en béton armé, de 1,20 m de large, contre la façade gauche (X = −1,20 à 0,00).
- 19 contremarches de 16,9 cm et girons de 28 cm, soit 2h + g = 61,8 cm (confortable). Départ à −0,15, arrivée à +3,06.
- Paillasse de 15 cm, posée sur la longrine de départ et sur les poteaux d'escalier PE1 à PE3 (20 × 20) reliés par des poutres Pe 20 × 30.
- Palier d'arrivée de 1,20 × 1,30 m à l'arrière (Y = 6,70 à 8,00). Garde-corps métallique de 1,00 m.
- La fenêtre F3 de la chambre parentale passe sous le palier (Y = 6,80 à 7,70) ; le poteau PE2 a été placé à Y = 6,60 pour la dégager.
- **À CONFIRMER** : l'escalier déborde de 1,20 m sur la parcelle, côté façade gauche. Il faut vérifier la place disponible et la limite séparative (parcelle supposée de X = −3,00 à 12,00 et Y = −2,00 à 8,00).

---

## 6. Niveaux

| Repère | Niveau (m) |
|---|---|
| Terrain naturel (TN) supposé | −0,20 |
| Dallage RDC fini | ±0,00 (cote NGF à fixer par le géomètre – **À CONFIRMER**) |
| Dessus / dessous des longrines | −0,10 / −0,50 |
| Fond de fouille | −1,20 |
| Dessus du plancher haut du RDC | +3,00 |
| Sol fini du R+1 | +3,06 |
| Dessus du plancher terrasse | +6,06 |
| Haut de l'acrotère | +6,86 |
| Hauteur sous plafond | 2,80 m (les deux niveaux) |

---

## 7. Choix structurels et prédimensionnement (indicatif)

**Principes :**
- Ossature en poteaux et poutres BA avec remplissage en agglos creux de ciment : 20 cm en façade, 15 cm en refend, 10 cm en cloison.
- Béton dosé à 350 kg/m³, préparé avec de l'eau douce, pour tous les éléments (climat chaud et salin).
- Enrobages : 5 cm en fondation, 4 cm en façade exposée, 3 cm à l'intérieur.
- Acier HA FeE500.
- Références : BAEL 91 mod. 99 / Eurocode 2 pour le prédimensionnement, DTU 13.1, 20.1, 21, 43.1 et 26.1 pour la mise en œuvre.

**Trame :**
- axes X : 1 = 0,10 ; 2 = 3,00 ; 3 = 6,00 ; 4 = 9,00 ; 5 = 11,90 ;
- axes Y : A = 0,10 ; B = 4,00 ; C = 7,90.
- Cela donne 15 poteaux P1 à P15, plus 3 poteaux d'escalier PE1 à PE3.

**Hypothèses de charges** (plancher 16+4) :
- Plancher courant : G ≈ 5,6 kN/m² (plancher 2,85 + chape et carrelage 1,4 + cloisons 1,0 + enduit 0,3). Q = 1,5 kN/m² en habitation.
- Terrasse non accessible : G ≈ 6,3 kN/m² (forme de pente, étanchéité, protection). Q = 1,0 kN/m².

| Élément | Section retenue | Justification sommaire | Ferraillage indicatif |
|---|---|---|---|
| Poteaux P1–P15 | 20 × 20 | Poteau le plus chargé P7 (intérieur, 2 niveaux) : Nser ≈ 249 kN, Nu ≈ 350 kN, pour une capacité d'environ 550 kN | 4HA12, cadres HA6 e = 15 (10 en zone nodale) |
| Poutres porteuses Pt1 (sens Y) | 20 × 40 | Portée ≈ 3,90 m ; As nécessaire ≈ 4,1 cm² | 3HA14 inf. + 2HA10 sup. + chapeaux HA12 |
| Poutres de chaînage Pt2 (sens X) | 20 × 35 | Portée ≈ 2,90 m, supportent les murs de façade | 3HA12 inf. + 2HA10 sup. |
| Chevêtres de la courette Pc1 / Pc2 | 20 × 35 | Bord de la trémie de la courette | 3HA12 inf. + 2HA10 sup. |
| Plancher | Corps creux 16+4 | Poutrelles portant suivant X, portée ≤ 2,80 m (L/22,5 ≈ 12,4 cm < 20 cm) | Treillis soudé dans la dalle de compression |
| Longrines L1 | 20 × 40 | Chaînage des semelles, appui des murs du RDC | 3HA12 inf. + 3HA12 sup., cadres HA6 e = 20 |
| Semelles S1 (poteaux intérieurs) | 1,40 × 1,40 × 0,35 | 249 kN / 1,96 m² ≈ 0,13 MPa ≤ 0,15 MPa | HA12 e = 15 (2 sens) |
| Semelles S2 (rive) | 1,20 × 1,20 × 0,30, excentrées côté mitoyen | | HA12 e = 15 (2 sens) |
| Semelles S3 (angle) | 1,00 × 1,00 × 0,30, excentrées côté mitoyen | | HA12 e = 15 (2 sens) |
| Semelles S4 (escalier) | 0,70 × 0,70 × 0,25 | | HA10 e = 15 (2 sens) |
| Semelles filantes SF1 | 0,40 × 0,25 sous les cloisons | | 4HA10 + épingles HA6 |
| Acrotère | BA 15 cm, h = 0,80 m | | HA8 e = 20 + 2HA10 |
| Escalier | Paillasse de 15 cm | | HA10 e = 15 (porteurs) + HA8 e = 20 (répartition) |

**Points structurels à vérifier en priorité :**
- **Semelles excentrées sur les limites mitoyennes** (X = 12 et Y = 8). Elles ne débordent pas chez le voisin, mais elles créent un moment d'excentrement. Les longrines L1 jouent le rôle de **longrines de redressement**. **À VÉRIFIER PAR LE BE.**
- **Sismicité.** Djibouti est en zone sismique (rift Afar). Un calcul selon l'EC8 ou le RPS applicable peut imposer des **poteaux de 25 × 25**, des zones critiques plus serrées et des voiles de contreventement. Le DQE est fondé sur des poteaux de 20 × 20.
- **Mitoyenneté.** L'appui ou l'adossement aux constructions voisines, et le joint de dilatation, sont à vérifier.

---

## 8. Plans produits (DXF)

1. Plan de masse et d'implantation (1/100).
2. Plan du RDC (1/50), avec les lignes de coupe A-A et B-B.
3. Plan du R+1 (1/50), avec les lignes de coupe A-A et B-B.
4. Plan des fondations : semelles S1 à S4, longrines L1, SF1 et tableau des semelles.
5. Plan de coffrage du plancher haut du RDC : poteaux, poutres Pt1/Pt2, sens des poutrelles, trémie du lanterneau.
6. Plan de coffrage du plancher terrasse : chevêtres Pc1/Pc2 et vide de la courette.
7. Coupe A-A (Y = 5,50) passant par l'escalier extérieur.
8. Coupe B-B (X = 5,00).
9. Façade principale.
10. Façade gauche, avec le profil de l'escalier.
11. Plan de toiture-terrasse non accessible : pentes de 1,5 %, 2 descentes EP DN100, acrotères et courette.
12. Tableau des menuiseries.
13. Détails types au 1/20 : semelle, poteau, poutre, acrotère et relevé d'étanchéité, escalier.

Contrôles effectués :
- Audit DXF (`doc.audit()`) : 0 erreur.
- Chaque planche a son cartouche : projet, titre, échelle, date, indice A, « Dessiné par : Ingénieur génie civil (IA) », « Vérifié par : ……… » et la mention avant-projet.

---

## 9. Quantités principales et estimation (DQE)

| Grandeur | Valeur |
|---|---|
| Surface bâtie (emprise) | 96,00 m² ; plancher brut 192,00 m² |
| Surfaces habitables nettes | RDC 84,17 m² ; R+1 80,43 m² hors courette (82,26 m² avec la courette) |
| Béton armé (fondations, poteaux, poutres, escalier, acrotères) | 37,61 m³ |
| Dallage BA sur hérisson (10 cm) | 81,40 m², soit environ 8,1 m³ |
| Planchers à corps creux 16+4 | 159,28 m² (80,40 + 78,88) |
| Maçonnerie d'agglos | 340,82 m² (20 cm : 196,39 ; 15 cm : 114,75 ; 10 cm : 29,68) |
| Carrelage des sols | 164,60 m² (= 84,17 + 82,26 − 1,83 de courette) |
| Étanchéité de la terrasse | 88,50 m² |

**Montants estimatifs, en DJF :**

| Lot | Montant HT |
|---|---|
| 00 Installation de chantier | 1 460 000 |
| 01 Terrassements | 602 555 |
| 02 Fondations | 2 326 110 |
| 03 Gros œuvre (béton armé) | 5 059 000 |
| 04 Maçonnerie | 1 981 164 |
| 05 Toiture-terrasse et étanchéité | 1 653 705 |
| 06 Enduits | 2 393 155 |
| 07 Revêtements sols et murs | 2 136 170 |
| 08 Menuiseries bois / alu / métal | 2 052 400 |
| 09 Plomberie sanitaire | 1 539 000 |
| 10 Électricité | 1 386 000 |
| 11 Peinture | 1 394 255 |
| 12 Divers et VRD | 1 643 940 |
| **Total HT** | **25 627 454** |
| TVA à 10 % (**À CONFIRMER**) | 2 562 745 |
| **Total TTC** | **28 190 199** |

- Ratio indicatif : environ 133 500 DJF HT par m² de plancher.
- Non compris : étude de sol (une provision figure au lot 00), honoraires, permis, raccordements définitifs, aléas. Une provision de 5 à 10 % pour aléas est conseillée.

---

## 10. Planning

- Démarrage supposé le **03/01/2027 (À CONFIRMER)**. La date est une cellule paramètre : toutes les dates se recalculent si elle change.
- Semaine de travail djiboutienne : vendredi chômé (WORKDAY.INTL, code « 0000100 »).
- Fin du gros œuvre au 17/04/2027 ; réception au **07/06/2027**.
- Durée : **134 jours ouvrés**, soit 156 jours calendaires (environ 5,1 mois). Les jours fériés ne sont pas déduits : prévoir une marge de 2 à 3 semaines.

**Rendements retenus** (modifiables dans l'onglet « Rendements ») :

| Ouvrage | Rendement par jour | Équipes |
|---|---|---|
| Terrassement | 15 m³ | 1 |
| Semelles | 2 m³ | 1 |
| Longrines | 1 m³ | 1 |
| Poteaux | 0,5 m³ | 1 |
| Planchers 16+4 | 8 m² | 1 |
| Maçonnerie | 9 m² par équipe | 2 |
| Enduits intérieurs | 15 m² | 3 |
| Enduits extérieurs | 12 m² | 2 |
| Carrelage | 10 m² | 2 |
| Faïence | 8 m² | 1 |
| Étanchéité | 20 m² | 1 |
| Peinture | 35 m² | 2 |
| Menuiseries | 4 unités | 1 |

---

## 11. Récapitulatif des hypothèses « À CONFIRMER »

1. **Sol :** contrainte admissible de 0,15 MPa et fondations superficielles à −1,20 m. À confirmer par une étude géotechnique G1/G2 (sondages, agressivité des sulfates et chlorures).
2. **Hauteurs :** HSP de 2,80 m et hauteur d'étage de 3,06 m (escalier de 19 contremarches).
3. **Niveau ±0,00 et cote NGF :** à fixer par le géomètre. Le TN est supposé à −0,20.
4. **Parcelle :** limites, voirie de desserte devant la façade principale et place disponible pour l'escalier sur la façade gauche (parcelle supposée de 15 × 10 m).
5. **Orientation (nord) :** non indiquée sur le croquis.
6. **Mitoyenneté :** côtés arrière et droit sans aucune ouverture ; murs mitoyens non enduits côté voisin (seul un enduit intérieur est compté). Accord du voisin à vérifier pour les semelles en limite.
7. **Distribution du RDC :** chambres 1 et 2 de 3 × 4 m, chambre 1 accessible par le salon, cloison à X = 4,50, WC/douche à l'angle avant gauche.
8. **Éclairage et ventilation du salon :** porte vitrée, lanterneau, courette et extracteur.
9. **Ventilation mécanique** de la SDB B (sur courette) et des cuisines ouvertes du R+1 (hottes).
10. **Épaisseurs des murs :** 20, 15 et 10 cm. **Menuiseries :** aluminium avec grilles de défense sur toutes les fenêtres.
11. **Équipements :**
    - 3 réservoirs PEHD de 1 000 L en terrasse avec surpresseur ;
    - 3 chauffe-eau ;
    - 3 compteurs électriques, un par logement ;
    - assainissement autonome : fosse septique de 8 m³ et puisard, à confirmer selon le raccordement possible au réseau.
12. **TVA :** 10 % (paramètre du récapitulatif), à confirmer selon le régime fiscal du maître d'ouvrage.
13. **Prix unitaires :** estimations du marché djiboutien (fin 2026), cellules jaunes à actualiser par consultation d'entreprises.
14. **Date de démarrage** du chantier : 03/01/2027.

---

## 12. Limites de l'étude

- L'étude part d'un croquis à main levée : les cotes non écrites ont été interprétées ou supposées.
- Aucun calcul de structure n'a été fait. Le prédimensionnement est sommaire : descente de charges simplifiée, sans séisme ni vent.
- Les ferraillages sont **indicatifs** et ne valent pas plans d'exécution. Aucune nomenclature d'aciers n'a été établie ; le DQE intègre un ratio d'acier dans les prix du béton armé.
- Les quantités sont d'avant-métré (tolérance d'environ ± 10 %). Elles sont à recaler sur les plans d'exécution.
- Les lots techniques (plomberie, électricité) sont estimés au forfait, par logement ou par point, sans schéma de réseau.

## 13. Vérifications à faire par le bureau d'études avant exécution

1. Étude de sol G2 AVP/PRO et choix définitif des fondations.
2. Descente de charges complète et calcul des poteaux, poutres et planchers (BAEL / EC2), avec plans d'armatures et nomenclatures.
3. Vérification sismique (EC8 ou réglementation applicable) : sections des poteaux (25 × 25 probable), chaînages, contreventement, joint avec les mitoyens.
4. Semelles excentrées en limite de propriété et longrines de redressement.
5. Escalier extérieur : paillasse, palier en porte-à-faux, poteaux PE, garde-corps (EN 1991 / NF P01-012).
6. Trémie du lanterneau, chevêtres de la courette, relevés d'étanchéité et évacuation des eaux pluviales de la courette.
7. Étanchéité de la terrasse : système, pentes de 1,5 % minimum, nombre et diamètre des descentes EP.
8. Ventilation et éclairage naturel des pièces sans façade (salon RDC, appartement B), conformité au règlement d'urbanisme et au permis de construire.
9. Réseaux : dimensionnement de la plomberie, de l'électricité (protection différentielle, terre) et de l'assainissement autonome.
10. Durabilité en milieu salin : classe d'exposition, enrobages, ciment résistant aux sulfates si l'étude de sol le demande.

*Fin de la note – avant-projet à valider par un ingénieur qualifié avant construction.*
