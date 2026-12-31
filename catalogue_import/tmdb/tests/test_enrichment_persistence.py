"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

from datetime import date
from unittest.mock import Mock
from django.test import TestCase
from films.models import (
    Country,
    Film,
    FilmArtwork,
    Genre,
    Language,
    ProductionCompany,
)

from catalogue_import.tmdb.enrichment import TMDbEnrichmentService


class TMDbEnrichmentPersistenceTests(TestCase):
    """Test saving TMDb metadata without damaging curated catalogue data."""

    def setUp(self):
        self.client = Mock()
        self.service = TMDbEnrichmentService(client=self.client)

        self.film = Film.objects.create(
            title="My Curated Film Title",
            original_title="",
            release_year=2020,
            synopsis="My carefully researched synopsis.",
            needs_enrichment=True,
            imdb_id="tt1234567",
        )

    def test_saves_tmdb_metadata_and_preserves_curated_fields(self):
        metadata = {
            "film_fields": {
                "tmdb_id": "12345",
                "title": "TMDb Alternative Title",
                "original_title": "Original Film Title",
                "release_date": date(2020, 5, 10),
                "runtime": 95,
                "tagline": "A test tagline",
                "original_language": "en",
                "tmdb_popularity": 12.5,
                "tmdb_vote_average": 7.2,
                "tmdb_vote_count": 100,
                "budget": 100000,
                "revenue": 500000,
                "homepage": "https://example.com",
                "status": "Released",
                "adult": False,
            },
            "genres": [{"id": 35, "name": "Comedy"}],
            "spoken_languages": [
                {
                    "iso_639_1": "en",
                    "english_name": "English",
                    "name": "English",
                }
            ],
            "production_countries": [
                {"iso_3166_1": "GB", "name": "United Kingdom"}
            ],
            "production_companies": [
                {
                    "id": 10,
                    "name": "Example Productions",
                    "origin_country": "GB",
                }
            ],
        }

        united_kingdom = Country.objects.create(
            name="United Kingdom",
            code="UK",
        )

        self.service.save_movie_metadata(self.film, metadata)

        self.film.refresh_from_db()

        self.assertEqual(self.film.title, "My Curated Film Title")
        self.assertEqual(
            self.film.synopsis,
            "My carefully researched synopsis.",
        )
        self.assertEqual(self.film.tmdb_id, "12345")
        self.assertEqual(self.film.release_year, 2020)
        self.assertEqual(self.film.release_date, date(2020, 5, 10))
        self.assertEqual(self.film.runtime, 95)
        self.assertEqual(self.film.original_title, "Original Film Title")
        self.assertEqual(self.film.original_language.code, "en")
        self.assertTrue(self.film.needs_enrichment)

        self.assertEqual(self.film.genres.count(), 1)
        self.assertEqual(self.film.spoken_languages.count(), 1)
        self.assertEqual(self.film.countries.count(), 1)
        self.assertEqual(self.film.production_companies.count(), 1)

        company = self.film.production_companies.get()
        self.assertEqual(company.origin_country, united_kingdom)
        self.assertEqual(
            Country.objects.filter(name="United Kingdom").count(),
            1,
        )

    def test_does_not_overwrite_existing_catalogue_metadata(self):
        self.film.original_title = "Existing Original Title"
        self.film.release_date = date(2020, 1, 1)
        self.film.runtime = 80
        self.film.tagline = "Existing tagline"
        self.film.save()

        metadata = {
            "film_fields": {
                "tmdb_id": "12345",
                "original_title": "Different Original Title",
                "release_date": date(2021, 1, 1),
                "runtime": 120,
                "tagline": "Different tagline",
                "original_language": None,
            },
        }

        self.service.save_movie_metadata(self.film, metadata)
        self.film.refresh_from_db()

        self.assertEqual(self.film.original_title, "Existing Original Title")
        self.assertEqual(self.film.release_date, date(2020, 1, 1))
        self.assertEqual(self.film.runtime, 80)
        self.assertEqual(self.film.tagline, "Existing tagline")

    def test_creates_original_language_when_spoken_languages_are_empty(self):
        metadata = {
            "film_fields": {
                "tmdb_id": "264042",
                "original_language": "en",
            },
            "spoken_languages": [],
        }

        self.client.get_languages.return_value = [
            {
                "iso_639_1": "en",
                "english_name": "English",
                "name": "English",
            }
        ]

        self.service.save_movie_metadata(self.film, metadata)

        self.film.refresh_from_db()

        english = Language.objects.get(code="en")

        self.assertEqual(english.name, "English")
        self.assertEqual(self.film.original_language, english)
        self.client.get_languages.assert_called_once_with()

    def test_caches_tmdb_language_reference_list(self):
        metadata = {
            "film_fields": {
                "tmdb_id": "12345",
                "original_language": "en",
            },
            "spoken_languages": [],
        }

        self.client.get_languages.return_value = [
            {
                "iso_639_1": "en",
                "english_name": "English",
                "name": "English",
            }
        ]

        self.service.save_movie_metadata(self.film, metadata)

        second_film = Film.objects.create(
            title="Second Test Film",
            imdb_id="tt7654321",
        )

        second_metadata = {
            "film_fields": {
                "tmdb_id": "54321",
                "original_language": "en",
            },
            "spoken_languages": [],
        }

        self.service.save_movie_metadata(second_film, second_metadata)

        self.client.get_languages.assert_called_once_with()

    def test_saves_tmdb_posters_and_backdrops(self):
        """Check that TMDb artwork references are saved against the film."""

        artwork_data = {
            "posters": [
                {
                    "file_path": "/poster-1.jpg",
                    "width": 1000,
                    "height": 1500,
                },
                {
                    "file_path": "/poster-2.jpg",
                    "width": 1000,
                    "height": 1500,
                },
            ],
            "backdrops": [
                {
                    "file_path": "/backdrop.jpg",
                    "width": 1920,
                    "height": 1080,
                },
            ],
        }

        self.service.save_movie_artwork(self.film, artwork_data)

        self.assertEqual(
            FilmArtwork.objects.filter(film=self.film).count(),
            3,
        )

        poster = FilmArtwork.objects.get(
            film=self.film,
            source_reference="/poster-1.jpg",
        )

        backdrop = FilmArtwork.objects.get(
            film=self.film,
            source_reference="/backdrop.jpg",
        )

        self.assertEqual(poster.artwork_type, "poster")
        self.assertEqual(poster.source_provider, "tmdb")
        self.assertEqual(backdrop.artwork_type, "backdrop")
        self.assertEqual(backdrop.source_provider, "tmdb")

        # Artwork is recorded, but has not yet been uploaded to Cloudinary.
        self.assertFalse(poster.image)
        self.assertFalse(backdrop.image)

        # Recording alternatives must not select or display them.
        self.assertFalse(poster.is_selected)
        self.assertFalse(backdrop.is_selected)

        self.film.refresh_from_db()

        self.assertEqual(
            self.film.featured_image_source,
            Film.FeaturedImageSource.PLACEHOLDER,
        )

    def test_saving_existing_tmdb_artwork_does_not_create_duplicates(self):
        """Check that repeated enrichment reuses existing artwork records."""

        existing_artwork = FilmArtwork.objects.create(
            film=self.film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg",
            image="film-artwork/existing-poster",
            is_selected=True,
        )

        artwork_data = {
            "posters": [
                {"file_path": "/poster.jpg"},
            ],
            "backdrops": [],
        }

        self.service.save_movie_artwork(self.film, artwork_data)
        self.service.save_movie_artwork(self.film, artwork_data)

        self.assertEqual(
            FilmArtwork.objects.filter(
                film=self.film,
                source_provider="tmdb",
                source_reference="/poster.jpg",
            ).count(),
            1,
        )

        existing_artwork.refresh_from_db()

        # Existing Cloudinary artwork and selection must be preserved.
        self.assertEqual(
            existing_artwork.image.public_id,
            "film-artwork/existing-poster",
        )
        self.assertTrue(existing_artwork.is_selected)

    def test_saves_tmdb_artwork_selection_metadata(self):
        """Check that useful image details are saved for poster selection."""

        artwork_data = {
            "posters": [
                {
                    "file_path": "/poster.jpg",
                    "width": 1000,
                    "height": 1500,
                    "iso_639_1": "en",
                    "vote_average": 7.8,
                    "vote_count": 45,
                }
            ],
            "backdrops": [],
        }

        self.service.save_movie_artwork(self.film, artwork_data)

        poster = FilmArtwork.objects.get(
            film=self.film,
            source_reference="/poster.jpg",
        )

        self.assertEqual(poster.width, 1000)
        self.assertEqual(poster.height, 1500)
        self.assertEqual(poster.language_code, "en")
        self.assertEqual(poster.source_rating, 7.8)
        self.assertEqual(poster.source_rating_count, 45)