# Sources : Mon beau sapin

Pages et textes lus pendant la session du 15 décembre 2026 (pages web via l'agent de lecture ; partitions en texte via les extraits de la recherche de code GitHub).

## Domaine public
- Mélodie populaire allemande (« O Tannenbaum »), attestée dès le XVIe siècle, texte allemand d'Ernst Anschütz (1824).
- Paroles françaises publiées en 1856 par Laurent Delcasso (1797-1887), mort depuis plus de 70 ans.
  - https://www.napoleon.org/magazine/plaisirs-napoleoniens/mon-beau-sapin
- Ce n'est donc pas une comptine d'origine française : la carte de fin dit « Chanson traditionnelle · Arrangement original » et la description donne l'origine exacte.

## Mélodie (notes et rythme, vers par vers)
Référence en do majeur, 3/4, noire = 1 temps (« , » = octave grave), levée d'un temps :
- A : `sol, | do(¾) do(¼) do ré | mi(¾) mi(¼) mi(1½) mi(½) | ré(½) mi(½) fa si, | ré do` (vers 1 et 2)
- B : `sol(½) | sol(½) mi(½) la(1½) sol(½) | sol(½) fa(½) fa(1½) fa(½)` (vers 3) ` | fa(½) ré(½) sol(1½) fa(½) | fa(½) mi(½) mi` (vers 4)
- A repris (vers 5 et 6).

Deux transcriptions de sources distinctes, identiques note pour note et en rythme sur les 12 mesures, après transposition :
1. ABC en sol, 3/4, L:1/8, Thornton Rose (2001) / John Chambers, Folk Tune Finder n° 179402 :
   `G>G G2 A2 | B>B B3 B | AB c2 F2 | A2 G2 zd | dB e3 d | dc c3 c | cA d3 c | cB B2 D2 | G>G G2 A2 | B>B B3 B | AB c2 F2 | A2 G2`.
   Le même air figure sous le titre français « Mon Beau Sapin » dans l'ABC n° 31540 de la même famille de recueils (irishbanjocentral) : probablement la même transcription, donc non compté comme source indépendante.
2. Chansonnier français « chansons » (veillette), fiche « mon-beau-sapin », en do, avec paroles françaises alignées syllabe par syllabe.
Le début (levée, croche pointée-double, noire, noire) est aussi confirmé par la partition LilyPond de bbloomf/christmas-carols (`g8. g16 g4 a`).
Écarts rencontrés : Folk Tune Finder n° 69124 (« O TANNENBAUM », Allemagne) est un autre air ; un arrangement de jeu vidéo allonge la 3e note de la mesure 1. Ni l'un ni l'autre n'est une source de la chanson française.

## Comptines écartées pendant la session
- À la claire fontaine : les partitions divergent sur la dernière note du premier vers (ABC Wikifonia et apprendrelaflute.com : tonique ; Wikipédia et tablatures d'harmonica : 2e degré).
- Il était un petit navire : rythmes différents entre Wikipédia et les ABC. Fais dodo, Colas : une seule source rythmée lisible.

## Paroles (trois couplets)
Vérifiées vers par vers, texte identique sur :
- https://www.napoleon.org/magazine/plaisirs-napoleoniens/mon-beau-sapin
- https://www.celticscores.com/sheet-music/636_O_Tannenbaum
Variante non retenue au couplet 2 (lexilogos.com, frenchlearner.com) : « comme il est doux / De te voir briller parmi nous ».

## Musique
Instrumental entièrement synthétisé par `moteur/musique.py` à partir de `episode.json`. Aucun enregistrement ni arrangement existant.

## Univers
L'hiver dans la montagne. Pico, le petit sapin, secoue sa neige ; autour de lui les arbres perdent leurs dernières feuilles, lui garde sa parure.
Noisette l'écureuil (écharpe verte), Barnabé l'ourson (bonnet bleu) et Plume le rouge-gorge l'emmènent dans son pot. Séquence inédite « Tous en luge ! » :
descente de la montagne avec trois sauts sur des bosses de neige. Au chalet, on décore Pico au fil des paroles (guirlandes, boules, bonbons, joujoux, étoile apportée
par Plume, lumières). Fin : Pico est replanté tout en haut de la montagne, sous une aurore boréale.
