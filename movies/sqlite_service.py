import sqlite3

DB_PATH = '/mnt/c/Users/user/Desktop/cineexplorer/data/imdb.db'

def get_movies_count():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("SELECT COUNT(*) FROM movies")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_actors_count():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("SELECT COUNT(DISTINCT person_id) FROM principals WHERE category IN ('actor', 'actress')")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_directors_count():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("SELECT COUNT(DISTINCT person_id) FROM directors")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_top_movies(limit=10):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT m.movie_id, m.title, m.year, r.average_rating, r.num_votes
        FROM movies m
        JOIN ratings r ON m.movie_id = r.movie_id
        ORDER BY r.average_rating DESC, r.num_votes DESC
        LIMIT ?
    """, (limit,))
    movies = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return movies

def get_recent_movies(limit=8):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT movie_id, title, year
        FROM movies
        WHERE year IS NOT NULL
        ORDER BY year DESC
        LIMIT ?
    """, (limit,))
    movies = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return movies
def get_all_genres():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("SELECT DISTINCT genre FROM genres ORDER BY genre")
    genres = [row[0] for row in cursor.fetchall()]
    conn.close()
    return genres

def get_movies_filtered(genre='', year_min='', year_max='', rating_min='', sort='title', page=1):
    per_page = 20
    offset = (page - 1) * per_page
    
    query = """
        SELECT DISTINCT m.movie_id, m.title, m.year, m.runtime, r.average_rating
        FROM movies m
        LEFT JOIN ratings r ON m.movie_id = r.movie_id
        LEFT JOIN genres g ON m.movie_id = g.movie_id
        WHERE 1=1
    """
    params = []
    
    if genre:
        query += " AND g.genre = ?"
        params.append(genre)
    if year_min:
        query += " AND m.year >= ?"
        params.append(int(year_min))
    if year_max:
        query += " AND m.year <= ?"
        params.append(int(year_max))
    if rating_min:
        query += " AND r.average_rating >= ?"
        params.append(float(rating_min))
    
    if sort == 'year':
        query += " ORDER BY m.year DESC"
    elif sort == 'rating':
        query += " ORDER BY r.average_rating DESC"
    else:
        query += " ORDER BY m.title"
    
    query += f" LIMIT {per_page} OFFSET {offset}"
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute(query, params)
    movies = [dict(row) for row in cursor.fetchall()]
    
    count_query = query.split('LIMIT')[0].replace('SELECT DISTINCT m.movie_id, m.title, m.year, m.runtime, r.average_rating', 'SELECT COUNT(DISTINCT m.movie_id)')
    total = conn.execute(count_query, params).fetchone()[0]
    total_pages = (total + per_page - 1) // per_page
    
    conn.close()
    return movies, total_pages
def search_movies(query):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT m.movie_id, m.title, m.year, r.average_rating
        FROM movies m
        LEFT JOIN ratings r ON m.movie_id = r.movie_id
        WHERE m.title LIKE ?
        ORDER BY r.average_rating DESC
        LIMIT 20
    """, (f'%{query}%',))
    movies = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return movies

def search_persons(query):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT person_id, name, birth_year
        FROM persons
        WHERE name LIKE ?
        LIMIT 20
    """, (f'%{query}%',))
    persons = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return persons
def get_genre_stats():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT genre, COUNT(*) as count
        FROM genres
        GROUP BY genre
        ORDER BY count DESC
        LIMIT 10
    """)
    stats = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return stats

def get_decade_stats():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT (year / 10) * 10 as decade, COUNT(*) as count
        FROM movies
        WHERE year IS NOT NULL
        GROUP BY decade
        ORDER BY decade
    """)
    stats = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return stats

def get_rating_distribution():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT CAST(average_rating AS INT) as rating, COUNT(*) as count
        FROM ratings
        WHERE average_rating IS NOT NULL
        GROUP BY rating
        ORDER BY rating
    """)
    stats = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return stats

def get_top_actors():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("""
        SELECT p.name, COUNT(*) as count
        FROM principals pr
        JOIN persons p ON pr.person_id = p.person_id
        WHERE pr.category IN ('actor', 'actress')
        GROUP BY pr.person_id
        ORDER BY count DESC
        LIMIT 10
    """)
    stats = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return stats
