# CineExplorer

Application web Django pour explorer une base de données de films IMDB avec architecture hybride SQLite + MongoDB Replica Set.

Projet universitaire - Module Bases de Données Avancées
Wissal FAGOURI - Polytech Marseille IRM 2025/2026

## Objectifs du projet

- Comparer les performances entre SQLite et MongoDB
- Implémenter un replica set MongoDB pour assurer la haute disponibilité
- Créer une interface web complète avec Django
- Développer une stratégie d'utilisation optimale de deux bases de données

## Architecture

Le système repose sur une architecture hybride exploitant les forces de chaque technologie :

- SQLite pour les requêtes relationnelles complexes avec filtres et jointures
- MongoDB en replica set pour l'accès rapide aux documents complets et la haute disponibilité
- Django comme framework web pour l'interface utilisateur

Configuration du replica set MongoDB :
- 3 nœuds (ports 27017, 27018, 27019)
- 1 PRIMARY + 2 SECONDARY
- Failover automatique en cas de panne

## Données

Le projet exploite les données IMDB :
- 36 859 films
- 145 847 personnes
- 9 tables relationnelles dans SQLite
- 1 000 films dénormalisés dans MongoDB avec casting, réalisateurs et titres alternatifs intégrés

## Installation

Prérequis :
- Python 3.10 ou supérieur
- MongoDB 6.0 ou supérieur
- SQLite 3

Étapes d'installation :

1. Cloner le repository
```bash
git clone https://github.com/Wissal180/cineexplorer.git
cd cineexplorer
```

2. Installer les dépendances Python
```bash
pip install -r requirements.txt
```

3. Lancer le replica set MongoDB dans 3 terminaux séparés
```bash
# Terminal 1
mongod --replSet rs0 --port 27017 --dbpath ./data/mongo/db-1 --bind_ip localhost

# Terminal 2
mongod --replSet rs0 --port 27018 --dbpath ./data/mongo/db-2 --bind_ip localhost

# Terminal 3
mongod --replSet rs0 --port 27019 --dbpath ./data/mongo/db-3 --bind_ip localhost
```

4. Initialiser le replica set (une seule fois)
```bash
mongosh --port 27017

rs.initiate({
  _id: "rs0",
  members: [
    { _id: 0, host: "localhost:27017" },
    { _id: 1, host: "localhost:27018" },
    { _id: 2, host: "localhost:27019" }
  ]
})
```

5. Importer les données dans MongoDB
```bash
cd scripts/phase2_mongodb
python3 migrate_denormalized.py
```

6. Lancer le serveur Django
```bash
python3 manage.py runserver
```

7. Accéder à l'application sur http://127.0.0.1:8000

## Structure du projet
```
cineexplorer/
├── config/              Configuration Django
├── movies/              Application principale
│   ├── templates/       Templates HTML
│   ├── views.py         Vues Django
│   ├── urls.py          Routes URL
│   ├── sqlite_service.py Service d'accès SQLite
│   └── mongo_service.py  Service d'accès MongoDB
├── data/
│   ├── csv/             Fichiers CSV IMDB source
│   ├── imdb.db          Base de données SQLite
│   └── mongo/           Données MongoDB (replica set)
├── scripts/
│   ├── phase1_sqlite/   Scripts SQLite et benchmarks
│   ├── phase2_mongodb/  Scripts migration MongoDB
│   └── phase3_replicaset/ Scripts replica set et tests
└── reports/             Rapports PDF des livrables
```

## Fonctionnalités

L'application propose 5 pages principales :

**Page d'accueil**
Affiche les statistiques générales (nombre de films, acteurs, réalisateurs), le top 10 des films les mieux notés et une sélection de films récents. Un formulaire de recherche est intégré dans la barre de navigation.

**Liste des films**
Permet de parcourir tous les films avec pagination (20 films par page). Des filtres permettent de trier par genre, plage d'années, note minimale et ordre (titre, année, note).

**Détail d'un film**
Récupère toutes les informations d'un film depuis MongoDB en une seule requête : titre, année, durée, genres, note, réalisateurs, scénaristes, casting complet avec personnages, titres alternatifs par région et suggestions de films similaires.

**Recherche**
Permet de rechercher des films par titre ou des personnes par nom. Les résultats sont groupés par type et limités à 20 par catégorie.

**Statistiques**
Présente 4 graphiques interactifs générés avec Chart.js : distribution des films par genre, évolution par décennie, distribution des notes et classement des acteurs les plus prolifiques.

## Résultats de performance

Les benchmarks réalisés démontrent l'intérêt de l'approche hybride :

| Métrique | SQLite | MongoDB | Gain |
|----------|--------|---------|------|
| 9 requêtes complètes | 297.32 secondes | 45.10 secondes | 85% |
| Requête détail film | 200.66 ms | 0.47 ms | 99.8% |
| Taille stockage | 175 MB | 2.10 MB | 98.8% |

Tests de haute disponibilité du replica set :
- Temps de failover automatique : 0.0 seconde
- Disponibilité pendant une panne : 100%
- Tolérance : panne d'un nœud sur trois sans interruption

## Stratégie multi-bases

Chaque base de données est utilisée selon ses points forts :

- Liste des films avec filtres : SQLite (requêtes relationnelles avec WHERE, ORDER BY et LIMIT)
- Détail d'un film : MongoDB (document pré-agrégé accessible en une requête)
- Statistiques : SQLite (agrégations GROUP BY sur données normalisées)
- Recherche textuelle : SQLite (opérateur LIKE)
- Films similaires : MongoDB (recherche par tableau de genres)

## Technologies utilisées

- Django 5.2.9 : framework web Python
- SQLite 3 : base de données relationnelle
- MongoDB 6.0 : base de données NoSQL documentaire
- Bootstrap 5 : framework CSS pour l'interface responsive
- Chart.js : bibliothèque JavaScript pour les graphiques
- PyMongo 4.6.1 : driver Python pour MongoDB

## Auteur

Wissal FAGOURI
Polytech Marseille 
Promotion 2025/2026

## License

Ce projet est un projet académique réalisé dans le cadre du module Bases de Données Avancées à Polytech Marseille.
