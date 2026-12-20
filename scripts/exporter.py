#!/usr/bin/env python3
"""Exporte les CSV de data/ vers des formats prêts à l'emploi dans dist/.

Usage : python scripts/exporter.py

Produit :
  dist/benin.json             arborescence départements > communes > arrondissements > localités
  dist/localites_a_plat.csv   une ligne par localité, avec tous les niveaux supérieurs
  dist/localites_a_plat.json  même contenu, en JSON

N'utilise que la bibliothèque standard de Python (3.9 ou plus).
"""
import csv
import json
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATA, DIST = RACINE / "data", RACINE / "dist"


def lire(nom):
    with open(DATA / nom, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ascii_(texte):
    t = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in t if not unicodedata.combining(c))


def coord(ligne):
    if not ligne.get("latitude"):
        return None
    return {"latitude": float(ligne["latitude"]), "longitude": float(ligne["longitude"]),
            "source": ligne["coord_source"]}


def entier(val):
    return int(val) if val.isdigit() else None


def main():
    deps = lire("departements.csv")
    communes = lire("communes.csv")
    arrs = lire("arrondissements.csv")
    locs = lire("localites.csv")
    sources = lire("sources.csv")
    DIST.mkdir(exist_ok=True)

    locs_par_arr, arrs_par_com, com_par_dep = {}, {}, {}
    for l in locs:
        locs_par_arr.setdefault(l["arrondissement_id"], []).append({
            "id": l["id"], "nom": l["nom"], "nom_ascii": ascii_(l["nom"]), "type": l["type"],
            "accents": l["accents"], "verification": l["verification"],
            "sources": l["source"].split(";"), "coordonnees": coord(l), "notes": l["notes"] or None,
        })
    for a in arrs:
        arrs_par_com.setdefault(a["commune_id"], []).append({
            "id": a["id"], "nom": a["nom"], "nom_ascii": ascii_(a["nom"]), "coordonnees": coord(a),
            "localites": locs_par_arr.get(a["id"], []),
        })
    for c in communes:
        com_par_dep.setdefault(c["departement_id"], []).append({
            "id": c["id"], "nom": c["nom"], "nom_ascii": ascii_(c["nom"]),
            "couverture": c["couverture"],
            "nb_arrondissements": entier(c["nb_arrondissements"]),
            "nb_localites_officiel": entier(c["nb_localites_officiel"]),
            "coordonnees": coord(c), "notes": c["notes"] or None,
            "arrondissements": arrs_par_com.get(c["id"], []),
        })
    arbre = {
        "pays": "Bénin",
        "sources": sources,
        "departements": [{
            "id": d["id"], "nom": d["nom"], "code_iso": d["code_iso"], "coordonnees": coord(d),
            "communes": com_par_dep.get(d["id"], []),
        } for d in deps],
    }
    with open(DIST / "benin.json", "w", encoding="utf-8") as f:
        json.dump(arbre, f, ensure_ascii=False, indent=2)

    nom_dep = {d["id"]: d["nom"] for d in deps}
    com = {c["id"]: c for c in communes}
    arr = {a["id"]: a for a in arrs}
    plat = []
    for l in locs:
        a = arr[l["arrondissement_id"]]
        c = com[a["commune_id"]]
        plat.append({
            "id": l["id"], "localite": l["nom"], "localite_ascii": ascii_(l["nom"]), "type": l["type"],
            "arrondissement": a["nom"], "commune": c["nom"], "departement": nom_dep[c["departement_id"]],
            "accents": l["accents"], "verification": l["verification"], "source": l["source"],
            "latitude": l["latitude"], "longitude": l["longitude"], "coord_source": l["coord_source"],
        })
    with open(DIST / "localites_a_plat.csv", "w", newline="", encoding="utf-8") as f:
        colonnes = ["id", "localite", "localite_ascii", "type", "arrondissement", "commune",
                    "departement", "accents", "verification", "source", "latitude", "longitude", "coord_source"]
        w = csv.DictWriter(f, fieldnames=colonnes, lineterminator="\n")
        w.writeheader()
        w.writerows(plat)
    with open(DIST / "localites_a_plat.json", "w", encoding="utf-8") as f:
        json.dump(plat, f, ensure_ascii=False, indent=2)
    print(f"Exporté : {len(deps)} départements, {len(communes)} communes, {len(arrs)} arrondissements, "
          f"{len(locs)} localités dans {DIST.relative_to(RACINE)}/")


if __name__ == "__main__":
    main()
