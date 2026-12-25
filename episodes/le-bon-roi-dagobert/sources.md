# Sources : Le bon roi Dagobert

Lues pendant la session du 25 décembre 2026 (pages web via l'agent de lecture ; fichiers GitHub via les extraits de la recherche de code).

## Domaine public
Chanson populaire anonyme de la fin du XVIIIe siècle (vers 1787), sur l'air de chasse « La fanfare du cerf ». Aucun auteur connu.
- https://en.wikipedia.org/wiki/Le_Bon_Roi_Dagobert_(song)
- https://frenchmoments.eu/le-bon-roi-dagobert/
- Publiée en 1886 dans « Chansons de France pour les petits Français » (J.-B. Weckerlin), Project Gutenberg n° 48878 : https://gutenberg.org/files/48878/48878-h/48878-h.htm

## Mélodie (6/8, croche = 1 temps de `episode.json`, levée d'une croche)
Notation en do (la vidéo est en sol, la tonalité de Weckerlin, puis en la pour le dernier couplet) :
`mi | mi4 ré8 ré4 do8 | do4. ré4. | mi8 fa mi ré do ré | do4. r8 do8 ré8 | mi4 mi8 mi fa sol | ré4 ré8 ré do ré | mi4 mi8 mi fa sol | ré4 ré8 ré4 mi8 | mi4 ré8 ré4 do8 | do4. ré4. | mi8 fa mi ré do ré | do (2,5 noires)`

1. Chansonnier veillette/chansons, fichier `chansons/le-bon-roi-dagobert/chanson.js` (6/8, levée 0,5) : couplet complet, note par note avec les durées.
2. Recueil de partitions kezhan/kezhan.github.io, fichier `partitions/outils/chansons/le_bon_roi_dagobert.py` (LilyPond, 6/8, levée d'une croche, « air de La fanfare du cerf ») : couplet complet.
   Les deux donnent les mêmes 48 notes, avec les mêmes hauteurs et les mêmes durées, mesure par mesure.
3. Weckerlin 1886 (Gutenberg n° 48878), relevé note par note dans le carnet VeeranuchLee/VeeranuchLee.github.io (`music-book/data/playalong-songs.js`, « tune as printed… transposed down 7 semitones ») :
   seules les 8 premières notes ont pu être lues (`mi8 | mi4 ré8 ré4 do8 | do4. ré4. | mi8`). Elles sont identiques, rythme compris. Le fichier MusicXML original n'a pas pu être ouvert.

Écartées :
- La transcription ABC de Bernard Loffet (Folk Tune Finder n° 141644, en 3/4) : corps non lisible pendant la session.
- Une liste de hauteurs sans rythme dans robjo82/soufflet (`server/songSeed.ts`, 24 notes en 2/4) : ce n'est pas une transcription de l'air (24 notes pour un couplet de 48 syllabes, aucune durée). Elle n'a pas servi.

## Paroles
Couplets retenus : la culotte à l'envers, la chasse dans la plaine d'Anvers, le départ en mer (couplets 1, 2 et 3 de frenchmoments ; 1, 10 et 17 de Wikipédia). Le premier est repris à la fin.
Texte identique sur frenchmoments.eu et sur le chansonnier veillette/chansons, et identique au mot près sur Wikipédia sauf « pour la mer » (Wikipédia) au lieu de « sur la mer » (les deux autres), retenu ici.
Les syllabes du karaoké sont placées une par une sur les 48 notes de chaque couplet (« cu-lot-te à » : « te à » sur une seule croche, comme dans les sources).

## Comptines écartées pendant la session
- Meunier, tu dors : deux transcriptions du même auteur (Michel Bellon, Folk Tune Finder 130012 et 142081), donc pas indépendantes.
- Fais dodo, Colas : aucune partition lisible trouvée.
- Gentil coquelicot : une seule transcription lisible, et le couplet « les hommes ne valent rien » ne convient pas aux petits.

## Musique
Instrumental entièrement synthétisé par `moteur/musique.py` à partir de `episode.json`. Accords, interlude et frappes de portes originaux.

## Univers
Un château de jouets sur une colline fleurie. Dagobert, petit roi lionceau très distrait, et Éloi, l'oie orfèvre du roi à lunettes et tablier de cuir.
Dans la chambre royale, la culotte est à l'envers (les poches et l'étoile du derrière sont devant) ; le roi tourne sur lui-même pour la remettre, et son reflet change dans le miroir.
Sur la plaine d'Anvers (moulins à vent, champs de tulipes), le roi a perdu sa couronne et Pompon le lapin court après lui pour la lui rendre, pendant qu'Éloi vole au-dessus d'eux.
Séquence inédite « La course des portes » : dans le grand couloir, les portes s'ouvrent une à une en rythme et les personnages surgissent ou courent d'une porte à l'autre, jusqu'à la grande apparition finale.
Au soleil couchant, le roi part en bateau, une vague fait peur à Éloi, puis le roi boit son chocolat et tout le monde crie « Le roi boit ! ».
Fête de la galette au château : la culotte repart à l'envers, Pompon porte la couronne de papier.
