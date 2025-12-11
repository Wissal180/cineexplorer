#!/usr/bin/env python3
"""
Script de création du schéma de la base de données IMDB
"""

import sqlite3

def create_schema(db_path='../../data/imdb.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            movie_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            year INTEGER,
            runtime INTEGER,
            CHECK (year >= 1800 AND year <= 2100),
            CHECK (runtime > 0)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS persons (
            person_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            birth_year INTEGER,
            death_year INTEGER,
            CHECK (birth_year >= 1800),
            CHECK (death_year >= birth_year)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            movie_id TEXT PRIMARY KEY,
            average_rating REAL NOT NULL,
            num_votes INTEGER NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
            CHECK (average_rating >= 0 AND average_rating <= 10),
            CHECK (num_votes >= 0)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            genre TEXT NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS directors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            person_id TEXT NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
            FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS writers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            person_id TEXT NOT NULL,
            category TEXT,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
            FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS principals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            ordering INTEGER NOT NULL,
            person_id TEXT NOT NULL,
            category TEXT,
            job TEXT,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
            FOREIGN KEY (person_id) REFERENCES persons(person_id) ON DELETE CASCADE,
            CHECK (ordering > 0)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS characters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            principal_id INTEGER NOT NULL,
            character_name TEXT,
            FOREIGN KEY (principal_id) REFERENCES principals(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS titles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            ordering INTEGER NOT NULL,
            title TEXT NOT NULL,
            region TEXT,
            language TEXT,
            types TEXT,
            attributes TEXT,
            is_original_title INTEGER,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE
        )
    """)
    
    conn.commit()
    conn.close()
    
    print("Schema créé")
    print("9 tables créées")

if __name__ == "__main__":
    create_schema()
