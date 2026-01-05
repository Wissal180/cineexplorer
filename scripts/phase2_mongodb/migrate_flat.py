import sqlite3
from pymongo import MongoClient
from datetime import datetime
import time

def get_sqlite_connection():
    return sqlite3.connect('../../data/imdb.db')

def get_mongo_client():
    return MongoClient('mongodb://localhost:27017/')

def migrate_table(sqlite_conn, mongo_db, table_name, primary_key):
    cursor = sqlite_conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name}")
    
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    
    if not rows:
        print(f"Table {table_name}: aucune donnée")
        return 0
    
    documents = []
    for row in rows:
        doc = {}
        for i, col in enumerate(columns):
            value = row[i]
            if col == primary_key:
                doc['_id'] = value
            else:
                doc[col] = value
        documents.append(doc)
    
    collection = mongo_db[table_name]
    collection.drop()
    collection.insert_many(documents)
    
    count = collection.count_documents({})
    print(f"Table {table_name}: {count} documents insérés")
    
    return count

def main():
    print("Début de la migration SQLite vers MongoDB")
    print("=" * 60)
    
    start_time = time.time()
    
    sqlite_conn = get_sqlite_connection()
    mongo_client = get_mongo_client()
    mongo_db = mongo_client['cineexplorer']
    
    tables_config = [
        ('movies', 'movie_id'),
        ('persons', 'person_id'),
        ('ratings', 'movie_id'),
        ('genres', 'id'),
        ('directors', 'id'),
        ('writers', 'id'),
        ('principals', 'id'),
        ('characters', 'id'),
        ('titles', 'id')
    ]
    
    total_documents = 0
    
    for table_name, primary_key in tables_config:
        count = migrate_table(sqlite_conn, mongo_db, table_name, primary_key)
        total_documents += count
    
    elapsed_time = time.time() - start_time
    
    print("=" * 60)
    print(f"Total de documents migrés: {total_documents:,}")
    print(f"Temps de migration: {elapsed_time:.2f} secondes")
    print("Migration terminée avec succès")
    
    sqlite_conn.close()
    mongo_client.close()

if __name__ == "__main__":
    main()
