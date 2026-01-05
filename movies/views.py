from django.shortcuts import render
from . import sqlite_service, mongo_service

def home(request):
    context = {
        'stats': {
            'total_movies': sqlite_service.get_movies_count(),
            'total_actors': sqlite_service.get_actors_count(),
            'total_directors': sqlite_service.get_directors_count()
        },
        'top_movies': sqlite_service.get_top_movies(10),
        'recent_movies': sqlite_service.get_recent_movies(8)
    }
    return render(request, 'movies/home.html', context)

def movie_list(request):
    genre = request.GET.get('genre', '')
    year_min = request.GET.get('year_min', '')
    year_max = request.GET.get('year_max', '')
    rating_min = request.GET.get('rating_min', '')
    sort = request.GET.get('sort', 'title')
    page = int(request.GET.get('page', 1))
    
    movies, total_pages = sqlite_service.get_movies_filtered(
        genre=genre,
        year_min=year_min,
        year_max=year_max,
        rating_min=rating_min,
        sort=sort,
        page=page
    )
    
    genres = sqlite_service.get_all_genres()
    
    query_params = []
    if genre: query_params.append(f'genre={genre}')
    if year_min: query_params.append(f'year_min={year_min}')
    if year_max: query_params.append(f'year_max={year_max}')
    if rating_min: query_params.append(f'rating_min={rating_min}')
    if sort: query_params.append(f'sort={sort}')
    
    context = {
        'movies': movies,
        'genres': genres,
        'selected_genre': genre,
        'year_min': year_min,
        'year_max': year_max,
        'rating_min': rating_min,
        'sort': sort,
        'page': page,
        'total_pages': total_pages,
        'query_string': '&'.join(query_params)
    }
    return render(request, 'movies/list.html', context)
def movie_detail(request, movie_id):
    movie = mongo_service.get_movie_detail(movie_id)
    similar_movies = mongo_service.get_similar_movies(movie_id, movie.get('genres', []))
    
    context = {
        'movie': movie,
        'similar_movies': similar_movies
    }
    return render(request, 'movies/detail.html', context)
def search(request):
    query = request.GET.get('q', '')
    
    if query:
        movies = sqlite_service.search_movies(query)
        persons = sqlite_service.search_persons(query)
    else:
        movies = []
        persons = []
    
    context = {
        'query': query,
        'movies': movies,
        'persons': persons
    }
    return render(request, 'movies/search.html', context)
def stats(request):
    import json
    
    genre_data = sqlite_service.get_genre_stats()
    decade_data = sqlite_service.get_decade_stats()
    rating_data = sqlite_service.get_rating_distribution()
    actor_data = sqlite_service.get_top_actors()
    
    context = {
        'genre_labels': json.dumps([g['genre'] for g in genre_data]),
        'genre_counts': json.dumps([g['count'] for g in genre_data]),
        'decade_labels': json.dumps([d['decade'] for d in decade_data]),
        'decade_counts': json.dumps([d['count'] for d in decade_data]),
        'rating_labels': json.dumps([r['rating'] for r in rating_data]),
        'rating_counts': json.dumps([r['count'] for r in rating_data]),
        'actor_names': json.dumps([a['name'] for a in actor_data]),
        'actor_counts': json.dumps([a['count'] for a in actor_data])
    }
    return render(request, 'movies/stats.html', context)
