# Entrepôts – Analyse territoriale


Comparer la répartition des entrepôts logistiques à celle de la population en France pour repérer les disparités régionales.

## 1. Le problème

* **Contexte** : Les entrepôts logistiques sont répartis sur le territoire français. Leur implantation ne correspond pas forcément à la répartition de la population.
* **Question centrale** : Les entrepôts logistiques sont-ils répartis de manière cohérente avec la population française ?
* **Utilisateur** : Une direction Supply Chain, pour repérer les régions où le réseau logistique pourrait être développé.

## 2\. Les données

|Source|Type|Ce qu'elle apporte|
|-|-|-|
|SDES – Entrepôts et plateformes logistiques|Excel, CSV|Informations sur la répartition des entrepôts et plateformes logistiques en France|
|INSEE – Population par région|Excel, CSV|Données sur la population des régions françaises|
|Projections démographiques régionales – Eurostat (EUROPOP2025) |API|La population projetée par département jusqu'en 2100 afin d'anticiper l'évolution de la demande logistique.|

## 3\. L'organisation du dépôt

* `data/raw/` : les données brutes, telles que reçues, jamais modifiées
* `data/processed/` : les données nettoyées, prêtes pour l'analyse
* `notebooks/` : les notebooks Jupyter d'exploration et d'analyse
* `scripts/` : les scripts Python du projet
* `sql/` : les requêtes SQL
* `api/` : l'API du projet
* `dashboard/` : le rapport Power BI et ses captures d'écran
* `docs/` : la fiche projet et les documents du projet

## 4\. L'avancement

* \[x] Sujet choisi, dossiers créés, dépôt publié
* \[x] Collecte des données
* \[x] Requêtes SQL
* \[x] Nettoyage et dataset final
* \[x] Stockage en base
* \[x] API
* \[x] Analyse et tableau de bord

\---

Axel Vayne · Formation Data Analyst \& IA · DataSuits





