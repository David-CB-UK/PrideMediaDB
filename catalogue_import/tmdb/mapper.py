from datetime import date


def map_movie_details(data):
    """Map TMDb movie details into a PrideMediaDB data structure."""

    film_fields = {
        "tmdb_id": str(data["id"]),
        "imdb_id": data.get("imdb_id") or None,
        "title": data.get("title", ""),
        "original_title": data.get("original_title") or "",
        "release_date": (date.fromisoformat(data["release_date"]) if data.get("release_date") else None),
        "runtime": data.get("runtime"),
        "tagline": data.get("tagline") or "",
        "original_language": data.get("original_language") or None,
        "tmdb_popularity": data.get("popularity"),
        "tmdb_vote_average": data.get("vote_average"),
        "tmdb_vote_count": data.get("vote_count"),
        "budget": data.get("budget") or None,
        "revenue": data.get("revenue") or None,
        "homepage": data.get("homepage") or "",
        "status": data.get("status") or "",
        "adult": data.get("adult"),
    }

    return {
        "film_fields": film_fields,
        "genres": data.get("genres", []),
        "spoken_languages": data.get("spoken_languages", []),
        "production_companies": data.get("production_companies", []),
        "production_countries": data.get("production_countries", []),
        "poster_path": data.get("poster_path"),
        "backdrop_path": data.get("backdrop_path"),
    }
