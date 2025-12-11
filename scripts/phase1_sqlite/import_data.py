#!/usr/bin/env python3
"""
Script d'import des données CSV vers SQLite
"""

import sqlite3
import csv
import os

def clean_value(value):
    if value in ('\\N', '', 'None', 'NULL'):
        return None
    return value

def import_data(db_path='../../data/imdb.db', csv_dir='../../data/csv'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON")
    
    print("Import des données en cours...")
    
    with open(os.path.join(csv_dir, 'movies.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        movies = []
        for row in reader:
            movies.append((
                row["('mid',)"],
                row["('primaryTitle',)"],
                clean_value(row["('startYear',)"]),
                clean_value(row["('runtimeMinutes',)"])
            ))
        
        cursor.executemany(
            "INSERT OR IGNORE INTO movies (movie_id, title, year, runtime) VALUES (?, ?, ?, ?)",
            movies
        )
        print(f"Movies : {len(movies)} lignes")
    
    with open(os.path.join(csv_dir, 'persons.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        persons = []
        for row in reader:
            persons.append((
                row["('pid',)"],
                row["('primaryName',)"],
                clean_value(row["('birthYear',)"]),
                clean_value(row["('deathYear',)"])
            ))
        
        cursor.executemany(
            "INSERT OR IGNORE INTO persons (person_id, name, birth_year, death_year) VALUES (?, ?, ?, ?)",
            persons
        )
        print(f"Persons : {len(persons)} lignes")
    
    with open(os.path.join(csv_dir, 'ratings.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        ratings = []
        for row in reader:
            ratings.append((
                row["('mid',)"],
                row["('averageRating',)"],
                row["('numVotes',)"]
            ))
        
        cursor.executemany(
            "INSERT OR IGNORE INTO ratings (movie_id, average_rating, num_votes) VALUES (?, ?, ?)",
            ratings
        )
        print(f"Ratings : {len(ratings)} lignes")
    
    with open(os.path.join(csv_dir, 'genres.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        genres = []
        for row in reader:
            genres.append((
                row["('mid',)"],
                row["('genre',)"]
            ))
        
        cursor.executemany(
            "INSERT OR IGNORE INTO genres (movie_id, genre) VALUES (?, ?)",
            genres
        )
        print(f"Genres : {len(genres)} lignes")
    
    cursor.execute("SELECT movie_id FROM movies")
    valid_movies = {row[0] for row in cursor.fetchall()}
    cursor.execute("SELECT person_id FROM persons")
    valid_persons = {row[0] for row in cursor.fetchall()}
    
    with open(os.path.join(csv_dir, 'directors.csv'), 'r', encoding='utf-8') as f:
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
        
        cursor.executemany(
            "INSERT OR IGNORE INTO directors (movie_id, person_id) VALUES (?, ?)",
            directors
        )
        print(f"Directors : {len(directors)} lignes ({skipped} ignorées)")
    
    with open(os.path.join(csv_dir, 'writers.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        writers = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            pid = row["('pid',)"]
            if mid in valid_movies and pid in valid_persons:
                writers.append((mid, pid, clean_value(row.get("('category',)"))))
            else:
                skipped += 1
        
        cursor.executemany(
            "INSERT OR IGNORE INTO writers (movie_id, person_id, category) VALUES (?, ?, ?)",
            writers
        )
        print(f"Writers : {len(writers)} lignes ({skipped} ignorées)")
    
    with open(os.path.join(csv_dir, 'principals.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        principals = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            pid = row["('pid',)"]
            if mid in valid_movies and pid in valid_persons:
                principals.append((
                    mid,
                    row["('ordering',)"],
                    pid,
                    clean_value(row["('category',)"]),
                    clean_value(row["('job',)"])
                ))
            else:
                skipped += 1
        
        cursor.executemany(
            "INSERT OR IGNORE INTO principals (movie_id, ordering, person_id, category, job) VALUES (?, ?, ?, ?, ?)",
            principals
        )
        print(f"Principals : {len(principals)} lignes ({skipped} ignorées)")
    
    cursor.execute("SELECT id, movie_id, person_id FROM principals")
    principal_keys = {(row[1], row[2]): row[0] for row in cursor.fetchall()}
    
    with open(os.path.join(csv_dir, 'characters.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        characters = []
        skipped = 0
        for row in reader:
            mid = row["('mid',)"]
            pid = row["('pid',)"]
            key = (mid, pid)
            if key in principal_keys:
                characters.append((
                    principal_keys[key],
                    clean_value(row["('name',)"])
                ))
            else:
                skipped += 1
        
        cursor.executemany(
            "INSERT OR IGNORE INTO characters (principal_id, character_name) VALUES (?, ?)",
            characters
        )
        print(f"Characters : {len(characters)} lignes ({skipped} ignorés)")
    
    with open(os.path.join(csv_dir, 'titles.csv'), 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        titles = []
        for row in reader:
            titles.append((
                row["('mid',)"],
                row["('ordering',)"],
                row["('title',)"],
                clean_value(row["('region',)"]),
                clean_value(row["('language',)"]),
                clean_value(row["('types',)"]),
                clean_value(row["('attributes',)"]),
                clean_value(row["('isOriginalTitle',)"])
            ))
        
        cursor.executemany(
            "INSERT OR IGNORE INTO titles (movie_id, ordering, title, region, language, types, attributes, is_original_title) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            titles
        )
        print(f"Titles : {len(titles)} lignes")
    
    conn.commit()
    conn.close()
    
    print("\nImport terminé avec succès")
    
    total = len(movies) + len(persons) + len(ratings) + len(genres) + len(directors) + len(writers) + len(principals) + len(characters) + len(titles)
    print(f"Total : {total:,} enregistrements")

if __name__ == "__main__":
    import_data()
