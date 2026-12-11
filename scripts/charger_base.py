"""Remplit ma base MySQL à partir de mes données préparées (modèle à adapter, séquence 5).

À lancer depuis le dossier notebooks/ :  %run ../scripts/charger_base.py
Remplace tout ce qui est marqué ✏️.
"""
import os
import sys
import logging

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL

PROCESSED = "data/processed/"
SQL = "sql/"
NOM_BASE = "entrepots_analyse"                                   # ✏️ le nom de ta base

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.FileHandler("../base.log", encoding="utf-8"), logging.StreamHandler(sys.stdout)],
    force=True,
)
journal = logging.getLogger("base")


def connecter(nom_base=None):
    """Crée la connexion à MySQL. Le mot de passe est lu dans le fichier .env, jamais écrit ici."""
    load_dotenv("../.env")
    url = URL.create("mysql+pymysql", username=os.getenv("MYSQL_UTILISATEUR"), password=os.getenv("MYSQL_MOT_DE_PASSE"),
                     host="localhost", port=3306, database=nom_base)
    return create_engine(url)


def executer_sql(moteur, chemin):
    """Exécute un fichier .sql, instruction par instruction."""
    with open(chemin, encoding="utf-8") as fichier:
        lignes = [ligne for ligne in fichier if not ligne.strip().startswith("--")]
    instructions = [i.strip() for i in "".join(lignes).split(";") if i.strip()]
    with moteur.begin() as connexion:
        for instruction in instructions:
            connexion.execute(text(instruction))
    return len(instructions)


def creer_tables():
    nombre = executer_sql(connecter(), SQL + "creer_tables.sql")          # ✏️ le nom de ton fichier SQL
    journal.info(f"Base {NOM_BASE} créée : {nombre} instructions SQL exécutées")


def charger(base):
    """Les tables parentes d'abord, puis les tables enfants."""

    donnees = pd.read_csv(PROCESSED + "donnees_finales.csv", sep=";", decimal=",")

    # 1. Table parent : REGION
    region = donnees[["REGION_CODE", "REGION_LIBELLE"]].drop_duplicates()
    region.to_sql("region", base, if_exists="append", index=False)

    # 2. Table enfant : ENTREPOTS
    entrepots = donnees[[
        "ANNEE", "REGION_CODE", "NB_EPL", "NB_AIRES",
        "SURFACE", "DENSITE", "PART_ENTREPOSAGE",
        "PART_TRANSPORT_LOGISTIQUE", "PART_INDUSTRIE",
        "PART_COMMERCE_GROS", "PART_COMMERCE_DETAIL_AUTO",
        "PART_AUTRE"
    ]]
    entrepots.to_sql("entrepots", base, if_exists="append", index=False)

    # 3. Table enfant : POPULATION
    population = donnees[[
        "REGION_CODE", "Population_2025",
        "Population_2050", "Evolution_population"
    ]].rename(columns={
        "Population_2025": "POPULATION_2025",
        "Population_2050": "POPULATION_2050",
        "Evolution_population": "EVOLUTION_POPULATION"
    })
    population.to_sql("population", base, if_exists="append", index=False)

    journal.info(f"Import : {len(donnees)} lignes lues")
    return donnees


def compter(base, requete):
    return pd.read_sql(requete, base).iloc[0, 0]


def controler(base, donnees):
    """Contrôles après import. Le script s'arrête si l'un d'eux échoue."""

    controles = {
        "volume : autant de lignes dans la base que dans le fichier":
            compter(base, "SELECT COUNT(*) FROM region") == len(donnees)
            and compter(base, "SELECT COUNT(*) FROM entrepots") == len(donnees)
            and compter(base, "SELECT COUNT(*) FROM population") == len(donnees),

        "intégrité : aucun entrepôt ni population sans région":
            compter(base, """
                SELECT COUNT(*) FROM entrepots e
                LEFT JOIN region r ON e.REGION_CODE = r.REGION_CODE
                WHERE r.REGION_CODE IS NULL
            """) == 0
            and compter(base, """
                SELECT COUNT(*) FROM population p
                LEFT JOIN region r ON p.REGION_CODE = r.REGION_CODE
                WHERE r.REGION_CODE IS NULL
            """) == 0,

        "unicité : un seul relevé par année et région, une population par région":
            compter(base, """
                SELECT COUNT(*) FROM (
                    SELECT ANNEE, REGION_CODE
                    FROM entrepots
                    GROUP BY ANNEE, REGION_CODE
                    HAVING COUNT(*) > 1
                ) AS doublons
            """) == 0
            and compter(base, """
                SELECT COUNT(*) FROM (
                    SELECT REGION_CODE
                    FROM population
                    GROUP BY REGION_CODE
                    HAVING COUNT(*) > 1
                ) AS doublons
            """) == 0,

        "cohérence : mêmes totaux que le fichier":
            abs(float(compter(base, "SELECT SUM(NB_EPL) FROM entrepots")) - donnees["NB_EPL"].sum()) < 0.01
            and abs(float(compter(base, "SELECT SUM(POPULATION_2025) FROM population")) - donnees["Population_2025"].sum()) < 0.01,
    }

    for nom, resultat in controles.items():
        if resultat:
            journal.info(f"Contrôle OK : {nom}")
        else:
            journal.error(f"Contrôle ÉCHOUÉ : {nom}")
            raise ValueError(f"Contrôle échoué : {nom}")


def lancer():
    journal.info("Début du chargement de la base")
    creer_tables()
    base = connecter(NOM_BASE)
    donnees = charger(base)
    controler(base, donnees)
    journal.info(f"Fin : la base {NOM_BASE} est prête")


lancer()
