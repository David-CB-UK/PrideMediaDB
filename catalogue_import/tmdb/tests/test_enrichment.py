"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""


from unittest.mock import Mock
from django.test import SimpleTestCase
from catalogue_import.tmdb.enrichment import TMDbEnrichmentService


class TMDbEnrichmentServiceTests(SimpleTestCase):
    """Tests for safely matching films to TMDb records."""

    def setUp(self):
        self.client = Mock()
        self.service = TMDbEnrichmentService(client=self.client)

    def test_uses_existing_tmdb_id(self):
        film = Mock(tmdb_id="123", imdb_id="tt1234567")

        result = self.service.find_tmdb_record(film)

        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["tmdb_id"], "123")
        self.client.find_by_imdb_id.assert_not_called()

    def test_rejects_film_without_identifiers(self):
        film = Mock(tmdb_id=None, imdb_id=None)

        result = self.service.find_tmdb_record(film)

        self.assertEqual(result["status"], "unmatched")
        self.client.find_by_imdb_id.assert_not_called()

    def test_returns_unmatched_when_no_results(self):
        self.client.find_by_imdb_id.return_value = []
        film = Mock(tmdb_id=None, imdb_id="tt1234567")

        result = self.service.find_tmdb_record(film)

        self.assertEqual(result["status"], "unmatched")

    def test_returns_ambiguous_for_multiple_results(self):
        self.client.find_by_imdb_id.return_value = [
            {"id": 123},
            {"id": 456},
        ]
        film = Mock(tmdb_id=None, imdb_id="tt1234567")

        result = self.service.find_tmdb_record(film)

        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(len(result["matches"]), 2)

    def test_matches_single_result(self):
        self.client.find_by_imdb_id.return_value = [{"id": 123}]
        film = Mock(tmdb_id=None, imdb_id="tt1234567")

        result = self.service.find_tmdb_record(film)

        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["tmdb_id"], "123")

    def test_retrieves_and_maps_movie_metadata(self):
        film = Mock(tmdb_id="123", imdb_id="tt1234567")
        details = {
            "id": 123,
            "title": "Test Film",
            "original_title": "Test Film",
            "release_date": "2020-01-01",
            "runtime": 90,
            "genres": [],
            "spoken_languages": [],
            "production_companies": [],
            "production_countries": [],
        }
        self.client.get_movie_details.return_value = details

        result = self.service.retrieve_movie_metadata(film)

        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["tmdb_id"], "123")
        self.assertEqual(
            result["metadata"]["film_fields"]["title"],
            "Test Film",
        )
        self.client.get_movie_details.assert_called_once_with("123")

    def test_retrieves_movie_artwork(self):
        """Check that available posters and backdrops are retrieved from TMDb."""

        film = Mock(tmdb_id="123", imdb_id="tt1234567")

        self.client.get_movie_details.return_value = {
            "id": 123,
            "title": "Test Film",
            "original_title": "Test Film",
            "release_date": "2020-01-01",
            "runtime": 90,
            "genres": [],
            "spoken_languages": [],
            "production_companies": [],
            "production_countries": [],
        }

        expected_artwork = {
            "posters": [
                {"file_path": "/poster.jpg", "width": 1000, "height": 1500}
            ],
            "backdrops": [
                {"file_path": "/backdrop.jpg", "width": 1920, "height": 1080}
            ],
        }

        self.client.get_movie_images.return_value = expected_artwork

        result = self.service.retrieve_movie_metadata(film)

        self.assertEqual(result["status"], "ready")
        self.assertEqual(
            result["artwork"]["status"],
            "ready"
        )
        self.assertEqual(
            result["artwork"]["data"],
            expected_artwork
        )

        self.client.get_movie_images.assert_called_once_with("123")

    def test_artwork_request_failure_does_not_prevent_metadata_retrieval(self):
        """Check that a failed artwork request does not stop film enrichment."""

        film = Mock(tmdb_id="123", imdb_id="tt1234567")

        self.client.get_movie_details.return_value = {
            "id": 123,
            "title": "Test Film",
            "original_title": "Test Film",
            "release_date": "2020-01-01",
            "runtime": 90,
            "genres": [],
            "spoken_languages": [],
            "production_companies": [],
            "production_countries": [],
        }

        self.client.get_movie_images.side_effect = Exception(
            "Artwork API unavailable"
        )

        result = self.service.retrieve_movie_metadata(film)

        self.assertEqual(result["status"], "ready")
        self.assertEqual(
            result["metadata"]["film_fields"]["title"],
            "Test Film"
        )
        self.assertEqual(
            result["artwork"]["status"],
            "error"
        )
        self.assertIn(
            "Artwork API unavailable",
            result["artwork"]["reason"]
        )

    def test_does_not_retrieve_details_when_unmatched(self):
        film = Mock(tmdb_id=None, imdb_id=None)

        result = self.service.retrieve_movie_metadata(film)

        self.assertEqual(result["status"], "unmatched")
        self.client.get_movie_details.assert_not_called()

    def test_returns_error_when_api_request_fails(self):
        film = Mock(tmdb_id="123", imdb_id="tt1234567")
        self.client.get_movie_details.side_effect = Exception("API unavailable")

        result = self.service.retrieve_movie_metadata(film)

        self.assertEqual(result["status"], "error")
        self.assertIn("API unavailable", result["reason"])

    def test_returns_error_when_metadata_mapping_fails(self):
        film = Mock(tmdb_id="123", imdb_id="tt1234567")
        self.client.get_movie_details.return_value = {
            "id": 123,
            "release_date": "not-a-date",
        }

        result = self.service.retrieve_movie_metadata(film)

        self.assertEqual(result["status"], "error")
        self.assertIn("Unable to map", result["reason"])

    def test_enrich_film_saves_successful_metadata(self):
        film = Mock(pk=42)

        metadata = {"film_fields": {"tmdb_id": "123"}}

        self.service.retrieve_movie_metadata = Mock(
            return_value={
                "status": "ready",
                "tmdb_id": "123",
                "metadata": metadata,
            }
        )

        self.service.save_movie_metadata = Mock()

        result = self.service.enrich_film(film)

        self.service.save_movie_metadata.assert_called_once_with(
            film,
            metadata,
        )
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["film_id"], 42)

    def test_enrich_film_does_not_save_unmatched_metadata(self):
        film = Mock(pk=42)

        self.service.retrieve_movie_metadata = Mock(
            return_value={
                "status": "unmatched",
                "reason": "No TMDb match found.",
            }
        )

        self.service.save_movie_metadata = Mock()

        result = self.service.enrich_film(film)

        self.service.save_movie_metadata.assert_not_called()
        self.assertEqual(result["status"], "unmatched")

    def test_enrich_film_reports_save_errors(self):
        film = Mock(pk=42)

        self.service.retrieve_movie_metadata = Mock(
            return_value={
                "status": "ready",
                "tmdb_id": "123",
                "metadata": {"film_fields": {"tmdb_id": "123"}},
            }
        )

        self.service.save_movie_metadata = Mock(
            side_effect=Exception("Database error")
        )

        result = self.service.enrich_film(film)

        self.assertEqual(result["status"], "error")
        self.assertIn("Database error", result["reason"])

    def test_enrich_film_saves_retrieved_artwork_references(self):
        """Check that film enrichment also saves the retrieved artwork."""

        film = Mock(pk=42)

        metadata = {
            "film_fields": {"tmdb_id": "123"}
        }

        artwork_data = {
            "posters": [
                {"file_path": "/poster.jpg"}
            ],
            "backdrops": [
                {"file_path": "/backdrop.jpg"}
            ],
        }

        self.service.retrieve_movie_metadata = Mock(
            return_value={
                "status": "ready",
                "tmdb_id": "123",
                "metadata": metadata,
                "artwork": {
                    "status": "ready",
                    "data": artwork_data,
                },
            }
        )

        self.service.save_movie_metadata = Mock()
        self.service.save_movie_artwork = Mock(
            return_value=[Mock(), Mock()]
        )

        result = self.service.enrich_film(film)

        self.service.save_movie_metadata.assert_called_once_with(
            film,
            metadata,
        )

        self.service.save_movie_artwork.assert_called_once_with(
            film,
            artwork_data,
        )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["artwork"]["status"], "success")
        self.assertEqual(result["artwork"]["records_processed"], 2)

    def test_artwork_save_error_does_not_fail_film_enrichment(self):
        """Check that an artwork saving error does not fail film enrichment."""

        film = Mock(pk=42)

        self.service.retrieve_movie_metadata = Mock(
            return_value={
                "status": "ready",
                "tmdb_id": "123",
                "metadata": {
                    "film_fields": {"tmdb_id": "123"}
                },
                "artwork": {
                    "status": "ready",
                    "data": {
                        "posters": [{"file_path": "/poster.jpg"}],
                        "backdrops": [],
                    },
                },
            }
        )

        self.service.save_movie_metadata = Mock()
        self.service.save_movie_artwork = Mock(
            side_effect=Exception("Artwork database error")
        )

        result = self.service.enrich_film(film)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["film_id"], 42)
        self.assertEqual(result["artwork"]["status"], "error")
        self.assertEqual(
            result["artwork"]["reason"],
            "Artwork database error",
        )
        self.assertEqual(
            result["artwork"]["records_processed"],
            0,
        )