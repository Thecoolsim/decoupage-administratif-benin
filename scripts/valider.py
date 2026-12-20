#!/usr/bin/env python3
"""Valide la cohérence des fichiers CSV du dossier data/.

Usage : python scripts/valider.py [--couverture]

Sort avec le code 1 s'il y a au moins une erreur. Les avertissements
signalent des écarts à examiner sans bloquer une contribution.
N'utilise que la bibliothèque standard de Python (3.9 ou plus).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

SCHEMAS = {
    "departements.csv": ["id", "nom", "code_iso", "latitude", "longitude", "coord_source"],
    "communes.csv": ["id", "nom", "departement_id", "nb_arrondissements",
                     "nb_localites_officiel", "couverture", "latitude", "longitude", "coord_source", "notes"],
    "arrondissements.csv": ["id", "nom", "commune_id", "nb_localites_source", "source",
                            "latitude", "longitude", "coord_source", "notes"],
    "localites.csv": ["id", "nom", "type", "arrondissement_id", "accents", "verification",
                      "source", "latitude", "longitude", "coord_source", "notes"],
    "sources.csv": ["id", "titre", "url", "consulte_le"],
}

VALEURS = {
    ("communes.csv", "couverture"): {"complete", "partielle", "a_faire"},
    ("localites.csv", "type"): {"quartier_de_ville", "village", "non_precise"},
    ("localites.csv", "accents"): {"source", "restitues", "absents"},
    ("localites.csv", "verification"): {"deux_sources", "source_unique", "a_verifier"},
}

SEGMENT = r"[a-z0-9]+(?:-[a-z0-9]+)*"
MOTIF_ID = {
    "departements.csv": re.compile(rf"^{SEGMENT}$"),
    "communes.csv": re.compile(rf"^{SEGMENT}$"),
    "arrondissements.csv": re.compile(rf"^{SEGMENT}/{SEGMENT}$"),
    "localites.csv": re.compile(rf"^{SEGMENT}/{SEGMENT}/{SEGMENT}$"),
    "sources.csv": re.compile(rf"^{SEGMENT}$"),
}

erreurs, avertissements = [], []


def erreur(fichier, ligne, message):
    erreurs.append(f"ERREUR  {fichier}:{ligne}  {message}")


def avertir(fichier, ligne, message):
    avertissements.append(f"ATTENTION  {fichier}:{ligne}  {message}")


def lire(nom):
    chemin = DATA / nom
    if not chemin.exists():
        erreur(nom, 0, "fichier absent")
        return []
    with open(chemin, newline="", encoding="utf-8") as f:
        contenu = f.read()
    if contenu.startswith("\ufeff"):
        erreur(nom, 1, "le fichier commence par un BOM ; enregistrez-le en UTF-8 sans BOM")
        contenu = contenu.lstrip("\ufeff")
    if "\r" in contenu:
        erreur(nom, 0, "fins de ligne Windows (CRLF) ; utilisez des fins de ligne Unix (LF)")
    lecteur = csv.DictReader(contenu.splitlines())
    if lecteur.fieldnames != SCHEMAS[nom]:
        erreur(nom, 1, f"en-têtes attendus : {','.join(SCHEMAS[nom])}")
        return []
    lignes = []
    for num, ligne in enumerate(lecteur, start=2):
        if None in ligne or any(v is None for v in ligne.values()):
            erreur(nom, num, "nombre de colonnes incorrect")
            continue
        for col, val in ligne.items():
            if val != val.strip():
                erreur(nom, num, f"espaces en début ou fin de valeur dans « {col} »")
            if "  " in val:
                erreur(nom, num, f"espaces doubles dans « {col} »")
        if not ligne["id"]:
            erreur(nom, num, "identifiant vide")
        elif not MOTIF_ID[nom].match(ligne["id"]):
            erreur(nom, num, f"identifiant mal formé : {ligne['id']}")
        if "nom" in ligne and not ligne["nom"]:
            erreur(nom, num, "nom vide")
        if "latitude" in ligne:
            verifier_coordonnees(nom, num, ligne)
        for (fich, col), permises in VALEURS.items():
            if fich == nom and ligne[col] not in permises:
                erreur(nom, num, f"valeur « {ligne[col]} » non permise dans « {col} » ({', '.join(sorted(permises))})")
        lignes.append((num, ligne))
    compte = Counter(l["id"] for _, l in lignes)
    for num, l in lignes:
        if compte[l["id"]] > 1:
            erreur(nom, num, f"identifiant en double : {l['id']}")
    return lignes


# Emprise approximative du Bénin, avec une marge
LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = 6.0, 12.5, 0.6, 3.9
MOTIF_COORD_SOURCE = re.compile(r"^(geonames:\d+|wikidata:Q\d+|[a-z0-9-]+:.+)$")


def verifier_coordonnees(nom, num, ligne):
    lat, lon, src = ligne["latitude"], ligne["longitude"], ligne["coord_source"]
    if not (lat or lon or src):
        return
    if not (lat and lon and src):
        erreur(nom, num, "« latitude », « longitude » et « coord_source » se remplissent ensemble")
        return
    try:
        la, lo = float(lat), float(lon)
    except ValueError:
        erreur(nom, num, "coordonnées non numériques (point décimal attendu, par exemple 6.36536)")
        return
    if not (LAT_MIN <= la <= LAT_MAX and LON_MIN <= lo <= LON_MAX):
        erreur(nom, num, f"coordonnées hors du Bénin : {lat}, {lon} (latitude puis longitude)")
    if not MOTIF_COORD_SOURCE.match(src):
        erreur(nom, num, "« coord_source » attendu sous la forme geonames:123 ou wikidata:Q123")


def entier(val):
    return int(val) if val.strip().isdigit() else None


def slug(texte):
    """Identifiant attendu pour un nom : sans accents, minuscules, tirets (voir CONTRIBUTING.md)."""
    t = unicodedata.normalize("NFKD", texte)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


ENTETE_OSM = ["id", "latitude", "longitude", "osm_id", "nom_osm", "appariement"]


def valider_osm(ids_loc, ids_arr):
    """Fichier séparé, sous licence ODbL : points OpenStreetMap des localités et des chefs-lieux d'arrondissement."""
    nom = "coordonnees_osm.csv"
    chemin = DATA / nom
    if not chemin.exists():
        return
    with open(chemin, newline="", encoding="utf-8") as f:
        contenu = f.read()
    if "\r" in contenu:
        erreur(nom, 0, "fins de ligne Windows (CRLF) ; utilisez des fins de ligne Unix (LF)")
    lecteur = csv.DictReader(contenu.splitlines())
    if lecteur.fieldnames != ENTETE_OSM:
        erreur(nom, 1, f"en-têtes attendus : {','.join(ENTETE_OSM)}")
        return
    vus = set()
    for num, l in enumerate(lecteur, start=2):
        if None in l or any(v is None for v in l.values()):
            erreur(nom, num, "nombre de colonnes incorrect")
            continue
        if l["id"] not in ids_loc and l["id"] not in ids_arr:
            erreur(nom, num, f"identifiant inconnu : {l['id']}")
        if l["id"] in vus:
            erreur(nom, num, f"identifiant en double : {l['id']}")
        vus.add(l["id"])
        if l["id"] in ids_arr and l["appariement"] not in ("chef_lieu", "verifie"):
            erreur(nom, num, "une ligne d'arrondissement vaut « chef_lieu » ou « verifie »")
        if l["id"] in ids_loc and l["appariement"] == "chef_lieu":
            erreur(nom, num, "« chef_lieu » est réservé aux lignes d'arrondissement")
        try:
            la, lo = float(l["latitude"]), float(l["longitude"])
            if not (LAT_MIN <= la <= LAT_MAX and LON_MIN <= lo <= LON_MAX):
                erreur(nom, num, f"coordonnées hors du Bénin : {l['latitude']}, {l['longitude']}")
        except ValueError:
            erreur(nom, num, "coordonnées non numériques")
        if not re.match(r"^(node|way|relation)/\d+$", l["osm_id"]):
            erreur(nom, num, "« osm_id » attendu sous la forme node/123, way/123 ou relation/123")
        if l["appariement"] not in ("nom_identique", "nom_proche", "verifie", "chef_lieu"):
            erreur(nom, num, "« appariement » vaut nom_identique, nom_proche, verifie ou chef_lieu")


def main():
    deps = lire("departements.csv")
    communes = lire("communes.csv")
    arrs = lire("arrondissements.csv")
    locs = lire("localites.csv")
    sources = lire("sources.csv")

    ids_dep = {l["id"] for _, l in deps}
    ids_com = {l["id"] for _, l in communes}
    ids_arr = {l["id"] for _, l in arrs}
    ids_src = {l["id"] for _, l in sources}

    if len(deps) != 12:
        avertir("departements.csv", 0, f"{len(deps)} départements au lieu de 12")
    if len(communes) != 77:
        avertir("communes.csv", 0, f"{len(communes)} communes au lieu de 77")

    for num, l in sources:
        if not l["url"].startswith(("http://", "https://")):
            erreur("sources.csv", num, "l'URL doit commencer par http:// ou https://")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", l["consulte_le"]):
            erreur("sources.csv", num, "date de consultation au format AAAA-MM-JJ attendue")

    for num, l in communes:
        if l["departement_id"] not in ids_dep:
            erreur("communes.csv", num, f"département inconnu : {l['departement_id']}")
        for col in ("nb_arrondissements", "nb_localites_officiel"):
            if l[col] and entier(l[col]) is None:
                erreur("communes.csv", num, f"« {col} » doit être un nombre entier ou vide")

    arr_par_commune = defaultdict(list)
    for num, l in arrs:
        if l["commune_id"] not in ids_com:
            erreur("arrondissements.csv", num, f"commune inconnue : {l['commune_id']}")
        elif not l["id"].startswith(l["commune_id"] + "/"):
            erreur("arrondissements.csv", num, "l'identifiant doit commencer par l'identifiant de la commune")
        if l["nb_localites_source"] and entier(l["nb_localites_source"]) is None:
            erreur("arrondissements.csv", num, "« nb_localites_source » doit être un nombre entier ou vide")
        for s in filter(None, l["source"].split(";")):
            if s not in ids_src:
                erreur("arrondissements.csv", num, f"source inconnue : {s}")
        arr_par_commune[l["commune_id"]].append(l)

    loc_par_arr = Counter()
    for num, l in locs:
        if l["arrondissement_id"] not in ids_arr:
            erreur("localites.csv", num, f"arrondissement inconnu : {l['arrondissement_id']}")
        elif not l["id"].startswith(l["arrondissement_id"] + "/"):
            erreur("localites.csv", num, "l'identifiant doit commencer par l'identifiant de l'arrondissement")
        if not l["source"]:
            erreur("localites.csv", num, "source manquante")
        for s in filter(None, l["source"].split(";")):
            if s not in ids_src:
                erreur("localites.csv", num, f"source inconnue : {s}")
        if l["verification"] == "deux_sources" and len(l["source"].split(";")) < 2:
            erreur("localites.csv", num, "« deux_sources » exige deux identifiants de source séparés par « ; »")
        if l["verification"] == "a_verifier" and not l["notes"]:
            avertir("localites.csv", num, f"{l['id']} est « a_verifier » : expliquez le doute dans « notes »")
        loc_par_arr[l["arrondissement_id"]] += 1

    for fichier, lignes in (("communes.csv", communes), ("arrondissements.csv", arrs), ("localites.csv", locs)):
        for num, l in lignes:
            dernier = l["id"].rsplit("/", 1)[-1]
            if l["nom"] and re.sub(r"-\d+$", "", dernier) != slug(l["nom"]) and dernier != slug(l["nom"]):
                avertir(fichier, num, f"l'identifiant {l['id']} ne correspond pas au nom « {l['nom']} » "
                                      f"(attendu : …{slug(l['nom'])}) ; normal seulement après une correction d'orthographe")

    homonymes = defaultdict(list)
    for num, l in locs:
        homonymes[(l["arrondissement_id"].split("/")[0], slug(l["nom"]))].append((num, l))
    for (commune, _), lignes in homonymes.items():
        if len(lignes) > 1:
            for num, l in lignes:
                if not l["notes"]:
                    autres = ", ".join(a["arrondissement_id"] for _, a in lignes if a is not l)
                    avertir("localites.csv", num, f"{l['id']} : même nom dans {autres} ; "
                                                  "s'il ne s'agit pas d'un doublon, indiquez-le dans « notes »")

    for num, l in arrs:
        attendu = entier(l["nb_localites_source"]) if l["nb_localites_source"] else None
        if attendu is not None and loc_par_arr[l["id"]] != attendu:
            erreur("arrondissements.csv", num,
                   f"{l['id']} : {loc_par_arr[l['id']]} localités saisies, la source en annonce {attendu}")

    for num, l in communes:
        liste = arr_par_commune.get(l["id"], [])
        nb_loc = sum(loc_par_arr[a["id"]] for a in liste)
        if l["couverture"] == "complete":
            attendu = entier(l["nb_arrondissements"]) if l["nb_arrondissements"] else None
            if attendu is None:
                erreur("communes.csv", num, f"{l['id']} : une commune « complete » doit indiquer nb_arrondissements")
            elif len(liste) != attendu:
                erreur("communes.csv", num, f"{l['id']} : {len(liste)} arrondissements saisis sur {attendu}")
            off = entier(l["nb_localites_officiel"]) if l["nb_localites_officiel"] else None
            if off is not None and nb_loc != off:
                avertir("communes.csv", num, f"{l['id']} : {nb_loc} localités saisies, total officiel {off}")
        elif l["couverture"] == "a_faire" and liste:
            avertir("communes.csv", num, f"{l['id']} a des arrondissements saisis : passez-la en « partielle »")

    valider_osm({l["id"] for _, l in locs}, ids_arr)

    for ligne in erreurs + avertissements:
        print(ligne)

    if "--couverture" in sys.argv:
        print()
        print("| Commune | Département | Arrondissements | Localités | Couverture |")
        print("|---|---|---|---|---|")
        noms_dep = {l["id"]: l["nom"] for _, l in deps}
        for _, l in sorted(communes, key=lambda x: x[1]["id"]):
            liste = arr_par_commune.get(l["id"], [])
            nb_loc = sum(loc_par_arr[a["id"]] for a in liste)
            print(f"| {l['nom']} | {noms_dep.get(l['departement_id'], '?')} | {len(liste) or ''} | "
                  f"{nb_loc or ''} | {l['couverture']} |")

    faites = sum(1 for _, l in communes if l["couverture"] == "complete")
    print(f"\n{len(communes)} communes ({faites} complètes), {len(arrs)} arrondissements, "
          f"{len(locs)} localités. {len(erreurs)} erreur(s), {len(avertissements)} avertissement(s).")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
