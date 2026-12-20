# Contribuer

Merci de votre aide. Ce guide explique comment ajouter ou corriger des données, avec ou sans connaissance de Git.

## Les trois règles

1. **Chaque nom a une source.** Indiquez où vous l'avez trouvé : site d'une mairie, cahier des villages de l'INStaD, arrêté, document officiel. Une connaissance personnelle du terrain est précieuse, mais elle se signale dans une issue plutôt que directement dans les données, pour qu'un autre contributeur puisse la confirmer.
2. **On ne devine pas.** Si une source écrit un nom sans accents, saisissez-le sans accents et marquez-le `absents`. N'ajoutez les accents que si une autre source les donne, ou si vous êtes sûr de l'orthographe locale (marquez alors `restitues`).
3. **On signale les doutes.** Un nom présent dans deux arrondissements, un total qui ne correspond pas, une orthographe incertaine : marquez la ligne `a_verifier` et expliquez le problème dans `notes`.

## Contribuer sans Git

- **Pour signaler une erreur** : ouvrez une issue avec le modèle « Signaler une erreur ».
- **Pour proposer une commune entière** : ouvrez une issue avec le modèle « Proposer une commune », collez-y la liste et indiquez la source. Un mainteneur se chargera de la saisie.
- **Pour corriger une ligne** : ouvrez le fichier CSV sur GitHub, cliquez sur l'icône crayon, modifiez la ligne et proposez la modification. GitHub crée la demande de fusion (pull request) pour vous.

## Contribuer avec Git

1. Faites un fork du dépôt et créez une branche, par exemple `ajout-commune-savalou`.
2. Modifiez les fichiers de `data/` (voir ci-dessous).
3. Lancez `python scripts/valider.py` et corrigez les erreurs signalées.
4. Ouvrez une pull request en indiquant vos sources.

La validation automatique se relance sur chaque pull request. Une pull request ne peut pas être fusionnée tant qu'elle signale des erreurs. Les avertissements, eux, sont à examiner mais ne bloquent pas.

## Ajouter une commune

Les 77 communes ont désormais leurs arrondissements. L'exemple ci-dessous, avec la commune de Savalou, montre le format à suivre pour une nouvelle source ou un redécoupage : l'URL, le nombre de localités et la localité sont des valeurs d'exemple, à remplacer par celles de votre source.

**1. Déclarez la source** dans `data/sources.csv`, si elle n'y figure pas déjà :

```
instad-rgph4-collines,"INStaD, Cahier des villages et quartiers de ville du département des Collines (RGPH-4)",https://instad.bj/...,2027-01-15
```

**2. Ajoutez les arrondissements** dans `data/arrondissements.csv`, avec le nombre de localités annoncé par la source :

```
savalou/doume,Doumè,savalou,8,instad-rgph4-collines,7.9282,1.9765,releve:pseudo,
```

**3. Ajoutez les localités** dans `data/localites.csv`, une par ligne :

```
savalou/doume/doume,Doumè,village,savalou/doume,source,source_unique,instad-rgph4-collines,,,,
```

**4. Mettez à jour la commune** dans `data/communes.csv` : renseignez `nb_arrondissements`, `nb_localites_officiel` si la source le donne, et passez `couverture` à `complete` (ou `partielle` si vous n'avez saisi qu'une partie des arrondissements).

## Construire un identifiant

Prenez le nom, retirez les accents, mettez-le en minuscules et remplacez tout ce qui n'est ni lettre ni chiffre par un tiret, sans tiret au début ni à la fin. Quelques exemples :

| Nom | Identifiant |
|---|---|
| Sèmè-Kpodji | `seme-kpodji` |
| N'Dali | `n-dali` |
| Agla Les Pylônes | `agla-les-pylones` |
| 1er arrondissement | `1er-arrondissement` |

Une fois créé, un identifiant ne change plus, même si l'on corrige l'orthographe du nom. Si deux localités d'un même arrondissement donnent le même identifiant, ajoutez un suffixe (`-2`) et expliquez la situation dans `notes`.

## Format des fichiers

- Encodage UTF-8 sans BOM, fins de ligne Unix (LF). Un tableur comme LibreOffice Calc propose ces options à l'enregistrement en CSV.
- Séparateur : la virgule. Une valeur qui contient une virgule se met entre guillemets.
- Pas d'espace au début ou à la fin des valeurs, ni d'espace double.
- Coordonnées : `latitude` puis `longitude`, en degrés décimaux avec un point (par exemple `6.36536,2.41833`), et `coord_source` pour dire d'où vient le point. Les trois colonnes se remplissent ensemble ou restent vides. N'ajoutez pas dans ces colonnes de coordonnées copiées depuis OpenStreetMap ou Google Maps : leurs licences ne sont pas compatibles avec celle de la base. Les points OpenStreetMap ont leur propre fichier, `data/coordonnees_osm.csv`, sous licence ODbL. Ce fichier contient des localités et des chefs-lieux d'arrondissement (colonne `id`). Si vous avez vérifié l'une de ses lignes, sur le terrain ou sur openstreetmap.org, passez sa colonne `appariement` à `verifie`. Pour une localité qui manque, ajoutez-la d'abord dans OpenStreetMap si elle n'y est pas, puis ajoutez la ligne avec son `osm_id`. La liste `outils/zones_sans_nom.csv` indique les zones bâties encore sans nom dans OpenStreetMap : c'est un bon point de départ si vous connaissez une région. Google Maps ne doit être utilisé nulle part : ses conditions interdisent d'en extraire les données. Un relevé GPS fait sur place convient : indiquez alors `coord_source` sous la forme `releve:<votre-pseudo>`.
- Une ligne par localité, dans l'ordre de votre choix (l'ordre alphabétique par arrondissement facilite la relecture).

## Sources recommandées

Par ordre de préférence :

1. La **loi n° 2013-05** et sa liste annexée des villages et quartiers de ville (sgg.gouv.bj), ainsi que les textes qui la modifieraient : c'est la liste légale, déjà utilisée pour 67 communes.
2. Les **cahiers des villages et quartiers de ville de l'INStaD** (RGPH-3 de 2002 et RGPH-4 de 2013) : la référence statistique, antérieure aux villages créés par la loi de 2013.
3. Les **sites des mairies** et du **Ministère de la Décentralisation** (decentralisation.gouv.bj), utiles pour les redécoupages récents.
4. Les répertoires en ligne (GeoBJ, ToutBénin, etc.), à recouper si possible avec une source des catégories précédentes.

Contributions particulièrement utiles aujourd'hui : retrouver la page 121 de la loi (Yégodoé, Dahé et Doutou), recouper les dix premières communes avec la loi, et rétablir les accents des noms marqués `absents`.

## Code de conduite

Restez courtois, citez vos sources, et partez du principe que les autres contributeurs sont de bonne foi. Les noms de lieux ont parfois une portée historique ou communautaire : en cas de désaccord sur une orthographe, documentez les variantes dans `notes` plutôt que d'en imposer une.
