from pymongo import MongoClient

def create_indexes():
    client = MongoClient('mongodb://localhost:27017/')
    db = client['cineexplorer']
    
    print("Création des index MongoDB")
    
    db.principals.create_index([('movie_id', 1)])
    db.principals.create_index([('person_id', 1)])
    db.principals.create_index([('category', 1)])
    
    db.directors.create_index([('movie_id', 1)])
    db.directors.create_index([('person_id', 1)])
    
    db.genres.create_index([('movie_id', 1)])
    db.genres.create_index([('genre', 1)])
    
    db.characters.create_index([('principal_id', 1)])
    
    db.ratings.create_index([('num_votes', -1)])
    
    db.persons.create_index([('name', 1)])
    
    print("Index créés")
    client.close()

if __name__ == "__main__":
    create_indexes()
