#!/usr/bin/env python3
"""
Requêtes SQL pour l'exploration de la base IMDB
"""

import sqlite3
from typing import List, Tuple

def get_connection(db_path: str = '../../data/imdb.db') -> sqlite3.Connection:
    return sqlite3.connect(db_path)


def query_actor_filmography(conn: sqlite3.Connection, actor_name: str) -> List[Tuple]:
    """
    Retourne la filmographie complète d'un acteur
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


def query_top_movies_by_genre(conn: sqlite3.Connection, genre: str, year_start: int, year_end: int, n: int = 10) -> List[Tuple]:
    """
    Retourne les N meilleurs films d'un genre sur une période donnée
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


def query_actors_multiple_roles(conn: sqlite3.Connection) -> List[Tuple]:
    """
    Trouve les acteurs ayant joué plusieurs personnages dans un même film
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


def query_director_actor_collaborations(conn: sqlite3.Connection, actor_name: str) -> List[Tuple]:
    """
    Trouve les réalisateurs ayant travaillé avec un acteur spécifique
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


def query_popular_genres(conn: sqlite3.Connection) -> List[Tuple]:
    """
    Trouve les genres ayant une note moyenne supérieure à 7.0 et plus de 50 films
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


def query_career_evolution(conn: sqlite3.Connection, actor_name: str) -> List[Tuple]:
    """
    Analyse l'évolution de la carrière d'un acteur par décennie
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


def query_genre_rankings(conn: sqlite3.Connection, top_n: int = 3) -> List[Tuple]:
    """
    Pour chaque genre, classe les films et retourne les N meilleurs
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


def query_breakout_careers(conn: sqlite3.Connection) -> List[Tuple]:
    """
    Identifie les personnes dont la carrière a décollé grâce à un film à succès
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


def query_collaboration_network(conn: sqlite3.Connection, min_collabs: int = 5) -> List[Tuple]:
    """
    Analyse le réseau de collaborations entre acteurs et réalisateurs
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


def test_all_queries():
    conn = get_connection()
    
    print("Test des 9 requêtes SQL")
    print("="*80)
    
    print("\nQ1 - Filmographie:")
    results = query_actor_filmography(conn, "Chaplin")
    for row in results[:5]:
        print(f"  {row[0]} ({row[1]}) - Note: {row[3]}")
    print(f"  Total: {len(results)} films")
    
    print("\nQ2 - Top films Drama 1920-1930:")
    results = query_top_movies_by_genre(conn, "Drama", 1920, 1930, 5)
    for i, row in enumerate(results, 1):
        print(f"  {i}. {row[0]} ({row[1]}) - {row[2]}")
    
    print("\nQ3 - Acteurs multi-rôles:")
    results = query_actors_multiple_roles(conn)
    for row in results[:5]:
        print(f"  {row[0]} dans {row[1]}: {row[2]} rôles")
    print(f"  Total: {len(results)} cas")
    
    print("\nQ4 - Collaborations avec Chaplin:")
    results = query_director_actor_collaborations(conn, "Chaplin")
    for row in results[:5]:
        print(f"  {row[0]}: {row[1]} films")
    
    print("\nQ5 - Genres populaires:")
    results = query_popular_genres(conn)
    for row in results[:5]:
        print(f"  {row[0]}: {row[1]} films, note {row[2]:.2f}")
    
    print("\nQ6 - Évolution carrière Chaplin:")
    results = query_career_evolution(conn, "Chaplin")
    for row in results:
        avg = f"{row[2]:.2f}" if row[2] else "N/A"
        print(f"  {row[0]}s: {row[1]} films, note {avg}")
    
    print("\nQ7 - Top 3 par genre (extrait):")
    results = query_genre_rankings(conn, 3)
    current_genre = None
    count = 0
    for row in results:
        if row[0] != current_genre:
            if count >= 3:
                break
            print(f"\n  {row[0]}:")
            current_genre = row[0]
            count += 1
        print(f"    {row[1]}. {row[2]} ({row[3]}) - {row[4]}")
    
    print("\nQ8 - Carrières propulsées:")
    results = query_breakout_careers(conn)
    for row in results[:5]:
        print(f"  {row[0]} avec {row[1]} ({row[2]})")
        print(f"    Avant: {row[4]} films | Après: {row[5]} films")
    
    print("\nQ9 - Duos acteur-réalisateur:")
    results = query_collaboration_network(conn, 5)
    for row in results[:5]:
        print(f"  {row[0]} & {row[1]}: {row[2]} films (note {row[3]})")
    
    conn.close()
    print("\nTests terminés")


if __name__ == "__main__":
    test_all_queries()
