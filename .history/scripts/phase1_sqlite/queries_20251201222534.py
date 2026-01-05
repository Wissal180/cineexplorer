#!/usr/bin/env python3
"""
Requêtes SQL pour l'exploration de la base IMDB
Phase 1 - T1.3
"""

import sqlite3
from typing import List, Tuple

def get_connection(db_path: str = '../../data/imdb.db') -> sqlite3.Connection:
    """Établit une connexion à la base de données"""
    return sqlite3.connect(db_path)


# =============================================================================
# REQUÊTE 1: Filmographie d'un acteur
# =============================================================================
def query_actor_filmography(conn: sqlite3.Connection, actor_name: str) -> List[Tuple]:
    """
    Retourne la filmographie complète d'un acteur.
    
    Args:
        conn: Connexion SQLite
        actor_name: Nom de l'acteur (recherche partielle)
    
    Returns:
        Liste de tuples (titre, année, personnages, note)
    """
    sql = """
        SELECT 
            m.title,
            m.year,
            GROUP_CONCAT(c.character_name, ', ') as characters,
            r.average_rating
        FROM movies m
        JOIN principals p ON m.movie_id = p.movie_id
        JOIN persons pe ON p.person_id = pe.person_id
        LEFT JOIN characters c ON p.id = c.principal_id
        LEFT JOIN ratings r ON m.movie_id = r.movie_id
        WHERE pe.name LIKE ?
        GROUP BY m.movie_id, m.title, m.year, r.average_rating
        ORDER BY m.year DESC
    """
    return conn.execute(sql, (f'%{actor_name}%',)).fetchall()


# =============================================================================
# REQUÊTE 2: Top N films par genre et période
# =============================================================================
def query_top_movies_by_genre(
    conn: sqlite3.Connection,
    genre: str,
    year_start: int,
    year_end: int,
    n: int = 10
) -> List[Tuple]:
    """
    Retourne les N meilleurs films d'un genre sur une période donnée.
    
    Args:
        conn: Connexion SQLite
        genre: Genre du film
        year_start: Année de début
        year_end: Année de fin
        n: Nombre de films à retourner
    
    Returns:
        Liste de tuples (titre, année, note, nombre_votes)
    """
    sql = """
        SELECT 
            m.title,
            m.year,
            r.average_rating,
            r.num_votes
        FROM movies m
        JOIN genres g ON m.movie_id = g.movie_id
        JOIN ratings r ON m.movie_id = r.movie_id
        WHERE g.genre = ?
          AND m.year >= ?
          AND m.year <= ?
        ORDER BY r.average_rating DESC, r.num_votes DESC
        LIMIT ?
    """
    return conn.execute(sql, (genre, year_start, year_end, n)).fetchall()


# =============================================================================
# REQUÊTE 3: Acteurs multi-rôles
# =============================================================================
def query_actors_multiple_roles(conn: sqlite3.Connection) -> List[Tuple]:
    """
    Trouve les acteurs ayant joué plusieurs personnages dans un même film.
    
    Returns:
        Liste de tuples (nom_acteur, titre_film, nombre_roles, personnages)
    """
    sql = """
        SELECT 
            pe.name as actor_name,
            m.title as movie_title,
            COUNT(c.id) as num_roles,
            GROUP_CONCAT(c.character_name, ' | ') as characters
        FROM persons pe
        JOIN principals p ON pe.person_id = p.person_id
        JOIN movies m ON p.movie_id = m.movie_id
        JOIN characters c ON p.id = c.principal_id
        GROUP BY pe.person_id, m.movie_id
        HAVING COUNT(c.id) > 1
        ORDER BY num_roles DESC, pe.name
    """
    return conn.execute(sql).fetchall()


# =============================================================================
# REQUÊTE 4: Collaborations réalisateur-acteur
# =============================================================================
def query_director_actor_collaborations(
    conn: sqlite3.Connection,
    actor_name: str
) -> List[Tuple]:
    """
    Trouve les réalisateurs ayant travaillé avec un acteur spécifique.
    
    Args:
        conn: Connexion SQLite
        actor_name: Nom de l'acteur
    
    Returns:
        Liste de tuples (nom_realisateur, nombre_films)
    """
    sql = """
        SELECT 
            pd.name as director_name,
            COUNT(m.movie_id) as num_collaborations
        FROM persons pd
        JOIN directors d ON pd.person_id = d.person_id
        JOIN movies m ON d.movie_id = m.movie_id
        WHERE m.movie_id IN (
            SELECT p.movie_id
            FROM principals p
            JOIN persons pa ON p.person_id = pa.person_id
            WHERE pa.name LIKE ?
        )
        GROUP BY pd.person_id, pd.name
        ORDER BY num_collaborations DESC
    """
    return conn.execute(sql, (f'%{actor_name}%',)).fetchall()


# =============================================================================
# REQUÊTE 5: Genres populaires avec critères
# =============================================================================
def query_popular_genres(conn: sqlite3.Connection) -> List[Tuple]:
    """
    Trouve les genres ayant une note moyenne > 7.0 et plus de 50 films.
    
    Returns:
        Liste de tuples (genre, nombre_films, note_moyenne, votes_total)
    """
    sql = """
        SELECT 
            g.genre,
            COUNT(DISTINCT m.movie_id) as num_movies,
            AVG(r.average_rating) as avg_rating,
            SUM(r.num_votes) as total_votes
        FROM genres g
        JOIN movies m ON g.movie_id = m.movie_id
        LEFT JOIN ratings r ON m.movie_id = r.movie_id
        WHERE r.average_rating IS NOT NULL
        GROUP BY g.genre
        HAVING COUNT(DISTINCT m.movie_id) > 50
          AND AVG(r.average_rating) > 7.0
        ORDER BY avg_rating DESC
    """
    return conn.execute(sql).fetchall()


# =============================================================================
# REQUÊTE 6: Évolution de carrière par décennie (CTE)
# =============================================================================
def query_career_evolution(conn: sqlite3.Connection, actor_name: str) -> List[Tuple]:
    """
    Analyse l'évolution de la carrière d'un acteur par décennie.
    
    Args:
        conn: Connexion SQLite
        actor_name: Nom de l'acteur
    
    Returns:
        Liste de tuples (decade, nombre_films, note_moyenne)
    """
    sql = """
        WITH actor_movies AS (
            SELECT 
                m.movie_id,
                m.title,
                m.year,
                (m.year / 10) * 10 as decade,
                r.average_rating
            FROM movies m
            JOIN principals p ON m.movie_id = p.movie_id
            JOIN persons pe ON p.person_id = pe.person_id
            LEFT JOIN ratings r ON m.movie_id = r.movie_id
            WHERE pe.name LIKE ?
              AND m.year IS NOT NULL
        )
        SELECT 
            decade,
            COUNT(*) as num_movies,
            AVG(average_rating) as avg_rating,
            MIN(year) as first_year,
            MAX(year) as last_year
        FROM actor_movies
        GROUP BY decade
        ORDER BY decade
    """
    return conn.execute(sql, (f'%{actor_name}%',)).fetchall()


# =============================================================================
# REQUÊTE 7: Classement des films par genre (Window Function)
# =============================================================================
def query_genre_rankings(conn: sqlite3.Connection, top_n: int = 3) -> List[Tuple]:
    """
    Pour chaque genre, classe les films et retourne les N meilleurs.
    
    Args:
        conn: Connexion SQLite
        top_n: Nombre de films à retourner par genre
    
    Returns:
        Liste de tuples (genre, rang, titre, année, note)
    """
    sql = """
        WITH ranked_movies AS (
            SELECT 
                g.genre,
                m.title,
                m.year,
                r.average_rating,
                r.num_votes,
                ROW_NUMBER() OVER (
                    PARTITION BY g.genre 
                    ORDER BY r.average_rating DESC, r.num_votes DESC
                ) as rank
            FROM genres g
            JOIN movies m ON g.movie_id = m.movie_id
            JOIN ratings r ON m.movie_id = r.movie_id
        )
        SELECT 
            genre,
            rank,
            title,
            year,
            average_rating,
            num_votes
        FROM ranked_movies
        WHERE rank <= ?
        ORDER BY genre, rank
    """
    return conn.execute(sql, (top_n,)).fetchall()


# =============================================================================
# REQUÊTE 8: Carrière propulsée
# =============================================================================
def query_breakout_careers(conn: sqlite3.Connection) -> List[Tuple]:
    """
    Identifie les personnes dont la carrière a décollé grâce à un film à succès.
    Avant: films avec < 200k votes
    Après: films avec > 200k votes
    
    Returns:
        Liste de tuples (nom, film_percée, année, votes, films_avant, films_après)
    """
    sql = """
        WITH person_films AS (
            SELECT 
                pe.person_id,
                pe.name,
                m.movie_id,
                m.title,
                m.year,
                r.num_votes
            FROM persons pe
            JOIN principals p ON pe.person_id = p.person_id
            JOIN movies m ON p.movie_id = m.movie_id
            LEFT JOIN ratings r ON m.movie_id = r.movie_id
            WHERE r.num_votes IS NOT NULL
              AND m.year IS NOT NULL
        ),
        breakout_film AS (
            SELECT 
                person_id,
                name,
                title,
                year,
                num_votes,
                ROW_NUMBER() OVER (
                    PARTITION BY person_id 
                    ORDER BY year
                ) as film_order
            FROM person_films
            WHERE num_votes > 200000
        ),
        career_stats AS (
            SELECT 
                pf.person_id,
                b.name,
                b.title as breakout_title,
                b.year as breakout_year,
                b.num_votes as breakout_votes,
                COUNT(CASE WHEN pf.year < b.year AND pf.num_votes < 200000 
                      THEN 1 END) as films_before,
                COUNT(CASE WHEN pf.year >= b.year AND pf.num_votes > 200000 
                      THEN 1 END) as films_after
            FROM person_films pf
            JOIN breakout_film b ON pf.person_id = b.person_id
            WHERE b.film_order = 1
            GROUP BY pf.person_id, b.name, b.title, b.year, b.num_votes
        )
        SELECT 
            name,
            breakout_title,
            breakout_year,
            breakout_votes,
            films_before,
            films_after
        FROM career_stats
        WHERE films_before >= 3
          AND films_after >= 2
        ORDER BY breakout_votes DESC
        LIMIT 50
    """
    return conn.execute(sql).fetchall()


# =============================================================================
# REQUÊTE 9: Réseau de collaborations (Requête libre)
# =============================================================================
def query_collaboration_network(conn: sqlite3.Connection, min_collabs: int = 5) -> List[Tuple]:
    """
    Analyse le réseau de collaborations entre acteurs et réalisateurs.
    Identifie les duos les plus prolifiques.
    
    Args:
        conn: Connexion SQLite
        min_collabs: Nombre minimum de collaborations
    
    Returns:
        Liste de tuples (acteur, realisateur, nb_films, note_moyenne)
    """
    sql = """
        WITH actor_director_pairs AS (
            SELECT 
                pa.person_id as actor_id,
                pa.name as actor_name,
                pd.person_id as director_id,
                pd.name as director_name,
                m.movie_id,
                m.title,
                m.year,
                r.average_rating
            FROM persons pa
            JOIN principals p ON pa.person_id = p.person_id
            JOIN movies m ON p.movie_id = m.movie_id
            JOIN directors d ON m.movie_id = d.movie_id
            JOIN persons pd ON d.person_id = pd.person_id
            LEFT JOIN ratings r ON m.movie_id = r.movie_id
            WHERE p.category IN ('actor', 'actress')
        )
        SELECT 
            actor_name,
            director_name,
            COUNT(*) as num_films,
            ROUND(AVG(average_rating), 2) as avg_rating,
            MIN(year) as first_collab,
            MAX(year) as last_collab
        FROM actor_director_pairs
        GROUP BY actor_id, director_id, actor_name, director_name
        HAVING COUNT(*) >= ?
        ORDER BY num_films DESC, avg_rating DESC
        LIMIT 30
    """
    return conn.execute(sql, (min_collabs,)).fetchall()


# =============================================================================
# FONCTION DE TEST
# =============================================================================
def test_all_queries():
    """Teste toutes les requêtes avec des exemples"""
    conn = get_connection()
    
    print("="*80)
    print("TEST DES 9 REQUÊTES SQL")
    print("="*80)
    
    # Q1: Filmographie
    print("\n[Q1] Filmographie d'acteurs célèbres:")
    results = query_actor_filmography(conn, "Chaplin")
    for row in results[:5]:
        print(f"  {row[0]} ({row[1]}) - Note: {row[3]}")
    print(f"  ... {len(results)} films au total")
    
    # Q2: Top films
    print("\n[Q2] Top 5 films Drama 1920-1930:")
    results = query_top_movies_by_genre(conn, "Drama", 1920, 1930, 5)
    for i, row in enumerate(results, 1):
        print(f"  {i}. {row[0]} ({row[1]}) - Note: {row[2]}")
    
    # Q3: Multi-rôles
    print("\n[Q3] Acteurs avec plusieurs rôles:")
    results = query_actors_multiple_roles(conn)
    for row in results[:5]:
        print(f"  {row[0]} dans {row[1]}: {row[2]} rôles")
    print(f"  ... {len(results)} cas trouvés")
    
    # Q4: Collaborations
    print("\n[Q4] Réalisateurs ayant travaillé avec Chaplin:")
    results = query_director_actor_collaborations(conn, "Chaplin")
    for row in results[:5]:
        print(f"  {row[0]}: {row[1]} films")
    
    # Q5: Genres populaires
    print("\n[Q5] Genres populaires (note > 7.0, > 50 films):")
    results = query_popular_genres(conn)
    for row in results[:5]:
        print(f"  {row[0]}: {row[1]} films, note moyenne {row[2]:.2f}")
    
    # Q6: Évolution carrière
    print("\n[Q6] Évolution de carrière de Chaplin:")
    results = query_career_evolution(conn, "Chaplin")
    for row in results:
        avg = f"{row[2]:.2f}" if row[2] else "N/A"
        print(f"  {row[0]}s: {row[1]} films, note moyenne {avg}")
    
    # Q7: Rankings
    print("\n[Q7] Top 3 films par genre (premiers résultats):")
    results = query_genre_rankings(conn, 3)
    current_genre = None
    count = 0
    for row in results:
        if row[0] != current_genre:
            if count >= 3:  # Limiter à 3 genres pour l'affichage
                break
            print(f"\n  {row[0]}:")
            current_genre = row[0]
            count += 1
        print(f"    {row[1]}. {row[2]} ({row[3]}) - {row[4]}")
    
    # Q8: Carrières propulsées
    print("\n[Q8] Carrières propulsées:")
    results = query_breakout_careers(conn)
    for row in results[:5]:
        print(f"  {row[0]} avec {row[1]} ({row[2]})")
        print(f"    Avant: {row[4]} films | Après: {row[5]} films")
    
    # Q9: Réseau collaborations
    print("\n[Q9] Duos acteur-réalisateur prolifiques:")
    results = query_collaboration_network(conn, 5)
    for row in results[:5]:
        print(f"  {row[0]} & {row[1]}: {row[2]} films (note moy: {row[3]})")
    
    conn.close()
    print("\n" + "="*80)
    print("✓ Tests terminés avec succès!")
    print("="*80)


if __name__ == "__main__":
    test_all_queries()
