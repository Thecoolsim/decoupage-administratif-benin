# Découpage administratif du Bénin

Une base de données ouverte et collaborative des départements, communes, arrondissements, quartiers de ville et villages du Bénin.

Trouver la liste à jour des quartiers d'une ville béninoise oblige aujourd'hui à recouper des sites de mairies, des PDF de l'INStaD, des répertoires privés et des articles de presse, qui se contredisent souvent. Ce dépôt rassemble ces listes dans des fichiers simples, chaque nom étant rattaché à sa source et à son niveau de vérification, pour que personne n'ait à refaire ce travail.

## État d'avancement

| Niveau | Saisi | Total national |
|---|---|---|
| Départements | 12 | 12 |
| Communes | 77 | 77 |
| Arrondissements | 546 | 546 |
| Quartiers de ville et villages | 5 243 | 5 290 selon la loi n° 2013-05 |

75 communes sont complètes. Deux restent partielles, Bopa et Houéyogbé, car une page manque dans le seul exemplaire publié de la loi (voir « Limites connues »). La commande `python scripts/valider.py --couverture` affiche le tableau détaillé, commune par commune.

## D'où viennent les données

- **67 communes** proviennent de la liste annexée à la **loi n° 2013-05** portant création, organisation, attributions et fonctionnement des unités administratives locales. C'est la liste officielle des villages et quartiers de ville, publiée par le Secrétariat général du Gouvernement (sgg.gouv.bj). Lorsqu'un nom figure aussi dans le **cahier des villages de l'INStaD** (RGPH-4, 2013) pour le même arrondissement, la ligne est marquée `deux_sources`. C'est le cas d'environ 1 900 noms ; les villages créés par la loi après le recensement n'y figurent pas.
- **10 communes** (Abomey, Abomey-Calavi, Bohicon, Cotonou, Djougou, Lokossa, Natitingou, Ouidah, Parakou et Porto-Novo) ont été saisies d'abord à partir des sites des mairies, du Ministère de la Décentralisation et de répertoires en ligne. Leurs arrondissements correspondent à ceux de l'INStaD ; leurs localités n'ont pas encore été recoupées avec la loi.

La loi n'est publiée que sous forme de PDF scanné. Les noms ont été lus par deux logiciels de reconnaissance de caractères (OCR) indépendants, puis comparés un à un. Chaque arrondissement a été contrôlé contre le nombre de villages annoncé par la loi, et chaque commune contre son total. Les cas où les deux lectures divergeaient ont été tranchés sur l'image de la page ou par l'INStaD. Un échantillon tiré au hasard a été relu sur les images sans erreur trouvée, mais une coquille reste possible : signalez-la avec le modèle « Signaler une erreur ».

## Contenu

```
data/
  departements.csv      les 12 départements
  communes.csv          les 77 communes et leur état de couverture
  arrondissements.csv   les arrondissements saisis
  localites.csv         les quartiers de ville et villages saisis
  sources.csv           les sources citées par les autres fichiers
  coordonnees_osm.csv   points OpenStreetMap des localités (licence ODbL, voir plus bas)
scripts/
  valider.py            contrôle la cohérence des données
  exporter.py           produit les exports JSON et CSV dans dist/
```

Les données de référence sont les fichiers CSV de `data/`. Ils sont encodés en UTF-8, séparés par des virgules, et s'ouvrent dans un tableur comme dans n'importe quel langage de programmation.

## Utiliser les données

**Directement** : téléchargez les fichiers de `data/`, ou lisez-les en ligne à l'adresse brute de GitHub (`https://raw.githubusercontent.com/Thecoolsim/decoupage-administratif-benin/main/data/localites.csv`).

**Exports prêts à l'emploi** : chaque release publie, et la commande `python scripts/exporter.py` génère en local :

- `dist/benin.json` : l'arborescence complète, du département à la localité ;
- `dist/localites_a_plat.csv` et `dist/localites_a_plat.json` : une ligne par localité, avec sa commune, son arrondissement et son département.

Les scripts n'utilisent que la bibliothèque standard de Python 3.9 ou plus, sans aucune dépendance à installer.

## Schéma des données

### Identifiants

Chaque ligne porte un identifiant stable, construit à partir des noms sans accents, en minuscules, avec des tirets :

| Niveau | Exemple |
|---|---|
| Département | `littoral` |
| Commune | `cotonou` |
| Arrondissement | `cotonou/12e-arrondissement` |
| Localité | `cotonou/12e-arrondissement/haie-vive-cocotiers` |

Un identifiant ne change pas quand on corrige l'orthographe d'un nom : il sert de clé pour les applications qui utilisent la base. Il ne change qu'en cas de redécoupage administratif.

### Colonnes de `localites.csv`

| Colonne | Contenu |
|---|---|
| `id` | identifiant stable (voir ci-dessus) |
| `nom` | nom de la localité, avec ses accents quand ils sont connus |
| `type` | `quartier_de_ville`, `village` ou `non_precise` |
| `arrondissement_id` | identifiant de l'arrondissement de rattachement |
| `accents` | `source` (accents repris de la source), `restitues` (source en majuscules ou sans accents, accents rétablis par un contributeur), `absents` (nom sans accents, à compléter) |
| `verification` | `deux_sources` (concordance entre deux sources), `source_unique`, `a_verifier` (doute signalé dans `notes`) |
| `source` | identifiant(s) de `sources.csv`, séparés par `;` |
| `latitude`, `longitude` | point représentatif en degrés décimaux (WGS 84), vide s'il n'est pas connu |
| `coord_source` | origine du point : `geonames:<identifiant>`, `wikidata:<identifiant>`, ou `releve:<pseudo>` pour un point relevé sur place par un contributeur |
| `notes` | doublon possible, autre orthographe, remarque utile |

Les autres fichiers suivent la même logique. Dans `arrondissements.csv`, la colonne `nb_localites_source` indique le nombre de localités annoncé par la source, et le script de validation vérifie que la saisie le respecte. Dans `communes.csv`, la colonne `couverture` vaut `complete`, `partielle` ou `a_faire`. Les colonnes `latitude`, `longitude` et `coord_source` figurent dans les quatre fichiers géographiques.

### Coordonnées GPS

| Fichier | Avec coordonnées |
|---|---|
| `departements.csv` | 12 sur 12 |
| `communes.csv` | 77 sur 77 |
| `arrondissements.csv` | 445 sur 546 |
| `localites.csv` | 457 sur 5 243 |
| `coordonnees_osm.csv` | 221 chefs-lieux d'arrondissement et 2 470 localités |

En combinant les fichiers, 520 arrondissements sur 546 et 2 603 localités sur 5 243 (50 %) ont au moins un point.

Chaque coordonnée est un **point**, pas un contour. Les points des fichiers principaux viennent de [GeoNames](https://www.geonames.org/) (CC BY 4.0) et, pour une douzaine d'arrondissements, de [Wikidata](https://www.wikidata.org/) (CC0). Pour un arrondissement, ce point peut être le centre de son territoire plutôt que son chef-lieu.

Une localité ne reçoit un point GeoNames que si GeoNames contient un lieu habité de même nom, dans le même département et à moins de 15 km de son arrondissement. GeoNames ne recense qu'une petite partie des villages béninois, d'où la faible couverture à ce niveau.

Tous les points ont été contrôlés avec les contours des communes publiés par l'OCHA ([COD-AB Bénin](https://data.humdata.org/dataset/cod-ab-ben)) : un point situé hors de sa commune, à environ 1 km près, a été écarté. Ces contours ont servi au contrôle et ne sont pas redistribués. Les points d'arrondissement ont en outre été comparés à leur village chef-lieu dans OpenStreetMap : 65 points GeoNames ou Wikidata situés à plus de 5 km de ce village ont été retirés (celui de Madjrè, par exemple, était à 8,5 km du village). Ces arrondissements gardent le point de leur chef-lieu dans `coordonnees_osm.csv`. Enfin, 29 points GeoNames de localités autour desquels aucun bâtiment n'apparaît à 500 m dans Google Open Buildings ont été retirés. Les points GeoNames restants n'ont pas pu être tous vérifiés de ces façons : à utiliser avec prudence.

#### Le fichier `coordonnees_osm.csv`

Ce fichier donne des points [OpenStreetMap](https://www.openstreetmap.org/), extraits de la copie [Geofabrik](https://download.geofabrik.de/africa/benin.html) du 19 décembre 2026, pour 2 470 localités et pour le village chef-lieu de 221 arrondissements.

| Colonne | Contenu |
|---|---|
| `id` | identifiant d'une localité (`localites.csv`) ou d'un arrondissement (`arrondissements.csv`) |
| `latitude`, `longitude` | point OpenStreetMap, en degrés décimaux |
| `osm_id` | objet OpenStreetMap, par exemple `node/3880399421` (consultable sur openstreetmap.org/node/3880399421) |
| `nom_osm` | nom du lieu dans OpenStreetMap |
| `appariement` | pour une localité : `nom_identique` (même nom, à l'accent et à la ponctuation près), `nom_proche` (variante d'orthographe, ou « X Centre » dans la loi pour « X » dans OpenStreetMap, 170 cas, à vérifier) ou `verifie` (contrôlé par un contributeur) ; pour un arrondissement : `chef_lieu` (point du village de même nom, ou « X Centre ») ou `verifie` |

L'appariement se fait en deux temps :
1. On retient d'abord les noms qui n'apparaissent qu'une fois dans la commune, ce qui donne notamment les villages chefs-lieux.
2. Quand plusieurs lieux portent le même nom dans une commune, on retient le plus proche du chef-lieu de l'arrondissement, ou à défaut d'un point d'arrondissement non contredit. Il doit être à moins de 10 km et nettement plus proche (d'au moins 1 km) que le suivant. Sinon, la localité est laissée sans point plutôt que de risquer une erreur.

Chaque lieu OpenStreetMap retenu se trouve dans la commune de la localité. Pour environ 350 localités, la base a aussi un point GeoNames : les deux points sont à 0,6 km l'un de l'autre en médiane, mais à plus de 3 km pour 37 d'entre elles.

Ce fichier est sous **licence ODbL**, distincte de celle du reste de la base (voir « Licences »). Il est tenu à part pour que les autres fichiers restent sous CC BY 4.0. Les quartiers de Cotonou et de Porto-Novo y sont presque absents, car l'extrait utilisé ne contient pas les quartiers d'OpenStreetMap.

### Villages à cartographier : `outils/zones_sans_nom.csv`

Ce fichier liste 1 550 zones bâties d'au moins 50 bâtiments sans aucun lieu nommé à environ 1 km, ni dans OpenStreetMap ni dans la base. Ce sont probablement des villages, hameaux ou campements absents d'OpenStreetMap. Il ne fait pas partie de la base : c'est une liste de travail pour les contributeurs.

| Colonne | Contenu |
|---|---|
| `commune_id` | commune où se trouve la zone |
| `departement` | département |
| `latitude`, `longitude` | centre de la zone (moyenne des bâtiments) |
| `batiments` | nombre de bâtiments détectés |
| `surface_ha` | surface approximative de la zone, en hectares |
| `lien_osm` | ouvre l'éditeur d'OpenStreetMap à cet endroit |

Méthode : les bâtiments de [Google Open Buildings](https://sites.research.google/open-buildings/) v3, au seuil de 85 % de précision, sont regroupés en zones par une grille d'environ 200 m. La commune est donnée par les contours de l'OCHA.

Si vous connaissez le nom d'une de ces zones, ajoutez-la dans OpenStreetMap comme lieu habité (`place=village` ou `place=hamlet`) avec son nom. Ne la nommez pas d'après Google Maps. Une zone n'est pas forcément un village officiel : ce peut être un hameau ou un campement rattaché à un village voisin.

Ce fichier est dérivé de Google Open Buildings, utilisé sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (© Google).

## Limites connues

- **Page 121 absente de la loi.** Le PDF publié par le SGG passe de la page 120 à la page 122. Il manque donc la liste de l'arrondissement de Yégodoé (Bopa, 12 villages d'après le total de la commune), celle de Dahé et le début de celle de Doutou (Houéyogbé). Ces arrondissements figurent dans la base, sans liste ou avec une liste incomplète.
- **Les accents manquent pour une partie des noms.** Les 563 noms marqués `absents` viennent de sources qui écrivent sans accents, dans les communes saisies avant la loi. La loi donne les accents de la plupart des autres noms. Les noms d'arrondissements tirés de la loi y sont écrits en capitales : quand un village homonyme donne la graphie accentuée, elle a été reprise ; sinon le nom est écrit sans accents.
- **Les totaux ne concordent pas toujours.** Cotonou compte 143 quartiers au RGPH-4 (2013), mais la Mairie en liste aujourd'hui 151 après redécoupage. Abomey-Calavi a 149 localités officielles, mais la liste saisie en contient 150, avec trois noms présents dans deux arrondissements.
- **Le 4e arrondissement de Cotonou** vient d'une source plus ancienne, car son tableau est vide sur le site de la Mairie.
- **Graphies différentes selon les sources.** La loi et l'INStaD n'écrivent pas toujours un nom de la même façon (Ouara et Wara, Tomboutou et Toumboutou, Pébié et Kpébié…). La base suit la loi, qui est le texte de référence.
- **Licence des sources.** GeoBJ, utilisé pour sept des dix premières communes, ne publie pas de conditions de réutilisation explicites. Le recoupement de ces communes avec la loi n° 2013-05, un texte officiel, renforcera la base sur ce point.
- **Coordonnées des villages.** La moitié des localités n'a encore aucun point : elles manquent dans GeoNames comme dans OpenStreetMap, ou y portent un nom trop différent pour être apparié automatiquement. Les relevés de terrain sont bienvenus, et un village ajouté dans OpenStreetMap pourra être repris dans `coordonnees_osm.csv` lors d'une mise à jour.
- **Site de l'INStaD.** Au moment de la saisie, le site instad.bj était en maintenance. Les liens de `sources.csv` pointent vers les copies archivées par la Wayback Machine. Le cahier du Couffo n'y est archivé que de façon incomplète et n'a pas pu être utilisé.

## Contribuer

Toute contribution est bienvenue : une commune entière, un arrondissement, un accent, une correction. Le guide [CONTRIBUTING.md](CONTRIBUTING.md) explique comment faire, y compris sans connaître Git. Pour signaler une erreur sans la corriger vous-même, ouvrez une issue avec le modèle « Signaler une erreur ».

## Licences

- Données (`data/` et exports) : [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENCE-DONNEES.md). Vous pouvez les réutiliser librement, y compris à des fins commerciales, en citant « Découpage administratif du Bénin, contributeurs ».
- Code (`scripts/`) : [licence MIT](LICENSE).
- Coordonnées des fichiers principaux : issues de GeoNames ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) et de Wikidata (CC0). Toute réutilisation doit aussi mentionner GeoNames.
- `outils/zones_sans_nom.csv` : dérivé de Google Open Buildings (© Google, CC BY 4.0).
- `data/coordonnees_osm.csv` : © contributeurs OpenStreetMap, sous [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Si vous le réutilisez, citez « © contributeurs OpenStreetMap ». Si vous publiez une base qui en dérive, publiez-la aussi sous ODbL. Les exports de `dist/` ne contiennent pas ces points et restent sous CC BY 4.0.

GitHub propose un bouton « Cite this repository » à partir du fichier [CITATION.cff](CITATION.cff).

## Crédits

Projet lancé par Simon Adjatan en décembre 2026. Les noms proviennent des sources listées dans `data/sources.csv` : la loi n° 2013-05 et sa liste annexée, les cahiers des villages et quartiers de ville de l'INStaD (RGPH-4), la Mairie de Cotonou, le Ministère de la Décentralisation, GeoBJ, ToutBénin et Abomey-Calavi.com.
