#!/usr/bin/env python3
"""
Script de création du schéma relationnel SQLite pour IMDB
Phase 1 - T1.1
"""

import sqlite3
from pathlib import Path

def create_schema(db_path: str = '../../data/imdb.db'):
    """Crée le schéma relationnel normalisé (3NF)"""
    
    # Supprimer la base existante si elle existe
    db_file = Path(db_path)
    if db_file.exists():
        print(f"⚠ Suppression de la base existante")
        db_file.unlink()
    
    # Créer la connexion
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"✓ Connexion établie à: {db_path}")
    print("Création du schéma...\n")
    
    # TABLE 1: movies
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            movie_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            year INTEGER,
            runtime INTEGER
        )
    """)
    print("✓ Table 'movies' créée")
    
    # TABLE 2: persons
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS persons (
            person_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            birth_year INTEGER,
            death_year INTEGER
        )
    """)
    print("✓ Table 'persons' créée")
    
    # TABLE 3: ratings
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            movie_id TEXT PRIMARY KEY,
            average_rating REAL NOT NULL,
            num_votes INTEGER NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
        )
    """)
    print("✓ Table 'ratings' créée")
    
    # TABLE 4: genres
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            genre TEXT NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
        )
    """)
    print("✓ Table 'genres' créée")
    
    # TABLE 5: directors
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS directors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            person_id TEXT NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
            FOREIGN KEY (person_id) REFERENCES persons(person_id)
        )
    """)
    print("✓ Table 'directors' créée")
    
    # TABLE 6: writers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS writers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            person_id TEXT NOT NULL,
            category TEXT,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
            FOREIGN KEY (person_id) REFERENCES persons(person_id)
        )
    """)
    print("✓ Table 'writers' créée")
    
    # TABLE 7: principals
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS principals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            person_id TEXT NOT NULL,
            ordering INTEGER NOT NULL,
            category TEXT,
            job TEXT,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
            FOREIGN KEY (person_id) REFERENCES persons(person_id)
        )
    """)
    print("✓ Table 'principals' créée")
    
    # TABLE 8: characters
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS characters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            principal_id INTEGER NOT NULL,
            character_name TEXT NOT NULL,
            FOREIGN KEY (principal_id) REFERENCES principals(id)
        )
    """)
    print("✓ Table 'characters' créée")
    
    # TABLE 9: titles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS titles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id TEXT NOT NULL,
            title TEXT NOT NULL,
            region TEXT,
            language TEXT,
            is_original INTEGER DEFAULT 0,
            FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
        )
    """)
    print("✓ Table 'titles' créée")
    
    # Valider
    conn.commit()
    conn.close()
    
    print(f"\n✅ Schéma créé avec succès!")
    print(f"📁 Base de données: {db_path}")
    print("📊 9 tables créées")

if __name__ == "__main__":
    create_schema()
