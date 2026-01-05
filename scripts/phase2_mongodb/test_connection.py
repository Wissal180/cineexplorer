from pymongo import MongoClient
from datetime import datetime

def test_connection():
    try:
        client = MongoClient('mongodb://localhost:27017/')
        
        client.admin.command('ping')
        print("Connexion à MongoDB réussie")
        
        server_info = client.server_info()
        print(f"Version MongoDB: {server_info['version']}")
        
        db = client['test_cineexplorer']
        test_collection = db['test']
        
        test_doc = {
            'message': 'Test CineExplorer',
            'timestamp': datetime.now()
        }
        result = test_collection.insert_one(test_doc)
        print(f"Document inséré avec ID: {result.inserted_id}")
        
        retrieved = test_collection.find_one({'_id': result.inserted_id})
        print(f"Document récupéré: {retrieved['message']}")
        
        client.drop_database('test_cineexplorer')
        print("Base de test supprimée")
        
        client.close()
        print("Test de connexion terminé")
        
    except Exception as e:
        print(f"Erreur de connexion: {e}")

if __name__ == "__main__":
    test_connection()
