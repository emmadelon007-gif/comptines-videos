# Sources : En passant par la Lorraine

Lues pendant la session du 18 décembre 2026 (pages web via l'agent de lecture ; partitions ABC via les extraits de la recherche de code GitHub, qui reproduisent les fiches Folk Tune Finder).

## Domaine public
Ronde anonyme, paroles attestées dans des recueils du XVIe siècle, remise en circulation dans les écoles à partir de 1885.
- https://eduscol.education.gouv.fr/chansonsquifontlhistoire/En-passant-par-la-Lorraine.html
- https://www.klingendebruecke.de/wp-content/uploads/2024/02/0090_Enpassantpar_1_fra.pdf (« Vieille ronde (XVIe siècle) »)

## Mélodie (en do, 6/8, croche = 1 temps de `episode.json`, levée de 3 croches)
- Vers 1 et 2 : `C2C | G2G G2G | A2F G2G | A2A G…`
- Vers 3 et refrain : `G2G | c2G G2F | E2D E2E | E2G G2F | E2D C2E | G… | A2F D2B, | C…`

Trois transcriptions de trois auteurs différents, en ABC :
1. Michel Bellon (2006), en do, Folk Tune Finder n° 129930 : couplet complet.
   `z3 C2C |: G2G G2G | A2F G2G |1 A2A G3- | G2z C2C :|2 A2A G3- | G2z G2G | c2G G2F | E2D E2E | E2G G2F | E2D C2E | G3- G2z | A2F D2B, | C2z`
2. Anamnèse, d'après « Le livre des chansons » d'Henri Davenson (n° 49), en fa, Folk Tune Finder n° 119529 : couplet complet.
   `F2 F | c2 c c2 c | d2 B c2 c | d2 d c3-|c zz | c2 c | f2 c c2 B | A2 G A2 A | A2 c c2 B | A2 G F2 A | c3-c zz | d2 B G2 E | F6-|F zz`
3. Frank Nordberg (musicaviva.com), en ré : https://new.folktunefinder.com/tunes/156241 : premier vers seulement.
   `D2D | A2A A2A | B2G A2A | B2B A3- | A2z`

Après transposition, 1 et 2 ont les mêmes hauteurs et les mêmes attaques sur les 37 notes du couplet (13 + 24), et 3 confirme le premier vers.
Seule différence : la tenue de la dernière note avant les silences (5 croches chez Bellon et Nordberg, 4 chez Davenson ; note finale plus longue chez Davenson). La vidéo suit Bellon et Nordberg. Les sources 1 et 3 sont donc identiques aussi sur cette tenue.

## Paroles
Couplets retenus : 1, 3, 5, 7 et 8 de la chanson en chaîne. Chaque vers est présent, dans l'ordre, une seule fois comme vers nouveau.
Les redites des couplets 2, 4 et 6 sont omises pour la durée. Texte identique sur :
- https://frenchmoments.eu/en-passant-par-la-lorraine/
- https://cypresschoral.com/?p=65815
- https://www.klingendebruecke.de/wp-content/uploads/2024/02/0090_Enpassantpar_1_fra.pdf
- https://www.bethsnotesplus.com/?p=110789 (jusqu'au « bouquet de marjolaine »)

## Comptines écartées pendant la session
- Nous n'irons plus au bois et La mère Michel : partitions divergentes.
- Dans la forêt lointaine : refrains divergents.
- Dame Tartine : deux transcriptions identiques mais peut-être dépendantes l'une de l'autre ; partition de Weckerlin non accessible.

## Musique
Instrumental entièrement synthétisé par `moteur/musique.py` à partir de `episode.json`. Accords, tonalités (fa puis sol) et interlude de la danse des sabots originaux.
`moteur/musique.py` accepte désormais un champ facultatif `frappes` par section (claquements de bois `[temps, hauteur Hz, volume]`), utilisé pour les pas de sabots ; sans ce champ, rien ne change.

## Univers
Route de Lorraine bordée de mirabelliers, ligne bleue des Vosges, cigogne. Margot, petite ânesse en sabots jaunes, rencontre trois coqs capitaines qui la traitent de vilaine devant la porte de la ville.
Le prince Mirabel, un faon, arrive en carrosse-mirabelle et lui offre un bouquet de marjolaine. Séquence inédite « La danse des sabots » : des paires de sabots de toutes les couleurs claquent en rythme sur une scène de théâtre,
puis volent en ronde autour de Margot. Elle plante le bouquet, les capitaines viennent l'arroser pour se faire pardonner, la plaine entière fleurit et Margot est couronnée de fleurs.
