"""Pipeline de mon projet : prépare mes données brutes et les range dans data/processed/.

Modèle de la séquence 4, à adapter APRÈS le module, pour ton projet final.
1. Range ce fichier dans le dossier scripts/ de ton projet, sous le nom pipeline.py.
2. Remplace chaque ... par ce qui correspond à tes sources (reprends les cellules de ton notebook 04_preparation).
3. Lance-le depuis une cellule d'un notebook du dossier notebooks/ :  %run ../scripts/pipeline.py
"""
import logging
import sys

import pandas as pd

RAW = "../data/raw/"
PROCESSED = "../data/processed/"

# Le journal : chaque message s'affiche sous la cellule et s'ajoute au fichier pipeline.log
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%d/%m/%Y %H:%M:%S",
    handlers=[logging.FileHandler("../pipeline.log", encoding="utf-8"), logging.StreamHandler(sys.stdout)],
    force=True,
)
journal = logging.getLogger("pipeline")



def charger():
    """Lit mes fichiers bruts."""

    source_1 = pd.read_csv(RAW + "1.-Donnees-regionales-sur-les-entrepots-et-plateformes-logistiques.2026-11.csv", sep=";")
    source_2 = pd.read_csv(RAW + "population_2025.csv", sep=";")
    source_3 = pd.read_csv(RAW + "evolution_population_departements_2025_2050.csv", sep=",")

    journal.info(f"Chargement : {len(source_1)} lignes, {len(source_2)} lignes et {len(source_3)} lignes")

    return source_1, source_2, source_3




def nettoyer(source):
    """Recette 7 : doublons, lignes invalides, cases vides."""

    avant = len(source)

    source = source.drop_duplicates()
    source = source.dropna(how="all")

    journal.info(f"Nettoyage : {avant - len(source)} lignes supprimées")

    return source





def homogeneiser(source):
    """Recette 8 : noms de colonnes, types, dates, unités, formats."""

    # Uniformisation des espaces dans les noms de colonnes
    source.columns = [" ".join(str(col).split()) for col in source.columns]

    

    # Source 1 : entrepôts
    if "REGION_CODE" in source.columns:
        source["REGION_CODE"] = source["REGION_CODE"].astype(str)

    # Source 2 : population INSEE
    elif "Régions" in source.columns:
        source = source.rename(columns={
            "Régions": "REGION_LIBELLE",
            "0 à 19 ans Ensemble": "POP_0_19_ENSEMBLE",
            "20 à 39 ans Ensemble": "POP_20_39_ENSEMBLE",
            "40 à 59 ans Ensemble": "POP_40_59_ENSEMBLE",
            "60 à 74 ans Ensemble": "POP_60_74_ENSEMBLE",
            "75 ans et plus Ensemble": "POP_75_PLUS_ENSEMBLE",
            "Total Ensemble": "POPULATION_TOTALE",
            "0 à 19 ans Hommes": "POP_0_19_HOMMES",
            "20 à 39 ans Hommes": "POP_20_39_HOMMES",
            "40 à 59 ans Hommes": "POP_40_59_HOMMES",
            "60 à 74 ans Hommes": "POP_60_74_HOMMES",
            "75 ans et plus Hommes": "POP_75_PLUS_HOMMES",
            "Total Hommes": "POPULATION_HOMMES",
            "0 à 19 ans Femmes": "POP_0_19_FEMMES",
            "20 à 39 ans Femmes": "POP_20_39_FEMMES",
            "40 à 59 ans Femmes": "POP_40_59_FEMMES",
            "60 à 74 ans Femmes": "POP_60_74_FEMMES",
            "75 ans et plus Femmes": "POP_75_PLUS_FEMMES",
            "Total Femmes": "POPULATION_FEMMES"
        })

    

    # Source 3 : projections Eurostat
    elif "CODE_GEO" in source.columns:
        source["REGION_CODE"] = source["CODE_GEO"].str[:3]

        correspondance_regions = {
            "FRB": "Centre-Val de Loire",
            "FRC": "Bourgogne-Franche-Comté",
            "FRD": "Normandie",
            "FRE": "Hauts-de-France",
            "FRF": "Grand Est",
            "FRG": "Pays de la Loire",
            "FRH": "Bretagne",
            "FRI": "Nouvelle-Aquitaine",
            "FRJ": "Occitanie",
            "FRK": "Auvergne-Rhône-Alpes",
            "FRL": "Provence-Alpes-Côte d'Azur",
            "FR1": "Île-de-France"
        }

        source["REGION_LIBELLE"] = source["REGION_CODE"].map(correspondance_regions)

    # Harmonisation du nom des régions
    if "REGION_LIBELLE" in source.columns:
        source["REGION_LIBELLE"] = source["REGION_LIBELLE"].replace(
            {"Centre-Val-de-Loire": "Centre-Val de Loire"}
        )

    return source





def filtrer(source_1, source_2):
    """Suppression des DOM-TOM, de la Corse et des lignes nationales."""

    regions_a_supprimer = [
        "Corse",
        "DOM",
        "France métropolitaine",
        "France métropolitaine et DOM",
        "Guadeloupe",
        "Guyane",
        "La Réunion",
        "Martinique",
        "Mayotte"
    ]

    source_2 = source_2[
        ~source_2["REGION_LIBELLE"].isin(regions_a_supprimer)
    ]

    source_1 = source_1[
        source_1["REGION_LIBELLE"] != "Corse"
    ]

    return source_1, source_2



def agreger(source):
    """Regroupe les projections de population par région."""

    source["REGION_CODE"] = source["CODE_GEO"].str[:3]

    correspondance_regions = {
        "FR1": "Île-de-France",
        "FRB": "Centre-Val de Loire",
        "FRC": "Bourgogne-Franche-Comté",
        "FRD": "Normandie",
        "FRE": "Hauts-de-France",
        "FRF": "Grand Est",
        "FRG": "Pays de la Loire",
        "FRH": "Bretagne",
        "FRI": "Nouvelle-Aquitaine",
        "FRJ": "Occitanie",
        "FRK": "Auvergne-Rhône-Alpes",
        "FRL": "Provence-Alpes-Côte d'Azur"
    }

    source["REGION_LIBELLE"] = source["REGION_CODE"].map(correspondance_regions)

    source = source.groupby("REGION_LIBELLE", as_index=False)[
        ["Population_2025", "Population_2050", "Evolution_population"]
    ].sum()

    journal.info(f"Agrégation : {len(source)} régions obtenues")

    return source





def assembler(source_1, source_2, source_3):
    """Recette 9 : jointure sur une clé commune."""

    donnees = source_1.merge(source_2, on="REGION_LIBELLE", how="left")
    donnees = donnees.merge(source_3, on="REGION_LIBELLE", how="left")

    journal.info(f"Jointure : {len(source_1)} lignes avant, {len(donnees)} lignes après")

    return donnees



def controler(donnees, attendu):
    """Recette 9 : contrôles qualité avant stockage. Le pipeline s'arrête si l'un d'eux échoue."""

    controles = {
        "volume": len(donnees) == attendu,
        "unicité": donnees.duplicated(subset=["REGION_LIBELLE"]).sum() == 0,
        "aucune case vide": donnees.isna().sum().sum() == 0,
        "cohérence : nombre d'entrepôts positif": (donnees["NB_EPL"] >= 0).all()
    }

    for nom, resultat in controles.items():
        if resultat:
            journal.info(f"Contrôle OK : {nom}")
        else:
            journal.error(f"Contrôle ÉCHOUÉ : {nom}")
            raise ValueError(f"Contrôle échoué : {nom}. Rien n'a été enregistré.")




def enregistrer(donnees):
    """Écrit le résultat dans data/processed/."""

    donnees.to_csv(PROCESSED + "donnees_finales.csv", index=False, sep=";", decimal=",")

    journal.info(f"Enregistrement : {len(donnees)} lignes")






def lancer():
    """Enchaîne toutes les étapes, dans l'ordre."""

    journal.info("Début du pipeline")

    source_1, source_2, source_3 = charger()

    source_1 = homogeneiser(nettoyer(source_1))
    source_2 = homogeneiser(nettoyer(source_2))
    source_3 = homogeneiser(nettoyer(source_3))

    source_1, source_2 = filtrer(source_1, source_2)

    source_3 = agreger(source_3)

    donnees = assembler(source_1, source_2, source_3)

    controler(donnees, len(source_1))

    enregistrer(donnees)

    journal.info("Fin du pipeline")


lancer()



