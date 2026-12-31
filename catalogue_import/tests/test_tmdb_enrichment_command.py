"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

from unittest.mock import patch
from django.core.management import call_command
from django.test import TestCase
from catalogue_import.models import TMDbEnrichmentAttempt
from films.models import Film


class TMDbEnrichmentCommandTest(TestCase):
    """Tests the bulk TMDb enrichment management command."""

    def setUp(self):
        self.film = Film.objects.create(
            title="Example Film",
            release_year=2020,
            imdb_id="tt1234567",
        )

        self.second_film = Film.objects.create(
            title="Another Film",
            release_year=2021,
            imdb_id="tt7654321",
        )

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_dry_run_does_not_create_attempt_records(self, mock_service):
        """A dry-run must not call the enrichment service or write attempts."""

        call_command("enrich_tmdb", limit=100)

        mock_service.assert_not_called()
        self.assertEqual(TMDbEnrichmentAttempt.objects.count(), 0)

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_dry_run_does_not_change_films(self, mock_service):
        """A dry-run must leave Film records unchanged."""

        original_timestamp = self.film.tmdb_last_synced_at
        original_needs_enrichment = self.film.needs_enrichment

        call_command("enrich_tmdb", limit=100)

        self.film.refresh_from_db()

        self.assertIsNone(self.film.tmdb_id)
        self.assertEqual(
            self.film.tmdb_last_synced_at,
            original_timestamp,
        )
        mock_service.assert_not_called()

        self.assertEqual(
        self.film.needs_enrichment,
        original_needs_enrichment,
        )

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_limit_restricts_number_of_films_processed(self, mock_service):
        """The batch limit restricts processing to the requested number."""

        mock_service.return_value.enrich_film.return_value = {
            "status": "success",
            "tmdb_id": "12345",
            "film_id": self.film.pk,
        }

        call_command("enrich_tmdb", limit=1, apply=True)

        mock_service.return_value.enrich_film.assert_called_once_with(
            self.film
        )

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_successfully_enriched_film_is_skipped(self, mock_service):
        """A film with a previous successful attempt must not be processed."""

        TMDbEnrichmentAttempt.objects.create(
            film=self.film,
            status="success",
            tmdb_id="12345",
        )

        mock_service.return_value.enrich_film.return_value = {
            "status": "success",
            "tmdb_id": "67890",
            "film_id": self.second_film.pk,
        }

        call_command("enrich_tmdb", limit=100, apply=True)

        mock_service.return_value.enrich_film.assert_called_once_with(
            self.second_film
        )

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_film_without_identifiers_is_preserved(self, mock_service):
        """Films without external IDs remain in the catalogue untouched."""

        film_without_ids = Film.objects.create(
            title="Film Without External IDs",
            release_year=2022,
        )

        mock_service.return_value.enrich_film.return_value = {
            "status": "success",
            "tmdb_id": "12345",
            "film_id": self.film.pk,
        }

        call_command("enrich_tmdb", limit=100, apply=True)

        film_without_ids.refresh_from_db()

        self.assertTrue(
            Film.objects.filter(pk=film_without_ids.pk).exists()
        )
        self.assertIsNone(film_without_ids.tmdb_id)
        self.assertEqual(
            TMDbEnrichmentAttempt.objects.filter(
                film=film_without_ids
            ).count(),
            0,
        )

        processed_films = [
            call.args[0]
            for call in mock_service.return_value.enrich_film.call_args_list
        ]

        self.assertNotIn(film_without_ids, processed_films)

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_unmatched_attempt_is_recorded(self, mock_service):
        """An unsuccessful match must be recorded for future review."""

        mock_service.return_value.enrich_film.return_value = {
            "status": "unmatched",
            "reason": "No TMDb match found.",
        }

        call_command("enrich_tmdb", limit=1, apply=True)

        attempt = TMDbEnrichmentAttempt.objects.get(film=self.film)

        self.assertEqual(attempt.status, "unmatched")
        self.assertEqual(attempt.reason, "No TMDb match found.")
        self.assertEqual(attempt.tmdb_id, "")

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_unmatched_film_is_retried_only_when_requested(self, mock_service):
        """Failed attempts are retried only with --retry-failed."""

        TMDbEnrichmentAttempt.objects.create(
            film=self.film,
            status="unmatched",
            reason="No TMDb match found.",
        )

        mock_service.return_value.enrich_film.return_value = {
            "status": "unmatched",
            "reason": "No TMDb match found.",
        }

        # A normal run should skip the previously unmatched film.
        call_command("enrich_tmdb", limit=100, apply=True)

        processed_films = [
            call.args[0]
            for call in mock_service.return_value.enrich_film.call_args_list
        ]

        self.assertNotIn(self.film, processed_films)

        # An explicit retry should process it.
        mock_service.return_value.enrich_film.reset_mock()

        call_command(
            "enrich_tmdb",
            limit=100,
            apply=True,
            retry_failed=True,
        )

        mock_service.return_value.enrich_film.assert_any_call(self.film)

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_ambiguous_attempt_is_recorded(self, mock_service):
        """Ambiguous TMDb matches must be recorded without guessing."""

        mock_service.return_value.enrich_film.return_value = {
            "status": "ambiguous",
            "reason": "Multiple TMDb matches found.",
        }

        call_command("enrich_tmdb", limit=1, apply=True)

        attempt = TMDbEnrichmentAttempt.objects.get(film=self.film)

        self.assertEqual(attempt.status, "ambiguous")
        self.assertEqual(
            attempt.reason,
            "Multiple TMDb matches found.",
        )
        self.assertEqual(attempt.tmdb_id, "")

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_error_attempt_is_recorded(self, mock_service):
        """API or enrichment errors must be recorded for later review."""

        mock_service.return_value.enrich_film.return_value = {
            "status": "error",
            "reason": "TMDb API request failed.",
        }

        call_command("enrich_tmdb", limit=1, apply=True)

        attempt = TMDbEnrichmentAttempt.objects.get(film=self.film)

        self.assertEqual(attempt.status, "error")
        self.assertEqual(attempt.reason, "TMDb API request failed.")
        self.assertEqual(attempt.tmdb_id, "")

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_retry_errors_only_processes_films_with_errors(self, mock_service):
        """Only films with a previous error are included in an error retry."""

        TMDbEnrichmentAttempt.objects.create(
            film=self.film,
            status="error",
            reason="API unavailable",
        )

        TMDbEnrichmentAttempt.objects.create(
            film=self.second_film,
            status="unmatched",
            reason="No TMDb match found.",
        )

        mock_service.return_value.enrich_film.return_value = {
            "status": "error",
            "reason": "API unavailable",
        }

        call_command(
            "enrich_tmdb",
            limit=100,
            apply=True,
            retry_errors=True,
        )

        mock_service.return_value.enrich_film.assert_called_once_with(
            self.film
        )

    @patch("catalogue_import.management.commands.enrich_tmdb.TMDbEnrichmentService")
    def test_artwork_error_is_recorded_separately(self, mock_service):
        """Check that artwork failures are recorded without failing film enrichment."""

        mock_service.return_value.enrich_film.return_value = {
            "status": "success",
            "tmdb_id": "12345",
            "film_id": self.film.pk,
            "artwork": {
                "status": "error",
                "reason": "Artwork API unavailable",
                "records_processed": 0,
            },
        }

        call_command("enrich_tmdb", limit=1, apply=True)

        attempt = TMDbEnrichmentAttempt.objects.get(film=self.film)

        self.assertEqual(attempt.status, "success")
        self.assertEqual(attempt.artwork_status, "error")
        self.assertEqual(
            attempt.artwork_reason,
            "Artwork API unavailable",
        )
        self.assertEqual(attempt.artwork_records_processed, 0)