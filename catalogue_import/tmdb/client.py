import os

import requests


class TMDbClient:
    """Handles requests to The Movie Database API."""

    BASE_URL = "https://api.themoviedb.org/3"

    def __init__(self):
        """Initialise the TMDb API client."""

        self.token = os.getenv("TMDB_API_READ_ACCESS_TOKEN")

        if not self.token:
            raise ValueError("TMDb API token is not configured.")

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "accept": "application/json",
        })

    def get(self, endpoint, params=None):
        """Send a GET request and return the JSON response."""

        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"

        response = self.session.get(
            url,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

        return response.json()

    def find_by_imdb_id(self, imdb_id):
        """Find a movie using its IMDb ID."""

        data = self.get(
            f"find/{imdb_id}",
            params={"external_source": "imdb_id"},
        )

        return data.get("movie_results", [])

    def get_movie_details(self, tmdb_id):
        """Retrieve detailed movie information from TMDb."""

        return self.get(f"movie/{tmdb_id}")

    def get_movie_images(self, tmdb_id):
        """Retrieve a film's available posters, backdrops and other artwork from TMDb."""

        return self.get(f"movie/{tmdb_id}/images")

    def get_languages(self):
        """Retrieve TMDb's supported language reference list."""

        return self.get("configuration/languages")