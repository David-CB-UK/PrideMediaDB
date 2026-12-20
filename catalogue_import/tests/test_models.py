
from django.test import TestCase

from catalogue_import.models import (
    CatalogueSource,
    ImportRun,
    SourceAppearance,
)


class SourceAppearanceModelTest(TestCase):
    """
    Tests that individual source appearances are preserved,
    including unresolved records and repeated appearances.
    """

    def setUp(self):
        self.source = CatalogueSource.objects.create(
            name="Kometa Master Catalogue",
            source_type="yaml"
        )

        self.import_run = ImportRun.objects.create(
            source=self.source,
            source_filename="Movies-LGBT.yml",
            source_sha256="test-hash",
            status="completed"
        )

    def test_source_appearance_can_exist_without_film(self):
        """
        A source record must be retainable even when it cannot
        yet be matched to a Film in the PrideMediaDB catalogue.
        """
        appearance = SourceAppearance.objects.create(
            import_run=self.import_run,
            source_collection="LGBTQ+ Short Films",
            identifier_type="imdb",
            identifier_value="",
            title="Uncatalogued Short",
            release_year=2024,
            annotation="# Uncatalogued Short (2024) [Short]",
            source_position=1
        )

        self.assertIsNone(appearance.film)
        self.assertEqual(appearance.title, "Uncatalogued Short")

    def test_repeated_source_appearances_are_preserved(self):
        """
        The same work may appear more than once in a source
        collection. Each occurrence must remain independently
        identifiable for provenance and reconciliation.
        """
        first_appearance = SourceAppearance.objects.create(
            import_run=self.import_run,
            source_collection="LGBTQ+ Short Films",
            identifier_type="imdb",
            identifier_value="tt1234567",
            title="Example Short",
            release_year=2024,
            annotation="# Example Short (2024) [Short]",
            source_position=1
        )

        second_appearance = SourceAppearance.objects.create(
            import_run=self.import_run,
            source_collection="LGBTQ+ Short Films",
            identifier_type="imdb",
            identifier_value="tt1234567",
            title="Example Short",
            release_year=2024,
            annotation="# Example Short (2024) [Short]",
            source_position=2
        )

        self.assertNotEqual(first_appearance.pk, second_appearance.pk)

        self.assertEqual(
            SourceAppearance.objects.filter(
                identifier_value="tt1234567"
            ).count(),
            2
        )
