from pymongo import MongoClient
import time
import json

def get_mongo_client():
    return MongoClient('mongodb://localhost:27017/')

def create_movies_complete_pipeline(mongo_db):
    print("Suppression de l'ancienne collection...")
    mongo_db.movies_complete.drop()

    print("Création avec pipeline d'agrégation...")

    pipeline = [
        {'$limit': 1000},

        {'$lookup': {'from': 'genres', 'localField': '_id', 'foreignField': 'movie_id', 'as': 'genres_array'}},
        {'$lookup': {'from': 'ratings', 'localField': '_id', 'foreignField': '_id', 'as': 'rating_array'}},
        {'$lookup': {'from': 'directors', 'localField': '_id', 'foreignField': 'movie_id', 'as': 'directors_array'}},
        {'$lookup': {'from': 'writers', 'localField': '_id', 'foreignField': 'movie_id', 'as': 'writers_array'}},
        {'$lookup': {'from': 'principals', 'localField': '_id', 'foreignField': 'movie_id', 'as': 'principals_array'}},
        {'$lookup': {'from': 'titles', 'localField': '_id', 'foreignField': 'movie_id', 'as': 'titles_array'}},

        {'$lookup': {'from': 'persons', 'localField': 'directors_array.person_id', 'foreignField': '_id', 'as': 'directors_persons'}},
        {'$lookup': {'from': 'persons', 'localField': 'writers_array.person_id', 'foreignField': '_id', 'as': 'writers_persons'}},

        {'$addFields': {
            'principals_actors': {
                '$filter': {
                    'input': '$principals_array',
                    'as': 'p',
                    'cond': {'$in': ['$$p.category', ['actor', 'actress']]}
                }
            }
        }},

        {'$lookup': {'from': 'persons', 'localField': 'principals_actors.person_id', 'foreignField': '_id', 'as': 'cast_persons'}},
        {'$lookup': {'from': 'characters', 'localField': 'principals_actors._id', 'foreignField': 'principal_id', 'as': 'characters_array'}},

        {'$project': {
            '_id': 1,
            'title': 1,
            'year': 1,
            'runtime': 1,

            'genres': '$genres_array.genre',

            'rating': {
                '$cond': [
                    {'$gt': [{'$size': '$rating_array'}, 0]},
                    {
                        'average': {'$arrayElemAt': ['$rating_array.average_rating', 0]},
                        'votes': {'$arrayElemAt': ['$rating_array.num_votes', 0]}
                    },
                    None
                ]
            },

            'directors': {
                '$map': {
                    'input': '$directors_persons',
                    'as': 'dir',
                    'in': {'person_id': '$$dir._id', 'name': '$$dir.name'}
                }
            },

            'writers_with_persons': {
                '$map': {
                    'input': '$writers_array',
                    'as': 'w',
                    'in': {
                        'person_id': '$$w.person_id',
                        'category': '$$w.category',
                        'person_data': {
                            '$arrayElemAt': [
                                {
                                    '$filter': {
                                        'input': '$writers_persons',
                                        'as': 'wp',
                                        'cond': {'$eq': ['$$wp._id', '$$w.person_id']}
                                    }
                                },
                                0
                            ]
                        }
                    }
                }
            },

            'cast': {
                '$map': {
                    'input': '$principals_actors',
                    'as': 'prin',
                    'in': {
                        'person_id': '$$prin.person_id',
                        'name': {
                            '$let': {
                                'vars': {
                                    'person': {
                                        '$arrayElemAt': [
                                            {'$filter': {
                                                'input': '$cast_persons',
                                                'as': 'cp',
                                                'cond': {'$eq': ['$$cp._id', '$$prin.person_id']}
                                            }},
                                            0
                                        ]
                                    }
                                },
                                'in': '$$person.name'
                            }
                        },
                        'characters': {
                            '$map': {
                                'input': {
                                    '$filter': {
                                        'input': '$characters_array',
                                        'as': 'ch',
                                        'cond': {'$eq': ['$$ch.principal_id', '$$prin._id']}
                                    }
                                },
                                'as': 'char',
                                'in': '$$char.character_name'
                            }
                        },
                        'ordering': '$$prin.ordering'
                    }
                }
            },

            'titles': {
                '$map': {
                    'input': '$titles_array',
                    'as': 't',
                    'in': {'region': '$$t.region', 'title': '$$t.title'}
                }
            }
        }},

        {'$project': {
            '_id': 1,
            'title': 1,
            'year': 1,
            'runtime': 1,
            'genres': 1,
            'rating': 1,
            'directors': 1,
            'writers': {
                '$map': {
                    'input': '$writers_with_persons',
                    'as': 'w',
                    'in': {
                        'person_id': '$$w.person_id',
                        'name': '$$w.person_data.name',
                        'category': '$$w.category'
                    }
                }
            },
            'cast': 1,
            'titles': 1
        }},

        {'$out': 'movies_complete'}
    ]

    start = time.time()
    mongo_db.movies.aggregate(pipeline, allowDiskUse=True)
    elapsed = time.time() - start

    count = mongo_db.movies_complete.count_documents({})
    print(f"Documents créés : {count}")
    print(f"Temps : {elapsed:.2f}s")
    print(f"Pipeline utilisé : 10 opérateurs $lookup")

    return count


def compare_performance(mongo_db):
    print("\n" + "=" * 80)
    print("COMPARAISON DE PERFORMANCES")
    print("=" * 80)

    movie_id = mongo_db.movies_complete.find_one()['_id']

    start = time.time()
    movie = mongo_db.movies_complete.find_one({'_id': movie_id})
    time_denorm = time.time() - start
    print(f"\n1 requête dénormalisée : {time_denorm*1000:.3f}ms")

    start = time.time()
    movie = mongo_db.movies.find_one({'_id': movie_id})
    rating = mongo_db.ratings.find_one({'_id': movie_id})
    genres = list(mongo_db.genres.find({'movie_id': movie_id}))
    directors = list(mongo_db.directors.find({'movie_id': movie_id}))
    principals = list(mongo_db.principals.find({'movie_id': movie_id}))
    writers = list(mongo_db.writers.find({'movie_id': movie_id}))
    titles = list(mongo_db.titles.find({'movie_id': movie_id}))
    time_flat = time.time() - start

    print(f"7 requêtes plates : {time_flat*1000:.3f}ms")
    print(f"Gain : {((time_flat - time_denorm) / time_flat * 100):.1f}%")

    flat_size = (
        mongo_db.command("collstats", "movies")["size"] +
        mongo_db.command("collstats", "ratings")["size"] +
        mongo_db.command("collstats", "genres")["size"] +
        mongo_db.command("collstats", "directors")["size"] +
        mongo_db.command("collstats", "principals")["size"] +
        mongo_db.command("collstats", "writers")["size"] +
        mongo_db.command("collstats", "characters")["size"] +
        mongo_db.command("collstats", "titles")["size"]
    )
    denorm_size = mongo_db.command("collstats", "movies_complete")["size"]

    print(f"\nTaille plates : {flat_size / 1024 / 1024:.2f} MB")
    print(f"Taille dénormalisée : {denorm_size / 1024 / 1024:.2f} MB")


def main():
    print("=" * 80)
    print("T2.4 : Documents structurés")
    print("=" * 80)

    mongo_client = get_mongo_client()
    mongo_db = mongo_client['cineexplorer']

    create_movies_complete_pipeline(mongo_db)
    compare_performance(mongo_db)

    print("\n" + "=" * 80)
    print("Exemple de document :")
    print("=" * 80)
    example = mongo_db.movies_complete.find_one()
    print(json.dumps(example, indent=2, default=str))

    mongo_client.close()


if __name__ == "__main__":
    main()
