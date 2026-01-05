from pymongo import MongoClient
import sqlite3

client = MongoClient('mongodb://localhost:27017,localhost:27018,localhost:27019/?replicaSet=rs0')
mongo_db = client['cineexplorer']

sqlite_conn = sqlite3.connect('/mnt/c/Users/user/Desktop/cineexplorer/data/imdb.db')
sqlite_conn.row_factory = sqlite3.Row

tables = ['movies', 'persons', 'ratings', 'genres', 'directors', 'writers', 'principals', 'characters', 'titles']

print("Import des données")
for table in tables:
    cursor = sqlite_conn.execute(f"SELECT * FROM {table}")
    rows = [dict(row) for row in cursor.fetchall()]
    
    if rows:
        for row in rows:
            if 'movie_id' in row and table == 'movies':
                row['_id'] = row.pop('movie_id')
            elif 'person_id' in row and table == 'persons':
                row['_id'] = row.pop('person_id')
        
        mongo_db[table].insert_many(rows)
        print(f"{table}: {len(rows)} docs")

print("Terminé")
client.close()
sqlite_conn.close()
