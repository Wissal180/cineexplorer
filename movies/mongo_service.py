from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017,localhost:27018,localhost:27019/?replicaSet=rs0')
db = client['cineexplorer']

def get_movies_count():
    return db.movies.count_documents({})

def get_replica_status():
    status = client.admin.command('replSetGetStatus')
    members = []
    for m in status['members']:
        members.append({
            'host': m['name'],
            'state': m['stateStr']
        })
    return members

def get_movie_detail(movie_id):
    return db.movies_complete.find_one({'_id': movie_id})

def get_similar_movies(movie_id, genres, limit=4):
    if not genres:
        return []
    results = list(db.movies_complete.find(
        {'_id': {'$ne': movie_id}, 'genres': {'$in': genres}},
        {'_id': 1, 'title': 1, 'year': 1}
    ).limit(limit))
    
    for r in results:
        r['id'] = r.pop('_id')
    
    return results
