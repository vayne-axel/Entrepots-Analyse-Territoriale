"""L'API de mon projet : ✏️ en une phrase, ce qu'elle met à disposition."""
import os
import secrets
from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query, Security
from fastapi.security import APIKeyHeader

from base import lire

cle_api = APIKeyHeader(name="X-API-Key", auto_error=False)


def verifier_cle(cle: str | None = Security(cle_api)):
    """Refuse toute demande qui n'apporte pas la bonne clé dans l'en-tête X-API-Key."""
    attendue = os.getenv("API_CLE", "")
    if not cle or not attendue or not secrets.compare_digest(cle, attendue):
        raise HTTPException(status_code=401, detail="Clé d'API absente ou incorrecte.")


app = FastAPI(
    title="Analyse des entrepôts logistiques en France ",
    description="API permettant de consulter les données sur les entrepôts logistiques, la population régionale et son évolution",
    version="1.0",
    dependencies=[Depends(verifier_cle)],
)


@app.get("/", tags=["Accueil"], summary="Vérifier que l'API répond")
def accueil():
    return {"message": "Bienvenue sur l'API des entrepôts logistiques", "documentation": "/docs"}


# ✏️ 1. Une route qui renvoie une table de référence
@app.get("/regions", tags=["Référentiel"], summary="Consulter les régions françaises")
def regions():
    """Renvoie la liste des régions étudiées."""
    return lire("SELECT REGION_CODE, REGION_LIBELLE FROM region ORDER BY REGION_LIBELLE")

# ✏️ 2. Une ligne précise, ou 404
@app.get("/regions/{code}", tags=["Référentiel"], summary="Consulter une région par son code")
def une_region(code: str):
    resultat = lire(
        "SELECT REGION_CODE, REGION_LIBELLE FROM region WHERE REGION_CODE = :code",
        code=code
    )
    if not resultat:
        raise HTTPException(status_code=404, detail=f"Région {code} inconnue.")
    return resultat[0]


# ✏️ 3. Des lignes filtrées : chaque filtre est facultatif
# 3. Des données filtrées : année et région facultatives
@app.get("/donnees", tags=["Données"], summary="Consulter les données logistiques et démographiques")
def mes_donnees(
    annee: int | None = Query(None, description="Année des données"),
    region_code: str | None = Query(None, description="Code de la région", pattern=r"^\d{2}$")
):
    return lire("""
        SELECT
            e.ANNEE,
            r.REGION_CODE,
            r.REGION_LIBELLE,
            e.NB_EPL,
            e.NB_AIRES,
            e.SURFACE,
            e.DENSITE,
            p.POPULATION_2025,
            p.POPULATION_2050,
            p.EVOLUTION_POPULATION
        FROM entrepots e
        JOIN region r ON e.REGION_CODE = r.REGION_CODE
        JOIN population p ON r.REGION_CODE = p.REGION_CODE
        WHERE (:annee IS NULL OR e.ANNEE = :annee)
          AND (:region_code IS NULL OR r.REGION_CODE = :region_code)
        ORDER BY e.ANNEE, r.REGION_LIBELLE
    """, annee=annee, region_code=region_code)


# 4. Un indicateur du projet : entrepôts pour 100 000 habitants
@app.get("/kpi/entrepots-par-habitant", tags=["Indicateurs"], summary="Nombre d'entrepôts pour 100 000 habitants")
def indicateur_entrepots():
    return lire("""
        SELECT
            r.REGION_CODE,
            r.REGION_LIBELLE,
            ROUND(
                (e.NB_EPL / p.POPULATION_2025) * 100000, 1
            ) AS ENTREPOTS_POUR_100000_HABITANTS
        FROM entrepots e
        JOIN region r ON e.REGION_CODE = r.REGION_CODE
        JOIN population p ON r.REGION_CODE = p.REGION_CODE
        WHERE e.ANNEE = (SELECT MAX(ANNEE) FROM entrepots)
        ORDER BY ENTREPOTS_POUR_100000_HABITANTS DESC
    """)

