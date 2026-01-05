from pymongo import MongoClient
import time
from typing import List, Dict, Any

def get_mongo_client():
    return MongoClient('mongodb://localhost:27017/')

def timer_decorator(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        return result, elapsed
    return wrapper

@timer_decorator
def query1_filmography(db, actor_name: str) -> List[Dict[str, Any]]:
    """
    Q1: Filmographie d'un acteur avec ses personnages
    Équivalent SQL avec JOINs multiples
    """
    pipeline = [
        {
            '$lookup': {
                'from': 'persons',
                'localField': 'person_id',
                'foreignField': '_id',
                'as': 'person'
            }
        },
        {'$unwind': '$person'},
        {'$match': {'person.name': {'$regex': actor_name, '$options': 'i'}}},
        {
            '$lookup': {
                'from': 'movies',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'movie'
            }
        },
        {'$unwind': '$movie'},
        {
            '$lookup': {
                'from': 'ratings',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'rating'
            }
        },
        {'$unwind': {'path': '$rating', 'preserveNullAndEmptyArrays': True}},
        {
            '$group': {
                '_id': '$movie._id',
                'title': {'$first': '$movie.title'},
                'year': {'$first': '$movie.year'},
                'rating': {'$first': '$rating.average_rating'}
            }
        },
        {'$sort': {'year': -1}}
    ]
    
    return list(db.principals.aggregate(pipeline))

@timer_decorator
def query2_top_films(db, genre: str, year_start: int, year_end: int, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Q2: Top N films par genre et période
    """
    pipeline = [
        {'$match': {'genre': genre}},
        {
            '$lookup': {
                'from': 'movies',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'movie'
            }
        },
        {'$unwind': '$movie'},
        {'$match': {'movie.year': {'$gte': year_start, '$lte': year_end}}},
        {
            '$lookup': {
                'from': 'ratings',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'rating'
            }
        },
        {'$unwind': '$rating'},
        {
            '$project': {
                'title': '$movie.title',
                'year': '$movie.year',
                'rating': '$rating.average_rating',
                'votes': '$rating.num_votes'
            }
        },
        {'$sort': {'rating': -1, 'votes': -1}},
        {'$limit': limit}
    ]
    
    return list(db.genres.aggregate(pipeline))

@timer_decorator
def query3_multi_roles(db) -> List[Dict[str, Any]]:
    """
    Q3: Acteurs ayant joué plusieurs personnages dans un même film
    """
    pipeline = [
        {
            '$lookup': {
                'from': 'principals',
                'localField': 'principal_id',
                'foreignField': '_id',
                'as': 'principal'
            }
        },
        {'$unwind': '$principal'},
        {
            '$group': {
                '_id': {
                    'person_id': '$principal.person_id',
                    'movie_id': '$principal.movie_id'
                },
                'num_roles': {'$sum': 1},
                'characters': {'$push': '$character_name'}
            }
        },
        {'$match': {'num_roles': {'$gt': 1}}},
        {
            '$lookup': {
                'from': 'persons',
                'localField': '_id.person_id',
                'foreignField': '_id',
                'as': 'person'
            }
        },
        {'$unwind': '$person'},
        {
            '$lookup': {
                'from': 'movies',
                'localField': '_id.movie_id',
                'foreignField': '_id',
                'as': 'movie'
            }
        },
        {'$unwind': '$movie'},
        {
            '$project': {
                'actor_name': '$person.name',
                'movie_title': '$movie.title',
                'num_roles': 1
            }
        },
        {'$sort': {'num_roles': -1}},
        {'$limit': 100}
    ]
    
    return list(db.characters.aggregate(pipeline))

@timer_decorator
def query4_collaborations(db, actor_name: str) -> List[Dict[str, Any]]:
    """
    Q4: Réalisateurs ayant travaillé avec un acteur
    """
    actor_movies_pipeline = [
        {
            '$lookup': {
                'from': 'persons',
                'localField': 'person_id',
                'foreignField': '_id',
                'as': 'person'
            }
        },
        {'$unwind': '$person'},
        {'$match': {'person.name': {'$regex': actor_name, '$options': 'i'}}},
        {'$group': {'_id': None, 'movie_ids': {'$addToSet': '$movie_id'}}}
    ]
    
    actor_movies = list(db.principals.aggregate(actor_movies_pipeline))
    
    if not actor_movies:
        return []
    
    movie_ids = actor_movies[0]['movie_ids']
    
    pipeline = [
        {'$match': {'movie_id': {'$in': movie_ids}}},
        {
            '$lookup': {
                'from': 'persons',
                'localField': 'person_id',
                'foreignField': '_id',
                'as': 'director'
            }
        },
        {'$unwind': '$director'},
        {
            '$group': {
                '_id': '$person_id',
                'director_name': {'$first': '$director.name'},
                'num_collaborations': {'$sum': 1}
            }
        },
        {'$sort': {'num_collaborations': -1}}
    ]
    
    return list(db.directors.aggregate(pipeline))

@timer_decorator
def query5_popular_genres(db, min_rating: float = 7.0, min_movies: int = 50) -> List[Dict[str, Any]]:
    """
    Q5: Genres populaires avec critères
    """
    pipeline = [
        {
            '$lookup': {
                'from': 'ratings',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'rating'
            }
        },
        {'$unwind': {'path': '$rating', 'preserveNullAndEmptyArrays': False}},
        {
            '$group': {
                '_id': '$genre',
                'num_movies': {'$sum': 1},
                'avg_rating': {'$avg': '$rating.average_rating'},
                'total_votes': {'$sum': '$rating.num_votes'}
            }
        },
        {
            '$match': {
                'num_movies': {'$gt': min_movies},
                'avg_rating': {'$gt': min_rating}
            }
        },
        {'$sort': {'avg_rating': -1}}
    ]
    
    return list(db.genres.aggregate(pipeline))

@timer_decorator
def query6_career_evolution(db, actor_name: str) -> List[Dict[str, Any]]:
    """
    Q6: Évolution de carrière par décennie
    """
    pipeline = [
        {
            '$lookup': {
                'from': 'persons',
                'localField': 'person_id',
                'foreignField': '_id',
                'as': 'person'
            }
        },
        {'$unwind': '$person'},
        {'$match': {'person.name': {'$regex': actor_name, '$options': 'i'}}},
        {
            '$lookup': {
                'from': 'movies',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'movie'
            }
        },
        {'$unwind': '$movie'},
        {'$match': {'movie.year': {'$ne': None}}},
        {
            '$lookup': {
                'from': 'ratings',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'rating'
            }
        },
        {'$unwind': {'path': '$rating', 'preserveNullAndEmptyArrays': True}},
        {
            '$addFields': {
                'decade': {
                    '$multiply': [
                        {'$floor': {'$divide': ['$movie.year', 10]}},
                        10
                    ]
                }
            }
        },
        {
            '$group': {
                '_id': '$decade',
                'num_movies': {'$sum': 1},
                'avg_rating': {'$avg': '$rating.average_rating'}
            }
        },
        {'$sort': {'_id': 1}}
    ]
    
    return list(db.principals.aggregate(pipeline))

@timer_decorator
def query7_ranking_by_genre(db, top_n: int = 3) -> List[Dict[str, Any]]:
    """
    Q7: Classement des films par genre
    """
    pipeline = [
        {
            '$lookup': {
                'from': 'movies',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'movie'
            }
        },
        {'$unwind': '$movie'},
        {
            '$lookup': {
                'from': 'ratings',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'rating'
            }
        },
        {'$unwind': '$rating'},
        {'$sort': {'rating.average_rating': -1}},
        {
            '$group': {
                '_id': '$genre',
                'movies': {
                    '$push': {
                        'title': '$movie.title',
                        'year': '$movie.year',
                        'rating': '$rating.average_rating'
                    }
                }
            }
        },
        {
            '$project': {
                'genre': '$_id',
                'top_movies': {'$slice': ['$movies', top_n]}
            }
        },
        {'$sort': {'genre': 1}},
        {'$limit': 25}
    ]
    
    return list(db.genres.aggregate(pipeline))

@timer_decorator
def query8_career_boost(db, min_votes: int = 200000) -> List[Dict[str, Any]]:
    """
    Q8: Carrières propulsées par un film à succès
    """
    pipeline = [
        {
            '$lookup': {
                'from': 'ratings',
                'localField': 'movie_id',
                'foreignField': '_id',
                'as': 'rating'
            }
        },
        {'$unwind': '$rating'},
        {'$match': {'rating.num_votes': {'$gt': min_votes}}},
        {
            '$lookup': {
                'from': 'persons',
                'localField': 'person_id',
                'foreignField': '_id',
                'as': 'person'
            }
        },
        {'$unwind': '$person'},
        {
            '$group': {
                '_id': '$person_id',
                'name': {'$first': '$person.name'},
                'num_breakout_films': {'$sum': 1}
            }
        },
        {'$match': {'num_breakout_films': {'$gte': 2}}},
        {'$sort': {'num_breakout_films': -1}},
        {'$limit': 50}
    ]
    
    return list(db.principals.aggregate(pipeline))

@timer_decorator
def query9_actor_director_network(db, min_collaborations: int = 5) -> List[Dict[str, Any]]:
    """
    Q9: Réseau de collaborations acteur-réalisateur
    """
    pipeline = [
        {'$match': {'category': {'$in': ['actor', 'actress']}}},
        {
            '$lookup': {
                'from': 'directors',
                'localField': 'movie_id',
                'foreignField': 'movie_id',
                'as': 'directors'
            }
        },
        {'$unwind': '$directors'},
        {
            '$group': {
                '_id': {
                    'actor_id': '$person_id',
                    'director_id': '$directors.person_id'
                },
                'num_films': {'$sum': 1}
            }
        },
        {'$match': {'num_films': {'$gte': min_collaborations}}},
        {
            '$lookup': {
                'from': 'persons',
                'localField': '_id.actor_id',
                'foreignField': '_id',
                'as': 'actor'
            }
        },
        {'$unwind': '$actor'},
        {
            '$lookup': {
                'from': 'persons',
                'localField': '_id.director_id',
                'foreignField': '_id',
                'as': 'director'
            }
        },
        {'$unwind': '$director'},
        {
            '$project': {
                'actor_name': '$actor.name',
                'director_name': '$director.name',
                'num_films': 1
            }
        },
        {'$sort': {'num_films': -1}},
        {'$limit': 30}
    ]
    
    return list(db.principals.aggregate(pipeline))

def main():
    client = get_mongo_client()
    db = client['cineexplorer']
    
    print("Exécution des 9 requêtes MongoDB")
    print("=" * 80)
    
    results, time1 = query1_filmography(db, 'Chaplin')
    print(f"[Q1] Filmographie: {len(results)} résultats en {time1:.3f}s")
    
    results, time2 = query2_top_films(db, 'Drama', 1920, 1930)
    print(f"[Q2] Top films: {len(results)} résultats en {time2:.3f}s")
    
    results, time3 = query3_multi_roles(db)
    print(f"[Q3] Multi-rôles: {len(results)} résultats en {time3:.3f}s")
    
    results, time4 = query4_collaborations(db, 'Chaplin')
    print(f"[Q4] Collaborations: {len(results)} résultats en {time4:.3f}s")
    
    results, time5 = query5_popular_genres(db)
    print(f"[Q5] Genres populaires: {len(results)} résultats en {time5:.3f}s")
    
    results, time6 = query6_career_evolution(db, 'Chaplin')
    print(f"[Q6] Évolution carrière: {len(results)} résultats en {time6:.3f}s")
    
    results, time7 = query7_ranking_by_genre(db)
    print(f"[Q7] Classement: {len(results)} résultats en {time7:.3f}s")
    
    results, time8 = query8_career_boost(db)
    print(f"[Q8] Carrières propulsées: {len(results)} résultats en {time8:.3f}s")
    
    results, time9 = query9_actor_director_network(db)
    print(f"[Q9] Réseau: {len(results)} résultats en {time9:.3f}s")
    
    total_time = time1 + time2 + time3 + time4 + time5 + time6 + time7 + time8 + time9
    print("=" * 80)
    print(f"TEMPS TOTAL MongoDB: {total_time:.3f}s")
    print()
    print("Comparaison avec SQLite (sans index):")
    print("SQLite: 399.686s")
    print(f"MongoDB: {total_time:.3f}s")
    print(f"Gain: {((399.686 - total_time) / 399.686 * 100):.1f}%")
    
    client.close()

if __name__ == "__main__":
    main()
