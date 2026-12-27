# Aissatou Diallo / SteelWorks
"""Reconstruit les données locales du tableau de bord à partir des CSV validés.

Usage courant : python Construire.py
Avec --sortie NOM, création d'un nouveau fichier JavaScript sans écrasement.
La page web fonctionne sans Python et sans serveur.
"""
import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

WEB = Path(__file__).resolve().parent
SOURCES = WEB.parent / "07_Data"


def nombre(valeur):
    """Les codes de mois et les noms sont conservés tels quels."""
    try:
        return int(valeur)
    except ValueError:
        try:
            return float(valeur)
        except ValueError:
            return valeur


def lire_csv(nom):
    ouvrir = gzip.open if nom.endswith(".gz") else open
    with ouvrir(SOURCES / nom, "rt", encoding="utf-8-sig", newline="") as fichier:
        return [{k: nombre(v) for k, v in ligne.items()} for ligne in csv.DictReader(fichier)]


def verifier(accord, message):
    if not accord:
        raise ValueError(message)


def extraire_scores(d, nom, cible):
    lignes = lire_csv(nom)
    verifier(len(lignes) == len({r["ID"] for r in lignes}) == 2592, nom + " contient un nombre inattendu de dossiers ou des doublons.")
    modele = [r for r in d["perf"] if r["Jeu"] == "Test" and r["Cible"] == cible and r["Retenu"] == 1]
    verifier(len(modele) == 1, "Il faut exactement un modèle retenu par objectif.")
    ref = modele[0]
    # Ordre secondaire stable pour départager les scores égaux.
    lignes.sort(key=lambda r: (-r["Score"], r["ID"]))
    nombre = Counter()
    positifs = Counter()
    sorties = []
    for r in lignes:
        verifier(str(r["Mois"]).startswith("2025-"), "Le classement doit se limiter à 2025.")
        verifier(0 <= r["Score"] <= 1 and r[cible] in (0, 1), "Probabilité ou cible invalide.")
        verifier(abs(r["Score"] - r[ref["Modele"]]) < 1e-7, "Les probabilités divergent du modèle sélectionné.")
        cle = (r["Mois"], r["Groupe"], r["Famille"])
        nombre[cle] += 1
        positifs[cle] += r[cible]
        # Le navigateur décode les indices avec les listes de configuration.
        sorties.append([r["ID"], int(r["Mois"][-2:]), d["groups"].index(r["Groupe"]),
                        d["families"].index(r["Famille"]), r[cible], r["Score"]])
    for r in d["rows"]:
        if r["Mois"].startswith("2025-"):
            cle = (r["Mois"], r["Groupe"], r["Famille"])
            verifier(nombre[cle] == r["Nombre"] and positifs[cle] == r[cible],
                     "Incohérence entre le classement et le registre mensuel pour " + str(cle))
    verifier(sum(r[cible] for r in lignes[:ref["Examines"]]) == ref["Detectes"],
             "Le classement annuel diverge des métriques livrées.")
    return sorties


def construire():
    d = json.loads((WEB / "Parametres.json").read_text(encoding="utf-8"))
    d["rows"] = lire_csv("Mensuel.csv")
    d["perf"] = lire_csv("Evaluation.csv")
    grille = {(f"{an}-{mois:02}", g, f) for an in range(2022, 2026) for mois in range(1, 13)
              for g in d["groups"] for f in d["families"]}
    cles = {(r["Mois"], r["Groupe"], r["Famille"]) for r in d["rows"]}
    verifier(len(d["rows"]) == len(grille) and cles == grille, "Mois absents, doublons ou segments inconnus.")
    d["scores"] = extraire_scores(d, "Scores.csv.gz", "Cible")
    if d["i"] == 0:
        d["paiements"] = extraire_scores(d, "Fraude.csv.gz", "Fraude")
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sortie", type=Path, help="Créer une copie JavaScript pour contrôle")
    args = parser.parse_args()
    d = construire()
    prefixe = "// Aissatou Diallo / SteelWorks\nconst data="
    livre = (WEB / "Interface" / "data.js").read_text(encoding="utf-8")
    if args.sortie:
        with args.sortie.open("x", encoding="utf-8") as f:
            f.write(prefixe + json.dumps(d, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")
        print("Copie reconstruite dans", args.sortie)
    verifier(livre.startswith(prefixe) and json.loads(livre[len(prefixe):]) == d,
             "La copie embarquée diffère des fichiers du dossier 07_Data.")
    print(d["name"], "· 576 lignes mensuelles et classements 2025 concordants.")


if __name__ == "__main__":
    main()

