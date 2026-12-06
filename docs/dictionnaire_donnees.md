# Dictionnaire de données : base `entrepots_analyse`

Une ligne par colonne : son nom, son type, ses règles, ce qu'elle veut dire, et d'où elle vient.

Ce document se lit avec les deux schémas du dossier `docs/` : le modèle conceptuel (MCD) et le modèle physique (MPD).

## Table `region` : une ligne par région (12 lignes)

| Colonne | Type | Règles | Signification | Source |
|---|---|---|---|---|
| `REGION_CODE` | VARCHAR(3) | clé primaire, obligatoire | Code officiel de la région | Sources SDES et INSEE |
| `REGION_LIBELLE` | VARCHAR(100) | obligatoire, unique | Nom de la région | Sources SDES et INSEE |

## Table `entrepots` : une ligne par année et par région

| Colonne | Type | Règles | Signification | Source |
|---|---|---|---|---|
| `ANNEE` | INT | clé primaire, obligatoire | Année du relevé | SDES |
| `REGION_CODE` | VARCHAR(3) | clé primaire, clé étrangère vers `region` | Région concernée | SDES |
| `NB_EPL` | INT | obligatoire, positif ou nul | Nombre d'entrepôts et plateformes logistiques | SDES |
| `NB_AIRES` | INT | obligatoire, positif ou nul | Nombre d'aires logistiques | SDES |
| `SURFACE` | DECIMAL(12,2) | positif ou nul | Surface totale des entrepôts | SDES |
| `DENSITE` | DECIMAL(10,2) | positif ou nul | Densité logistique | SDES |
| `PART_ENTREPOSAGE` | DECIMAL(5,2) | comprise entre 0 et 100 | Part de l'entreposage | SDES |
| `PART_TRANSPORT_LOGISTIQUE` | DECIMAL(5,2) | comprise entre 0 et 100 | Part du transport et de la logistique | SDES |
| `PART_INDUSTRIE` | DECIMAL(5,2) | comprise entre 0 et 100 | Part de l'industrie | SDES |
| `PART_COMMERCE_GROS` | DECIMAL(5,2) | comprise entre 0 et 100 | Part du commerce de gros | SDES |
| `PART_COMMERCE_DETAIL_AUTO` | DECIMAL(5,2) | comprise entre 0 et 100 | Part du commerce de détail et automobile | SDES |
| `PART_AUTRE` | DECIMAL(5,2) | comprise entre 0 et 100 | Part des autres activités | SDES |

Règles de la table : une seule ligne par année et par région (`PRIMARY KEY (ANNEE, REGION_CODE)`). Le code région doit exister dans la table `region`.

## Table `population` : une ligne par région (12 lignes)

| Colonne | Type | Règles | Signification | Source |
|---|---|---|---|---|
| `REGION_CODE` | VARCHAR(3) | clé primaire, clé étrangère vers `region` | Code de la région | Eurostat |
| `POPULATION_2025` | INT | obligatoire, positif ou nul | Population estimée en 2025 | Eurostat |
| `POPULATION_2050` | INT | obligatoire, positif ou nul | Population projetée en 2050 | Eurostat |
| `EVOLUTION_POPULATION` | INT | obligatoire | Évolution de la population entre 2025 et 2050 | Calcul à partir des données Eurostat |

Règles de la table : une seule ligne par région (`PRIMARY KEY (REGION_CODE)`). L'évolution correspond à la population de 2050 moins celle de 2025.

## Les décisions prises

- Pourquoi ces tables, et pas une seule ?
  - La table `region` centralise les informations géographiques.
  - La table `entrepots` contient les données logistiques par année et par région.
  - La table `population` contient les données démographiques par région.
  - Cette organisation évite de répéter les informations sur les régions.

- Quelles colonnes ne sont pas stockées, et pourquoi ?
  - Les noms de régions ne sont pas répétés dans les tables `entrepots` et `population` : on utilise `REGION_CODE` pour retrouver le nom dans `region`.
  - Les données détaillées par département ne sont pas conservées dans la base finale : l'analyse porte uniquement sur les régions.

- Pourquoi ces clés primaires ?
  - `REGION_CODE` identifie chaque région de manière unique.
  - Le couple `ANNEE` et `REGION_CODE` identifie chaque relevé logistique.
  - `REGION_CODE` identifie chaque enregistrement de population.

- Données personnelles : oui ou non ?
  - Non. Le projet utilise uniquement des données statistiques publiques et agrégées à l'échelle régionale. Aucune donnée permettant d'identifier une personne n'est utilisée.
