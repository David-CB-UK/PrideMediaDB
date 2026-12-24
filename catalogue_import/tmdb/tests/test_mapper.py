
from django.test import SimpleTestCase
from catalogue_import.tmdb.mapper import map_movie_details
from datetime import date

class TMDbMapperTests(SimpleTestCase):
    """Tests for mapping TMDb movie data."""

    def test_map_movie_details_maps_basic_fields(self):
        """Check that TMDb fields are mapped correctly."""

        data = {
            "id": 47016,
            "imdb_id": "tt0344787",
            "title": "The Absolution of Anthony",
            "original_title": "The Absolution of Anthony",
            "release_date": "1997-01-01",
            "runtime": 13,
            "original_language": "en",
            "budget": 0,
            "revenue": 0,
            "popularity": 0.431,
            "vote_average": 5.2,
            "vote_count": 12,
            "genres": [{"id": 35, "name": "Comedy"}],
            "spoken_languages": [
                {"iso_639_1": "en", "english_name": "English"}
            ],
            "production_companies": [],
            "production_countries": [],
            "poster_path": "/example-poster.jpg",
            "backdrop_path": "/example-backdrop.jpg",
        }

        result = map_movie_details(data)

        self.assertEqual(result["film_fields"]["tmdb_id"], "47016")
        self.assertEqual(result["film_fields"]["title"], "The Absolution of Anthony")
        self.assertEqual(result["film_fields"]["runtime"], 13)
        self.assertIsNone(result["film_fields"]["budget"])
        self.assertIsNone(result["film_fields"]["revenue"])
        self.assertEqual(result["genres"], [{"id": 35, "name": "Comedy"}])
        self.assertEqual(result["film_fields"]["original_language"], "en")
        self.assertEqual(result["poster_path"], "/example-poster.jpg")

    def test_map_movie_details_handles_missing_optional_fields(self):
        """Check that missing optional values receive safe defaults."""

        data = {
            "id": 12345,
            "title": "Example Film",
        }

        result = map_movie_details(data)
        film_fields = result["film_fields"]

        self.assertEqual(film_fields["tmdb_id"], "12345")
        self.assertEqual(film_fields["imdb_id"], None)
        self.assertEqual(film_fields["original_title"], "")
        self.assertEqual(film_fields["runtime"], None)
        self.assertEqual(film_fields["tagline"], "")
        self.assertEqual(film_fields["homepage"], "")
        self.assertEqual(film_fields["status"], "")
        self.assertIsNone(film_fields["budget"])
        self.assertIsNone(film_fields["revenue"])

    def test_map_movie_details_preserves_related_data(self):
        """Check that related metadata is kept separate from film fields."""

        data = {
            "id": 12345,
            "title": "Example Film",
            "genres": [{"id": 35, "name": "Comedy"}],
            "spoken_languages": [
                {"iso_639_1": "en", "english_name": "English"}
            ],
            "production_companies": [
                {"id": 10, "name": "Example Productions"}
            ],
            "production_countries": [
                {"iso_3166_1": "GB", "name": "United Kingdom"}
            ],
        }

        result = map_movie_details(data)

        self.assertEqual(len(result["genres"]), 1)
        self.assertEqual(len(result["spoken_languages"]), 1)
        self.assertEqual(len(result["production_companies"]), 1)
        self.assertEqual(len(result["production_countries"]), 1)

    def test_map_movie_details_does_not_overwrite_curated_fields(self):
        """Check that curated fields are excluded from TMDb mapping."""

        data = {
            "id": 12345,
            "title": "Example Film",
            "overview": "A TMDb synopsis.",
            "poster_path": "/example-poster.jpg",
        }

        result = map_movie_details(data)
        film_fields = result["film_fields"]

        self.assertNotIn("synopsis", film_fields)
        self.assertNotIn("featured_image", film_fields)

    def test_map_movie_details_converts_release_date(self):
        """Check that release dates are converted into date objects."""

        data = {
            "id": 12345,
            "title": "Example Film",
            "release_date": "1997-01-01",
        }

        result = map_movie_details(data)

        self.assertEqual(
            result["film_fields"]["release_date"],
            date(1997, 1, 1),
        )

    def test_map_movie_details_rejects_invalid_release_date(self):
        """Check that invalid release dates raise a ValueError."""

        data = {
            "id": 12345,
            "title": "Example Film",
            "release_date": "not-a-date",
        }

        with self.assertRaises(ValueError):
            map_movie_details(data)

    def test_map_movie_details_requires_tmdb_id(self):
        """Check that a missing TMDb ID raises a KeyError."""

        data = {
            "title": "Example Film",
        }

        with self.assertRaises(KeyError):
            map_movie_details(data)

    def test_map_movie_details_preserves_false_and_zero_values(self):
        """Check that legitimate False and zero values are preserved."""

        data = {
            "id": 12345,
            "title": "Example Film",
            "adult": False,
            "popularity": 0.0,
            "vote_average": 0.0,
            "vote_count": 0,
            "runtime": 0,
        }

        result = map_movie_details(data)
        film_fields = result["film_fields"]

        self.assertIs(film_fields["adult"], False)
        self.assertEqual(film_fields["tmdb_popularity"], 0.0)
        self.assertEqual(film_fields["tmdb_vote_average"], 0.0)
        self.assertEqual(film_fields["tmdb_vote_count"], 0)
        self.assertEqual(film_fields["runtime"], 0)