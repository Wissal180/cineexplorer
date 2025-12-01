#!/usr/bin/env python3
"""
Benchmark des requêtes avec et sans index
Phase 1 - T1.4
"""

import sqlite3
import time
from pathlib import Path
from typing import Dict, List, Tuple
import queries

def get_db_size(db_path: str) -> int:
    """Retourne la taille de la base en bytes"""
    return Path(db_path).stat().st_size

def measure_query_time(conn: sqlite3.Connection, query_func, *args, iterations: int = 3) -> float:
    """
    Mesure le temps d'exécution d'une requête (moyenne sur N itérations)
    
    Args:
        conn: Connexion SQLite
        query_func: Fonction de requête à tester
        args: Arguments de la requête
        iterations: Nombre d'itérations
    
    Returns:
        Temps moyen en secondes
    """
    times = []
    for _ in range(iterations):
        start = time.time()
        query_func(conn, *args)
        end = time.time()
        times.append(end - start)
    
    return sum(times) / len(times)

def create_indexes(conn: sqlite3.Connection):
    """Crée tous les index recommandés"""
    
    print("Création des index...")
    
    indexes = [
        # Index sur les clés étrangères (essentiels pour les JOINs)
        "CREATE INDEX IF NOT EXISTS idx_principals_movie_id ON principals(movie_id)",
        "CREATE INDEX IF NOT EXISTS idx_principals_person_id ON principals(person_id)",
        "CREATE INDEX IF NOT EXISTS idx_directors_movie_id ON directors(movie_id)",
        "CREATE INDEX IF NOT EXISTS idx_directors_person_id ON directors(person_id)",
        "CREATE INDEX IF NOT EXISTS idx_writers_movie_id ON writers(movie_id)",
        "CREATE INDEX IF NOT EXISTS idx_writers_person_id ON writers(person_id)",
        "CREATE INDEX IF NOT EXISTS idx_genres_movie_id ON genres(movie_id)",
        "CREATE INDEX IF NOT EXISTS idx_ratings_movie_id ON ratings(movie_id)",
        "CREATE INDEX IF NOT EXISTS idx_characters_principal_id ON characters(principal_id)",
        "CREATE INDEX IF NOT EXISTS idx_titles_movie_id ON titles(movie_id)",
        
        # Index sur les colonnes de recherche
        "CREATE INDEX IF NOT EXISTS idx_persons_name ON persons(name)",
        "CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(title)",
        "CREATE INDEX IF NOT EXISTS idx_movies_year ON movies(year)",
        
        # Index sur les colonnes de tri/filtre
        "CREATE INDEX IF NOT EXISTS idx_ratings_average ON ratings(average_rating)",
        "CREATE INDEX IF NOT EXISTS idx_ratings_votes ON ratings(num_votes)",
        "CREATE INDEX IF NOT EXISTS idx_genres_genre ON genres(genre)",
        
        # Index composites pour les requêtes fréquentes
        "CREATE INDEX IF NOT EXISTS idx_movies_year_title ON movies(year, title)",
        "CREATE INDEX IF NOT EXISTS idx_ratings_rating_votes ON ratings(average_rating, num_votes)",
        "CREATE INDEX IF NOT EXISTS idx_principals_movie_person ON principals(movie_id, person_id)",
        "CREATE INDEX IF NOT EXISTS idx_principals_category ON principals(category)",
    ]
    
    for i, index_sql in enumerate(indexes, 1):
        conn.execute(index_sql)
        print(f"  [{i}/{len(indexes)}] Index créé")
    
    conn.commit()
    print(f"\n✓ {len(indexes)} index créés avec succès")

def drop_indexes(conn: sqlite3.Connection):
    """Supprime tous les index (sauf ceux des clés primaires)"""
    
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")
    indexes = cursor.fetchall()
    
    print(f"Suppression de {len(indexes)} index...")
    for idx_name, in indexes:
        conn.execute(f"DROP INDEX IF EXISTS {idx_name}")
    
    conn.commit()
    print("✓ Index supprimés")

def run_benchmark(db_path: str = '../../data/imdb.db'):
    """Execute le benchmark complet"""
    
    print("="*80)
    print("BENCHMARK D'INDEXATION")
    print("="*80)
    
    conn = sqlite3.connect(db_path)
    
    # Taille initiale
    size_before = get_db_size(db_path)
    print(f"\n📁 Taille de la base AVANT indexation: {size_before / (1024*1024):.2f} MB")
    
    # Suppression des index existants
    print("\n" + "-"*80)
    drop_indexes(conn)
    conn.execute("VACUUM")  # Optimiser la base
    
    # Benchmark SANS index
    print("\n" + "-"*80)
    print("BENCHMARK SANS INDEX")
    print("-"*80)
    
    results_without = {}
    
    print("\n[Q1] Filmographie d'un acteur...")
    results_without['q1'] = measure_query_time(conn, queries.query_actor_filmography, "Chaplin")
    print(f"  Temps: {results_without['q1']:.3f}s")
    
    print("\n[Q2] Top films par genre...")
    results_without['q2'] = measure_query_time(conn, queries.query_top_movies_by_genre, "Drama", 1920, 1930, 10)
    print(f"  Temps: {results_without['q2']:.3f}s")
    
    print("\n[Q3] Acteurs multi-rôles...")
    results_without['q3'] = measure_query_time(conn, queries.query_actors_multiple_roles)
    print(f"  Temps: {results_without['q3']:.3f}s")
    
    print("\n[Q4] Collaborations réalisateur-acteur...")
    results_without['q4'] = measure_query_time(conn, queries.query_director_actor_collaborations, "Chaplin")
    print(f"  Temps: {results_without['q4']:.3f}s")
    
    print("\n[Q5] Genres populaires...")
    results_without['q5'] = measure_query_time(conn, queries.query_popular_genres)
    print(f"  Temps: {results_without['q5']:.3f}s")
    
    print("\n[Q6] Évolution de carrière...")
    results_without['q6'] = measure_query_time(conn, queries.query_career_evolution, "Chaplin")
    print(f"  Temps: {results_without['q6']:.3f}s")
    
    print("\n[Q7] Classement par genre...")
    results_without['q7'] = measure_query_time(conn, queries.query_genre_rankings, 3)
    print(f"  Temps: {results_without['q7']:.3f}s")
    
    print("\n[Q8] Carrières propulsées...")
    results_without['q8'] = measure_query_time(conn, queries.query_breakout_careers)
    print(f"  Temps: {results_without['q8']:.3f}s")
    
    print("\n[Q9] Réseau de collaborations...")
    results_without['q9'] = measure_query_time(conn, queries.query_collaboration_network, 5)
    print(f"  Temps: {results_without['q9']:.3f}s")
    
    total_without = sum(results_without.values())
    print(f"\n⏱️  TEMPS TOTAL SANS INDEX: {total_without:.3f}s")
    
    # Création des index
    print("\n" + "-"*80)
    create_indexes(conn)
    
    # Taille après indexation
    size_after = get_db_size(db_path)
    print(f"\n📁 Taille de la base APRÈS indexation: {size_after / (1024*1024):.2f} MB")
    print(f"📈 Augmentation: {(size_after - size_before) / (1024*1024):.2f} MB (+{((size_after - size_before) / size_before * 100):.1f}%)")
    
    # Benchmark AVEC index
    print("\n" + "-"*80)
    print("BENCHMARK AVEC INDEX")
    print("-"*80)
    
    results_with = {}
    
    print("\n[Q1] Filmographie d'un acteur...")
    results_with['q1'] = measure_query_time(conn, queries.query_actor_filmography, "Chaplin")
    print(f"  Temps: {results_with['q1']:.3f}s")
    
    print("\n[Q2] Top films par genre...")
    results_with['q2'] = measure_query_time(conn, queries.query_top_movies_by_genre, "Drama", 1920, 1930, 10)
    print(f"  Temps: {results_with['q2']:.3f}s")
    
    print("\n[Q3] Acteurs multi-rôles...")
    results_with['q3'] = measure_query_time(conn, queries.query_actors_multiple_roles)
    print(f"  Temps: {results_with['q3']:.3f}s")
    
    print("\n[Q4] Collaborations réalisateur-acteur...")
    results_with['q4'] = measure_query_time(conn, queries.query_director_actor_collaborations, "Chaplin")
    print(f"  Temps: {results_with['q4']:.3f}s")
    
    print("\n[Q5] Genres populaires...")
    results_with['q5'] = measure_query_time(conn, queries.query_popular_genres)
    print(f"  Temps: {results_with['q5']:.3f}s")
    
    print("\n[Q6] Évolution de carrière...")
    results_with['q6'] = measure_query_time(conn, queries.query_career_evolution, "Chaplin")
    print(f"  Temps: {results_with['q6']:.3f}s")
    
    print("\n[Q7] Classement par genre...")
    results_with['q7'] = measure_query_time(conn, queries.query_genre_rankings, 3)
    print(f"  Temps: {results_with['q7']:.3f}s")
    
    print("\n[Q8] Carrières propulsées...")
    results_with['q8'] = measure_query_time(conn, queries.query_breakout_careers)
    print(f"  Temps: {results_with['q8']:.3f}s")
    
    print("\n[Q9] Réseau de collaborations...")
    results_with['q9'] = measure_query_time(conn, queries.query_collaboration_network, 5)
    print(f"  Temps: {results_with['q9']:.3f}s")
    
    total_with = sum(results_with.values())
    print(f"\n⏱️  TEMPS TOTAL AVEC INDEX: {total_with:.3f}s")
    
    # Comparaison
    print("\n" + "="*80)
    print("COMPARAISON DES PERFORMANCES")
    print("="*80)
    print(f"\n{'Requête':<30} {'Sans Index':<15} {'Avec Index':<15} {'Gain':<15}")
    print("-"*80)
    
    for key in results_without.keys():
        without = results_without[key]
        with_idx = results_with[key]
        gain = ((without - with_idx) / without * 100) if without > 0 else 0
        print(f"{key.upper():<30} {without:.3f}s{'':<9} {with_idx:.3f}s{'':<9} {gain:>6.1f}%")
    
    print("-"*80)
    total_gain = ((total_without - total_with) / total_without * 100) if total_without > 0 else 0
    print(f"{'TOTAL':<30} {total_without:.3f}s{'':<9} {total_with:.3f}s{'':<9} {total_gain:>6.1f}%")
    
    print("\n" + "="*80)
    print("✅ BENCHMARK TERMINÉ!")
    print("="*80)
    print(f"\n📊 Résumé:")
    print(f"  • Gain de performance moyen: {total_gain:.1f}%")
    print(f"  • Augmentation de taille: {((size_after - size_before) / size_before * 100):.1f}%")
    print(f"  • Nombre d'index créés: 20")
    print(f"\n💡 Conclusion: Les index {'améliorent significativement' if total_gain > 20 else 'améliorent'} les performances")
    print(f"   au prix d'une augmentation raisonnable de la taille de la base.")
    
    conn.close()

if __name__ == "__main__":
    run_benchmark()
