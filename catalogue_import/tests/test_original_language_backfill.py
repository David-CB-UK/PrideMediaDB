
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from catalogue_import.models import (
    CatalogueSource,
    ImportRun,
    SourceAppearance,
)
from films.models import Film, Language


class OriginalLanguageBackfillTest(TestCase):
    """Tests assigning original languages from saved source appearances."""

    def setUp(self):
        # Create a Film that has not yet been assigned an original language.
        self.film = Film.objects.create(
            title="Example Film",
            release_year=2020,
            imdb_id="tt1234567",
        )

        # Create a completed Kometa import run.
        self.source = CatalogueSource.objects.create(
            name="Kometa Master Catalogue",
            source_type="catalogue",
        )

        self.import_run = ImportRun.objects.create(
            source=self.source,
            source_filename="Movies-LGBT.yml",
            source_sha256="a" * 64,
            status="completed",
            completed_at=timezone.now(),
        )

        # Preserve the original language annotation in a source appearance.
        self.appearance = SourceAppearance.objects.create(            
            import_run=self.import_run,
            film=self.film,
            source_collection="LGBTQ+ Collection",
            identifier_type="imdb",
            identifier_value="tt1234567",
            title="Example Film",
            annotation="# Example Film (2020) {language-French}",
        )

    def test_backfill_assigns_original_language(self):
        """A saved language annotation assigns the Film's original language."""

        call_command("backfill_original_languages", apply=True)

        self.film.refresh_from_db()

        self.assertIsNotNone(self.film.original_language)
        self.assertEqual(self.film.original_language.name, "French")
        self.assertEqual(self.film.original_language.code, "fr")


    def test_existing_original_language_is_preserved(self):
        """The backfill must not overwrite a curated language."""

        german = Language.objects.create(name="German", code="de")
        self.film.original_language = german
        self.film.save()

        call_command("backfill_original_languages", apply=True)

        self.film.refresh_from_db()
        self.assertEqual(self.film.original_language, german)

    def test_existing_language_record_is_reused(self):
        """An existing Language record must be reused."""

        french = Language.objects.create(name="French", code="fr")

        call_command("backfill_original_languages", apply=True)

        self.film.refresh_from_db()
        self.assertEqual(self.film.original_language, french)
        self.assertEqual(Language.objects.filter(code="fr").count(), 1)

    def test_missing_language_annotation_does_not_assign_language(self):
        """An appearance without a language annotation is ignored."""

        self.appearance = SourceAppearance.objects.get(
            import_run=self.import_run,
            film=self.film,
        )
        self.appearance.annotation = "# Example Film (2020)"
        self.appearance.save()

        call_command("backfill_original_languages", apply=True)

        self.film.refresh_from_db()
        self.assertIsNone(self.film.original_language)

    def test_conflicting_annotations_are_skipped(self):
        """Different languages for the same Film must not be guessed."""

        SourceAppearance.objects.create(
            import_run=self.import_run,
            film=self.film,
            source_collection="Another Collection",
            identifier_type="imdb",
            identifier_value="tt1234567",
            title="Example Film",
            annotation="# Example Film (2020) {language-German}",
        )

        call_command("backfill_original_languages", apply=True)

        self.film.refresh_from_db()
        self.assertIsNone(self.film.original_language)

    def test_dry_run_does_not_change_database(self):
        """The default command behaviour must not write to the database."""

        call_command("backfill_original_languages")

        self.film.refresh_from_db()
        self.assertIsNone(self.film.original_language)
        self.assertEqual(Language.objects.count(), 0)

    def test_repeated_execution_does_not_create_duplicate_languages(self):
        """Running the backfill repeatedly must remain safe."""

        call_command("backfill_original_languages", apply=True)
        call_command("backfill_original_languages", apply=True)

        self.film.refresh_from_db()

        self.assertEqual(self.film.original_language.code, "fr")
        self.assertEqual(Language.objects.filter(code="fr").count(), 1)

