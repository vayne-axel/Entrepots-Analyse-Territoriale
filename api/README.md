# API de ✏️ mon projet

✏️ En une phrase : ce que l'API met à disposition, et pour qui (le tableau de bord, un notebook, une application).

## Lancer l'API

Notebook `notebooks/06_api.ipynb`, cellule `demarrer()`. L'API répond sur http://127.0.0.1:8000, et sa documentation interactive est sur http://127.0.0.1:8000/docs.

## S'authentifier

Chaque demande apporte la clé d'API dans l'en-tête `X-API-Key`. La clé est rangée dans le fichier `.env`, qui ne part jamais sur GitHub.

## Les routes

| Méthode | Route | Paramètres | Ce qu'elle renvoie |
| --- | --- | --- | --- |
| GET | `/` | aucun | un message d'accueil |
| ✏️ | ✏️ | ✏️ | ✏️ |

## Sécurité

- L'API se connecte avec un compte MySQL en lecture seule : ✏️ son nom.
- Chaque demande doit apporter la clé d'API.
- ✏️ Données personnelles : aucune, ou seulement des totaux. Dis lesquelles.
