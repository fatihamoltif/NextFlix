# Mini-SGBD — version Python

Package `bd`, Python 3.9+, aucune dépendance externe.

## Exécution

Depuis ce dossier :

```
python -m bd.main1
```

Le programme exécute les tests de chaque étape. Les fichiers de tables sont créés dans `donnees/`.

## Fichiers

| Fichier | Rôle |
|---|---|
| `bd/operateur.py` | Interface commune `open()` / `next()` / `close()` |
| `bd/tuple.py` | Tuple (liste d'entiers `att`) |
| `bd/table_memoire.py` | Table stockée en mémoire |
| `bd/full_scan_table_memoire.py` | Parcours d'une table mémoire |
| `bd/filtre_egalite.py` | Sélection `ATTi = valeur` |
| `bd/projection.py` | Étape 1 : projection (garde l'ordre demandé et les doublons) |
| `bd/jointure_double_boucle.py` | Étape 2 : jointure par boucles imbriquées |
| `bd/table_disque.py` | Étape 3 : table stockée dans un fichier binaire |
| `bd/full_scan_disque.py` | Étapes 3 et 4 : parcours séquentiel par blocs avec compteurs |
| `bd/index_hachage.py` | Étape 5 : index par hachage en mémoire |
| `bd/jointure_index.py` | Étape 6 : jointure utilisant l'index de la table interne |
| `bd/jointure_tri_fusion.py` | Étape 6 bis : jointure par tri-fusion |
| `bd/optimiseur.py` | Étape 7 : remplacement des jointures par des jointures indexées |
| `bd/main1.py` | Exemples et tests |

## Étape 2 — Jointure par double boucle

Le tuple résultat contient les attributs gauches puis les attributs droits. La source droite est fermée puis rouverte pour chaque tuple gauche (pas de `rewind()`). Pour Ng et Nd tuples, le coût est de l'ordre de Ng × Nd comparaisons, et la table droite est relue Ng fois.

Cas testés : clés répétées, aucune correspondance, table gauche vide, table droite vide.

## Étape 3 — Format de fichier et TableDisque

- Tous les tuples ont le même nombre d'attributs A, donné en paramètre à la création de `TableDisque`.
- Chaque attribut est un entier signé écrit en binaire sur 4 octets, little-endian (`struct`, format `<Ai`).
- Les tuples sont écrits les uns à la suite des autres, sans en-tête.
- Un tuple occupe 4A octets, le tuple numéro i commence à l'offset `i × A × 4`.
- Le nombre de tuples est déduit de la taille du fichier : `taille / (4A)`.

`TableDisque` gère la création du fichier, l'écriture des tuples, les métadonnées (nombre d'attributs, taille d'un tuple), le décodage et la lecture d'un tuple à une position donnée.

`FullScanDisque` implémente `Operateur` : `open()` ouvre le fichier, `next()` renvoie le tuple suivant, `close()` ferme le fichier. Un filtre ou une projection le consomme sans connaître le format du fichier. Les tests vérifient un fichier vide, un fichier d'un tuple, un fichier de plusieurs tuples, l'égalité tuples écrits / relus et un second parcours après réouverture.

## Étape 4 — Lecture par blocs

`FullScanDisque(table, taille_bloc)` charge `taille_bloc` tuples à la fois dans un tampon, puis les renvoie au fil des appels à `next()`. Le dernier bloc peut être incomplet.

Compteurs (remis à zéro à chaque `open()`) :
- `nb_next` : appels à `next()`, y compris le dernier qui renvoie `None` ;
- `nb_tuples_decodes` : tuples reconstruits à partir des octets du fichier ;
- `nb_blocs` : chargements effectifs du tampon depuis le fichier (une lecture qui ne renvoie rien n'est pas comptée).

Résultats pour une table de 10 000 tuples de 4 attributs (les temps varient d'une exécution à l'autre) :

| Tuples par bloc | Appels next | Tuples décodés | Blocs chargés | Temps (ms) |
|---:|---:|---:|---:|---:|
| 1 | 10 001 | 10 000 | 10 000 | 44.39 |
| 10 | 10 001 | 10 000 | 1 000 | 8.20 |
| 100 | 10 001 | 10 000 | 100 | 15.07 |
| 500 | 10 001 | 10 000 | 20 | 16.55 |

Le nombre de tuples décodés ne change pas, le nombre de blocs suit `⌈Nb_tuples / T_bloc⌉`. Plus les blocs sont grands, moins il y a d'appels de lecture au fichier, ce qui réduit fortement le temps entre 1 et 10 tuples par bloc. Au-delà, le temps se stabilise : le coût principal devient le décodage des tuples, identique dans tous les cas. Le compteur mesure les chargements faits par l'opérateur, pas les accès physiques au disque (cache du système).

## Étape 5 — Index par hachage

`IndexHachage(table, attribut)` est un dictionnaire `valeur -> liste de positions`. La position est le numéro du tuple dans le fichier (l'offset s'obtient par `position × 4A`). `construire()` parcourt une fois la table avec un `FullScanDisque`, `rechercher(valeur)` renvoie la liste des positions, vide si la valeur est absente.

## Étape 6 — Jointure indexée

`JointureIndex(op_externe, index, colonne_externe)` parcourt la relation externe. Pour chaque tuple externe, elle cherche sa clé dans l'index de la relation interne, relit directement les tuples aux positions trouvées (`seek` à l'offset) et produit les tuples concaténés. Le parcours complet de la relation interne est remplacé par une recherche dans l'index et la lecture des seuls tuples correspondants.

Comparaison sur deux tables de 1 000 tuples (clés entre 0 et 999) :

| Stratégie | Travail | Temps (ms) |
|---|---|---:|
| Double boucle | 1 000 000 comparaisons | ~1000 |
| Jointure indexée | 1 010 tuples internes lus | ~1.5 + 0.8 de construction de l'index |

La double boucle coûte Ng × Nd. La jointure indexée coûte la construction de l'index (un parcours de la table interne) plus Ng recherches et la lecture des tuples correspondants. Elle n'est pas toujours plus rapide : si la clé est peu sélective (beaucoup de correspondances), on relit beaucoup de tuples un par un, et si la jointure n'est faite qu'une fois sur une petite table, construire l'index peut coûter plus que ce qu'il fait gagner.

## Étape 6 bis — Jointure par tri-fusion

Pour joindre R(A, B) et S(C, D) sur R.B = S.C, `JointureTriFusion` procède en deux phases :

1. Tri : à `open()`, les deux sources sont lues entièrement et triées sur leur attribut de jointure.
2. Fusion : on avance dans les deux listes triées en même temps. Tant que la clé de droite est plus petite que la clé de gauche, on avance à droite. Quand les clés sont égales, on prend le groupe des tuples droits ayant cette clé et on le combine avec le tuple gauche. Le pointeur droit ne recule jamais au-delà du début du groupe, ce qui gère les clés répétées des deux côtés.

Un index n'est pas indispensable : il suffit que les deux relations soient triées, ce qu'on obtient en les triant avant la fusion (ici en mémoire, sur disque on utiliserait un tri externe).

Coûts, pour N et M tuples :
- sans index : tri en N log N + M log M, puis fusion en N + M (plus le nombre de tuples produits) ;
- avec un index ordonné (B+) sur les attributs de jointure : les tuples peuvent être lus déjà triés, il ne reste que la fusion en N + M. Un index par hachage n'aide pas car il ne conserve pas l'ordre des clés.

Sur deux tables de 1 000 tuples, la tri-fusion prend environ 10 ms, contre environ 1 000 ms pour la double boucle, avec les mêmes résultats.

## Étape 7 — Optimiseur

`Optimiseur(index)` reçoit la liste des index disponibles. `optimiser(plan)` parcourt l'arbre d'opérateurs récursivement (filtres, projections, jointures). Pour chaque jointure (double boucle ou tri-fusion), si la source droite est un `FullScanDisque` dont la table possède un index sur l'attribut de jointure, la jointure est remplacée par une `JointureIndex` qui garde la source gauche comme relation externe. Le format du résultat (attributs gauches puis droits) ne change pas, donc les opérateurs au-dessus fonctionnent toujours. Le nouvel arbre est renvoyé et le nombre de remplacements est compté.

Limite : seule la table droite est examinée. Utiliser un index sur la table gauche demanderait d'inverser la jointure puis de réordonner les attributs du résultat.

Le test du main vérifie que le plan optimisé donne le même résultat que le plan initial, et qu'une jointure sans index utilisable n'est pas modifiée.
