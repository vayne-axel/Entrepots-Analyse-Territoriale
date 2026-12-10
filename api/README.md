# API de mon projet : Analyse des entrepôts logistiques en France

Cette API met à disposition les données sur les entrepôts logistiques et la démographie des régions françaises, afin de faciliter leur consultation et leur analyse.

## Lancer l'API

Depuis le notebook `notebooks/06_api.ipynb`, exécuter la cellule `demarrer()`.

L'API répond sur http://127.0.0.1:8000 et sa documentation interactive est disponible sur http://127.0.0.1:8000/docs.

## S'authentifier

Chaque demande doit apporter la clé d'API dans l'en-tête `X-API-Key`.

La clé est stockée dans le fichier `.env`, sous la variable `API_CLE`. Ce fichier ne doit jamais être partagé ni envoyé sur GitHub.

## Les routes

| Méthode | Route | Paramètres | Ce qu'elle renvoie |
|---|---|---|---|
| GET | `/` | Aucun | Un message de bienvenue et le lien vers la documentation. |
| GET | `/regions` | Aucun | La liste des régions étudiées avec leur code et leur nom. |
| GET | `/regions/{code}` | `code` : code de la région | Les informations d'une région précise. Renvoie 404 si la région est inconnue. |
| GET | `/donnees` | `annee` et `region_code` (facultatifs) | Les données logistiques et démographiques des régions, avec possibilité de filtrer par année et par région. |
| GET | `/kpi/entrepots-par-habitant` | Aucun | Le nombre d'entrepôts pour 100 000 habitants dans chaque région. |

## Sécurité

- L'API utilise un compte MySQL `analyste`, auquel le droit de lecture seule est attribué.
- Chaque demande doit apporter une clé d'API valide dans l'en-tête `X-API-Key`.
- Sans clé ou avec une clé incorrecte, l'API renvoie une erreur 401.
- Les données exposées sont des données agrégées à l'échelle régionale : aucune donnée personnelle individuelle n'est renvoyée.


