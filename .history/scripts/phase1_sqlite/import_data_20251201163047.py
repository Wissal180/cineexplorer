#!/usr/bin/env python3
"""
Script d'import des données CSV vers SQLite
Phase 1 - T1.2
"""

import sqlite3
import csv
from pathlib import Path
from datetime import datetime

def import_data(db_path: str = '../../data/imdb.db', csv_dir: str = '../../data/csv'):
    """Importe toutes les données CSV dans SQLite"""
    
    print("="*60)
    print("IMPORT DES DONNÉES IMDB")
    print("="*60)
    print(f"Début: {datetime.now().strftime('%H:%M:%S')}\n")
    
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    
    csv_path = Path(csv_dir)
    stats = {}
    
    # ÉTAPE 1: Import movies
    print("[1/9] Import des films...")
    with open(csv_path / 'movies.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        movies = []
        for row in reader:
            movies.append((
                row["('mid',)"],
                row["('primaryTitle',)"],
                int(row["('startYear',)"]) if row.get("('startYear',)") and row["('startYear',)"].strip() and row["('startYear',)"] != '\\N' else None,
                int(row["('runtimeMinutes',)"]) if row.get("('runtimeMinutes',)") and row["('runtimeMinutes',)"].strip() and row["('runtimeMinutes',)"] != '\\N' else None
            ))
    
    conn.executemany(
        "INSERT INTO movies (movie_id, title, year, runtime) VALUES (?, ?, ?, ?)",
        movies
    )
    conn.commit()
    stats['movies'] = len(movies)
    print(f"  ✓ {len(movies):,} films importés")
    
    # ÉTAPE 2: Import persons
    print("\n[2/9] Import des personnes...")
    with open(csv_path / 'persons.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        persons = []
        for row in reader:
            persons.append((
                row["('pid',)"],
                row["('primaryName',)"],
                int(row["('birthYear',)"]) if row.get("('birthYear',)") and row["('birthYear',)"].strip() and row["('birthYear',)"] != '\\N' else None,
                int(row["('deathYear',)"]) if row.get("('deathYear',)") and row["('deathYear',)"].strip() and row["('deathYear',)"] != '\\N' else None
            ))
    
    conn.executemany(
        "INSERT INTO persons (person_id, name, birth_year, death_year) VALUES (?, ?, ?, ?)",
        persons
    )
    conn.commit()
    stats['persons'] = len(persons)
    print(f"  ✓ {len(persons):,} personnes importées")
    
    # ÉTAPE 3: Import ratings
    print("\n[3/9] Import des notes...")
    with open(csv_path / 'ratings.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        ratings = []
        for row in reader:
            try:
                ratings.append((
                    row["('mid',)"],
                    float(row["('averageRating',)"]),
                    int(row["('numVotes',)"])
                ))
            except:
                pass
    
    conn.executemany(
        "INSERT OR IGNORE INTO ratings (movie_id, average_rating, num_votes) VALUES (?, ?, ?)",
        ratings
    )
    conn.commit()
    stats['ratings'] = len(ratings)
    print(f"  ✓ {len(ratings):,} notes importées")
    
    # ÉTAPE 4: Import genres
    print("\n[4/9] Import des genres...")
    with open(csv_path / 'genres.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        genres = []
        for row in reader:
            genres.append((row["('mid',)"], row["('genre',)"]))
    
    conn.executemany(
        "INSERT OR IGNORE INTO genres (movie_id, genre) VALUES (?, ?)",
        genres
    )
    conn.commit()
    stats['genres'] = len(genres)
    print(f"  ✓ {len(genres):,} associations genre importées")
    
    # ÉTAPE 5: Import directors
    print("\n[5/9] Import des réalisateurs...")
    with open(csv_path / 'directors.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        directors = []
        for row in reader:
            directors.append((row["('mid',)"], row["('pid',)"]))
    
    conn.executemany(
        "INSERT OR IGNORE INTO directors (movie_id, person_id) VALUES (?, ?)",
        directors
    )
    conn.commit()
    stats['directors'] = len(directors)
    print(f"  ✓ {len(directors):,} associations réalisateur importées")
    
#!/usr/bin/env python3
"""
Script d'import des données CSV vers SQLite
Phase 1 - T1.2
"""

import sqlite3
import csv
from pathlib import Path
from datetime import datetime

def import_data(db_path: str = '../../data/imdb.db', csv_dir: str = '../../data/csv'):
    """Importe toutes les données CSV dans SQLite"""
    
    print("="*60)
    print("IMPORT DES DONNÉES IMDB")
    print("="*60)
    print(f"Début: {datetime.now().strftime('%H:%M:%S')}\n")
    
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()
    
    csv_path = Path(csv_dir)
    stats = {}
    
    # ÉTAPE 1: Import movies
    print("[1/9] Import des films...")
    with open(csv_path / 'movies.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        movies = []
        for row in reader:
            movies.append((
                row["('mid',)"],
                row["('primaryTitle',)"],
                int(row["('startYear',)"]) if row.get("('startYear',)") and row["('startYear',)"].strip() and row["('startYear',)"] != '\\N' else None,
                int(row["('runtimeMinutes',)"]) if row.get("('runtimeMinutes',)") and row["('runtimeMinutes',)"].strip() and row["('runtimeMinutes',)"] != '\\N' else None
            ))
    
    conn.executemany(
        "INSERT INTO movies (movie_id, title, year, runtime) VALUES (?, ?, ?, ?)",
        movies
    )
    conn.commit()
    stats['movies'] = len(movies)
    print(f"  ✓ {len(movies):,} films importés")
    
    # ÉTAPE 2: Import persons
    print("\n[2/9] Import des personnes...")
    with open(csv_path / 'persons.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        persons = []
        for row in reader:
            persons.append((
                row["('pid',)"],
                row["('primaryName',)"],
                int(row["('birthYear',)"]) if row.get("('birthYear',)") and row["('birthYear',)"].strip() and row["('birthYear',)"] != '\\N' else None,
                int(row["('deathYear',)"]) if row.get("('deathYear',)") and row["('deathYear',)"].strip() and row["('deathYear',)"] != '\\N' else None
            ))
    
    conn.executemany(
        "INSERT INTO persons (person_id, name, birth_year, death_year) VALUES (?, ?, ?, ?)",
        persons
    )
    conn.commit()
    stats['persons'] = len(persons)
    print(f"  ✓ {len(persons):,} personnes importées")
    
    # Récupérer les IDs valides pour vérifications futures
    cursor.execute("SELECT movie_id FROM movies")
    valid_movies = {row[0] for row in cursor.fetchall()}
    cursor.execute("SELECT person_id FROM persons")
    valid_persons = {row[0] for row in cursor.fetchall()}
    
    # ÉTAPE 3: Import ratings
    print("\n[3/9] Import des notes...")
    with open(csv_path / 'ratings.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        ratings = []
        for row in reader:
            try:
                mid = row["('mid',)"]
                if mid in valid_movies:
                    ratings.append((
                        mid,
                        float(row["('averageRating',)"]),
                        int(row["('numVotes',)"])
                    ))
            except:
                pass
    
    conn.executemany(
        "INSERT OR IGNORE INTO ratings (movie_id, average_rating, num_votes) VALUES (?, ?, ?)",
        ratings
    )
    conn.commit()
    stats['ratings'] = len(ratings)
    print(f"  ✓ {len(ratings):,} notes importées")
    
    # ÉTAPE 4: Import genres
    print("\n[4/9] Import des genres...")
    with open(csv_path / 'genres.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        genres = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            if mid in valid_movies:
                genres.append((mid, row["('genre',)"]))
            else:
                skipped += 1
    
    conn.executemany(
        "INSERT OR IGNORE INTO genres (movie_id, genre) VALUES (?, ?)",
        genres
    )
    conn.commit()
    stats['genres'] = len(genres)
    print(f"  ✓ {len(genres):,} associations genre importées")
    if skipped > 0:
        print(f"  ⚠ {skipped:,} associations ignorées")
    
    # ÉTAPE 5: Import directors
    print("\n[5/9] Import des réalisateurs...")
    with open(csv_path / 'directors.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        directors = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            pid = row["('pid',)"]
            if mid in valid_movies and pid in valid_persons:
                directors.append((mid, pid))
            else:
                skipped += 1
    
    conn.executemany(
        "INSERT OR IGNORE INTO directors (movie_id, person_id) VALUES (?, ?)",
        directors
    )
    conn.commit()
    stats['directors'] = len(directors)
    print(f"  ✓ {len(directors):,} associations réalisateur importées")
    if skipped > 0:
        print(f"  ⚠ {skipped:,} associations ignorées")
    
    # ÉTAPE 6: Import writers
    print("\n[6/9] Import des scénaristes...")
    with open(csv_path / 'writers.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        writers = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            pid = row["('pid',)"]
            if mid in valid_movies and pid in valid_persons:
                writers.append((mid, pid, None))
            else:
                skipped += 1
    
    conn.executemany(
        "INSERT OR IGNORE INTO writers (movie_id, person_id, category) VALUES (?, ?, ?)",
        writers
    )
    conn.commit()
    stats['writers'] = len(writers)
    print(f"  ✓ {len(writers):,} associations scénariste importées")
    if skipped > 0:
        print(f"  ⚠ {skipped:,} associations ignorées")
    
    # ÉTAPE 7: Import principals
    print("\n[7/9] Import des acteurs principaux...")
    with open(csv_path / 'principals.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        principals = []
        skipped = 0
        for row in reader:
            try:
                mid = row["('mid',)"]
                pid = row["('pid',)"]
                if mid in valid_movies and pid in valid_persons:
                    principals.append((
                        mid,
                        pid,
                        int(row["('ordering',)"]),
                        row.get("('category',)", None),
                        row.get("('job',)", None)
                    ))
                else:
                    skipped += 1
            except:
                skipped += 1
    
    conn.executemany(
        "INSERT OR IGNORE INTO principals (movie_id, person_id, ordering, category, job) VALUES (?, ?, ?, ?, ?)",
        principals
    )
    conn.commit()
    stats['principals'] = len(principals)
    print(f"  ✓ {len(principals):,} acteurs principaux importés")
    if skipped > 0:
        print(f"  ⚠ {skipped:,} associations ignorées")
    
    # ÉTAPE 8: Import characters
    print("\n[8/9] Import des personnages...")
    cursor.execute("SELECT id, movie_id, person_id FROM principals")
    principal_map = {(row[1], row[2]): row[0] for row in cursor.fetchall()}
    
    with open(csv_path / 'characters.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        characters = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            pid = row["('pid',)"]
            principal_id = principal_map.get((mid, pid))
            if principal_id:
                characters.append((principal_id, row["('name',)"]))
            else:
                skipped += 1
    
    conn.executemany(
        "INSERT INTO characters (principal_id, character_name) VALUES (?, ?)",
        characters
    )
    conn.commit()
    stats['characters'] = len(characters)
    print(f"  ✓ {len(characters):,} personnages importés")
    if skipped > 0:
        print(f"  ⚠ {skipped:,} personnages ignorés (principal introuvable)")
    
    # ÉTAPE 9: Import titles
    print("\n[9/9] Import des titres alternatifs...")
    with open(csv_path / 'titles.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        titles = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            if mid in valid_movies:
                titles.append((
                    mid,
                    row["('title',)"],
                    row.get("('region',)", None),
                    row.get("('language',)", None),
                    1 if row.get("('isOriginalTitle',)", '0') == '1' else 0
                ))
            else:
                skipped += 1
    
    conn.executemany(
        "INSERT INTO titles (movie_id, title, region, language, is_original) VALUES (?, ?, ?, ?, ?)",
        titles
    )
    conn.commit()
    stats['titles'] = len(titles)
    print(f"  ✓ {len(titles):,} titres alternatifs importés")
    if skipped > 0:
        print(f"  ⚠ {skipped:,} titres ignorés")
    
    # Statistiques finales
    print("\n" + "="*60)
    print("STATISTIQUES D'IMPORT")
    print("="*60)
    
    total = sum(stats.values())
    print(f"\n📊 Total: {total:,} enregistrements importés\n")
    
    for table, count in stats.items():
        print(f"  {table:15s}: {count:8,} lignes")
    
    # Taille de la base
    cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
    size = cursor.fetchone()[0]
    size_mb = size / (1024 * 1024)
    print(f"\n💾 Taille de la base: {size_mb:.2f} MB")
    
    conn.close()
    
    print("\n" + "="*60)
    print("✅ IMPORT TERMINÉ AVEC SUCCÈS!")
    print("="*60)

if __name__ == "__main__":
    import_data()
