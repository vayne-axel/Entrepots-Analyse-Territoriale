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
    title="✏️ Le nom de mon API",
    description="✏️ Ce que l'API met à disposition, et pour qui.",
    version="1.0",
    dependencies=[Depends(verifier_cle)],
)


@app.get("/", tags=["Accueil"], summary="Vérifier que l'API répond")
def accueil():
    return {"message": "✏️ Bienvenue", "documentation": "/docs"}


# ✏️ 1. Une route qui renvoie une table de référence
@app.get("/ma-ressource", tags=["Référentiel"], summary="✏️")
def ma_ressource():
    """✏️ Ce que renvoie la route."""
    return lire("SELECT ✏️ FROM ✏️ ORDER BY ✏️")


# ✏️ 2. Une ligne précise, ou 404
@app.get("/ma-ressource/{code}", tags=["Référentiel"], summary="✏️")
def un_element(code: str):
    resultat = lire("SELECT ✏️ FROM ✏️ WHERE ✏️ = :code", code=code)
    if not resultat:
        raise HTTPException(status_code=404, detail=f"{code} inconnu.")
    return resultat[0]


# ✏️ 3. Des lignes filtrées : chaque filtre est facultatif
@app.get("/mes-donnees", tags=["Données"], summary="✏️")
def mes_donnees(
    debut: date | None = Query(None, description="Première date, au format AAAA-MM-JJ"),
    fin: date | None = Query(None, description="Dernière date, au format AAAA-MM-JJ"),
):
    return lire("""
        SELECT ✏️
        FROM ✏️
        WHERE (:debut IS NULL OR ✏️ >= :debut)
          AND (:fin IS NULL OR ✏️ <= :fin)
        ORDER BY ✏️
    """, debut=debut, fin=fin)


# ✏️ 4. Un indicateur de ta fiche projet, calculé en SQL
@app.get("/kpi/mon-indicateur", tags=["Indicateurs"], summary="✏️")
def mon_indicateur():
    return lire("SELECT ✏️, ROUND(✏️, 1) AS ✏️ FROM ✏️ GROUP BY ✏️")
