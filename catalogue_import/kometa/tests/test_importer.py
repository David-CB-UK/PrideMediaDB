"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

import hashlib
import tempfile
from pathlib import Path

from django.test import SimpleTestCase, TestCase

from catalogue_import.kometa.importer import (
    prepare_kometa_import,
    import_prepared_kometa_catalogue,
)
from films.models import Film, Country, Collection, CollectionMembership, Language
from catalogue_import.models import CatalogueSource, ImportRun, SourceAppearance
from representations.models import Representation

class KometaImportPreparationTest(SimpleTestCase):
    """Tests preparation and validation before database import."""

    def test_prepares_valid_yaml_without_database_changes(self):
        """A valid YAML file can be read, validated and fingerprinted."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
  Example Collection:
    imdb_id:
      - tt1234567
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            result = prepare_kometa_import(file_path)

        expected_hash = hashlib.sha256(
            yaml_content.encode("utf-8")
        ).hexdigest()

        self.assertEqual(result["source_filename"], "Movies-LGBT.yml")
        self.assertEqual(result["source_sha256"], expected_hash)
        self.assertEqual(result["validation_errors"], [])
        self.assertEqual(len(result["memberships"]), 2)
        self.assertEqual(len(result["collection_metadata"]), 2)

class KometaDatabaseImportTest(TestCase):
    """Tests importing Kometa records into the database."""

    def setUp(self):
        self.film = Film.objects.create(
            title="Existing Curated Film",
            release_year=2020,
            imdb_id="tt1234567",
            synopsis="Existing curated synopsis."
        )

    def test_existing_film_imports_missing_release_year(self):
        """An existing Film receives a release year when it is missing."""

        self.film.release_year = None
        self.film.save()

        yaml_content = """\
    collections:
        LGBTQ+ Collection:
            imdb_id:
            - tt1234567 # Existing Curated Film (2018)
    """

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        self.film.refresh_from_db()

        self.assertEqual(self.film.release_year, 2018)
        self.assertEqual(self.film.title, "Existing Curated Film")
        self.assertEqual(
            self.film.synopsis,
            "Existing curated synopsis."
        )

    def test_existing_film_is_reused(self):
        """An existing IMDb ID must not create a duplicate Film."""

        self.assertEqual(
            Film.objects.filter(imdb_id="tt1234567").count(),
            1
        )

    def test_import_records_existing_film_appearance(self):
      """An existing Film is linked to its source appearance."""

      yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

      with tempfile.TemporaryDirectory() as temporary_directory:
          file_path = Path(temporary_directory) / "Movies-LGBT.yml"
          file_path.write_text(yaml_content, encoding="utf-8")

          prepared_data = prepare_kometa_import(file_path)

      import_run = import_prepared_kometa_catalogue(prepared_data)

      self.film.refresh_from_db()

      appearance = SourceAppearance.objects.get(
          import_run=import_run,
          identifier_value="tt1234567"
      )

      self.assertEqual(import_run.source.name, "Kometa Master Catalogue")
      self.assertIsNotNone(import_run.completed_at)
      self.assertEqual(appearance.film, self.film)
      self.assertEqual(self.film.title, "Existing Curated Film")
      self.assertEqual(self.film.synopsis, "Existing curated synopsis.")

    def test_new_imdb_id_creates_film_needing_enrichment(self):
        """A new IMDb ID creates a Film marked for enrichment."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654321 # Example New Film (2023)
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_run = import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654321")

        self.assertEqual(film.title, "Example New Film")
        self.assertEqual(film.release_year, 2023)
        self.assertTrue(film.needs_enrichment)

        appearance = SourceAppearance.objects.get(
            import_run=import_run,
            identifier_value="tt7654321"
        )

        self.assertEqual(appearance.film, film)


    def test_missing_imdb_id_is_preserved_without_creating_film(self):
        """An entry without an IMDb ID is retained as unresolved."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - # Uncatalogued Short (2024) [Short]
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_run = import_prepared_kometa_catalogue(prepared_data)

        appearance = SourceAppearance.objects.get(
            import_run=import_run,
            source_collection="LGBTQ+ Collection"
        )

        self.assertIsNone(appearance.film)
        self.assertEqual(appearance.identifier_value, "")
        self.assertEqual(appearance.title, "Uncatalogued Short")
        self.assertEqual(appearance.release_year, 2024)
        self.assertEqual(Film.objects.count(), 1)

    def test_repeated_imdb_appearances_are_preserved(self):
      """Repeated appearances are retained without duplicate Films."""

      yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
      - tt1234567
"""

      with tempfile.TemporaryDirectory() as temporary_directory:
          file_path = Path(temporary_directory) / "Movies-LGBT.yml"
          file_path.write_text(yaml_content, encoding="utf-8")

          prepared_data = prepare_kometa_import(file_path)

      import_run = import_prepared_kometa_catalogue(prepared_data)

      appearances = SourceAppearance.objects.filter(
          import_run=import_run,
          identifier_value="tt1234567"
      )

      self.assertEqual(appearances.count(), 2)
      self.assertEqual(
          Film.objects.filter(imdb_id="tt1234567").count(),
          1
      )


    def test_multiple_missing_imdb_entries_keep_their_own_annotations(self):
        """Each missing-ID appearance retains its own annotation."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - # First Uncatalogued Short (2023) [Short]
      - # Second Uncatalogued Short (2024) [Short]
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_run = import_prepared_kometa_catalogue(prepared_data)

        appearances = SourceAppearance.objects.filter(
            import_run=import_run
        ).order_by("source_position")

        self.assertEqual(appearances.count(), 2)

        first, second = appearances

        self.assertEqual(first.title, "First Uncatalogued Short")
        self.assertEqual(first.release_year, 2023)
        self.assertIn("[Short]", first.annotation)

        self.assertEqual(second.title, "Second Uncatalogued Short")
        self.assertEqual(second.release_year, 2024)
        self.assertIn("[Short]", second.annotation)

        self.assertIsNone(first.film)
        self.assertIsNone(second.film)

    def test_import_creates_collection_and_preserves_kometa_metadata(self):
        """A Kometa collection and its original configuration are preserved."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    summary: "LGBTQ+ films"
    imdb_id:
      - tt1234567
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        collection = Collection.objects.get(name="LGBTQ+ Collection")

        self.assertEqual(
            collection.kometa_metadata["configuration"]["summary"],
            "LGBTQ+ films"
        )
        self.assertEqual(
            collection.kometa_metadata["builder_definitions"]["imdb_id"],
            ["tt1234567"]
        )

    def test_import_creates_kometa_managed_collection_membership(self):
      """An imported Film is linked to its Kometa Collection."""

      yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

      with tempfile.TemporaryDirectory() as temporary_directory:
          file_path = Path(temporary_directory) / "Movies-LGBT.yml"
          file_path.write_text(yaml_content, encoding="utf-8")

          prepared_data = prepare_kometa_import(file_path)

      import_prepared_kometa_catalogue(prepared_data)

      collection = Collection.objects.get(name="LGBTQ+ Collection")
      membership = CollectionMembership.objects.get(
          collection=collection,
          film=self.film
      )

      self.assertTrue(membership.kometa_managed)
      self.assertEqual(membership.position, 0)

    def test_reimport_updates_existing_kometa_membership(self):
        """Reimporting updates an existing membership instead of duplicating it."""

        first_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

        second_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654321
      - tt1234567
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"

            file_path.write_text(first_yaml, encoding="utf-8")
            first_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(first_import)

            file_path.write_text(second_yaml, encoding="utf-8")
            second_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(second_import)

        collection = Collection.objects.get(name="LGBTQ+ Collection")

        memberships = CollectionMembership.objects.filter(
            collection=collection,
            film=self.film
        )

        self.assertEqual(memberships.count(), 1)

        membership = memberships.get()
        self.assertEqual(membership.position, 1)
        self.assertTrue(membership.kometa_managed)


    def test_removed_membership_is_marked_for_review(self):
        """A membership removed from Kometa is retained for review."""

        first_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

        second_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id: []
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"

            file_path.write_text(first_yaml, encoding="utf-8")
            first_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(first_import)

            file_path.write_text(second_yaml, encoding="utf-8")
            second_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(second_import)

        membership = CollectionMembership.objects.get(
            collection__name="LGBTQ+ Collection",
            film=self.film,
        )

        membership.refresh_from_db()

        self.assertTrue(membership.kometa_managed)
        self.assertTrue(membership.needs_review)
        self.assertIsNotNone(membership.removed_from_kometa_at)


    def test_completed_file_is_not_imported_twice(self):
        """An identical completed source file is recognised and skipped."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            first_preparation = prepare_kometa_import(file_path)
            first_import = import_prepared_kometa_catalogue(first_preparation)

            second_preparation = prepare_kometa_import(file_path)
            second_import = import_prepared_kometa_catalogue(second_preparation)

        self.assertEqual(first_import.pk, second_import.pk)
        self.assertEqual(ImportRun.objects.count(), 1)
        self.assertEqual(SourceAppearance.objects.count(), 1)

    def test_non_imdb_builder_references_are_preserved(self):
        """Non-IMDb builder references are stored as unresolved appearances."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id: []
  TMDb Collection:
    tmdb_collection: 545187
  Repeated TMDb Collection:
    tmdb_collection: 545187
  IMDb Lists:
    imdb_list:
      - ls507989915
      - ls4108590789
  Dynamic Shorts:
    smart_filter:
      all:
        label: LGBTQ+
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_run = import_prepared_kometa_catalogue(prepared_data)

        references = SourceAppearance.objects.filter(
            import_run=import_run,
            film__isnull=True,
        )

        self.assertEqual(references.count(), 4)

        repeated_ids = references.filter(
            identifier_type="tmdb_collection",
            identifier_value="545187",
        )

        self.assertEqual(repeated_ids.count(), 2)

        self.assertEqual(
            references.filter(identifier_type="imdb_list").count(),
            2,
        )

        self.assertFalse(
            references.filter(source_collection="Dynamic Shorts").exists()
        )


    def test_reappearing_membership_is_restored(self):
        """A membership returning to Kometa is restored."""

        first_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

        second_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id: []
"""

        third_yaml = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"

            file_path.write_text(first_yaml, encoding="utf-8")
            first_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(first_import)

            file_path.write_text(second_yaml, encoding="utf-8")
            second_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(second_import)

            file_path.write_text(third_yaml, encoding="utf-8")
            third_import = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(third_import)

        membership = CollectionMembership.objects.get(
            collection__name="LGBTQ+ Collection",
            film=self.film,
        )

        membership.refresh_from_db()

        self.assertTrue(membership.kometa_managed)
        self.assertFalse(membership.needs_review)
        self.assertIsNone(membership.removed_from_kometa_at)


    def test_removed_membership_does_not_affect_manual_membership(self):
        """Kometa must not flag a manually managed membership."""

        collection = Collection.objects.create(
            name="Manual Collection"
        )

        manual_membership = CollectionMembership.objects.create(
            collection=collection,
            film=self.film,
            position=0,
            kometa_managed=False,
)

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id: []
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)
            import_prepared_kometa_catalogue(prepared_data)

        manual_membership.refresh_from_db()

        self.assertFalse(manual_membership.kometa_managed)
        self.assertFalse(manual_membership.needs_review)
        self.assertIsNone(manual_membership.removed_from_kometa_at)

    def test_new_film_imports_runtime_from_annotation(self):
        """A new Film receives its runtime from the Kometa annotation."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654321 # HAVE WE MET BEFORE? (UK, 12 mins) Dir. Oliver Mason
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654321")

        self.assertEqual(film.title, "HAVE WE MET BEFORE?")
        self.assertEqual(film.runtime, 12)

    def test_existing_film_preserves_curated_runtime(self):
        """An import does not overwrite an existing Film's curated runtime."""

        film = Film.objects.create(
            title="Have We Met Before?",
            imdb_id="tt7654321",
            runtime=20,
        )

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654321 # HAVE WE MET BEFORE? (UK, 12 mins) Dir. Oliver Mason
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film.refresh_from_db()

        self.assertEqual(film.runtime, 20)

    def test_new_film_imports_original_title_from_annotation(self):
        """A new Film receives its original title from the Kometa annotation."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt8765432 # BREAKFAST (2020) {original_title-Frühstück?}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt8765432")

        self.assertEqual(film.title, "BREAKFAST")
        self.assertEqual(film.original_title, "Frühstück?")

    def test_existing_film_preserves_curated_original_title(self):
        """An import does not overwrite an existing Film's original title."""

        film = Film.objects.create(
            title="Breakfast",
            imdb_id="tt8765432",
            original_title="My Curated Original Title",
        )

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt8765432 # BREAKFAST (2020) {original_title-Frühstück?}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film.refresh_from_db()

        self.assertEqual(
            film.original_title,
            "My Curated Original Title",
        )

    def test_new_film_imports_country_from_annotation(self):
        """A new Film receives its country from the Kometa annotation."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654321 # Example Film (2023) {country-UK}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654321")
        country = Country.objects.get(code="UK")

        self.assertEqual(country.name, "United Kingdom")
        self.assertIn(country, film.countries.all())

    def test_existing_film_imports_country_from_annotation(self):
        """An existing Film receives its country without losing curated data."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Existing Film (2020) {country-UK}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt1234567")
        country = Country.objects.get(code="UK")

        self.assertEqual(country.name, "United Kingdom")
        self.assertIn(country, film.countries.all())
        self.assertEqual(film.title, "Existing Curated Film")
        self.assertEqual(film.synopsis, "Existing curated synopsis.")

    def test_film_imports_multiple_countries_from_annotation(self):
        """A Film receives all countries listed in its annotation."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654322 # Example Film (2023) {country-UK,FR}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654322")
        countries = set(film.countries.values_list("code", flat=True))

        self.assertEqual(countries, {"UK", "FR"})
        self.assertEqual(
            Country.objects.get(code="UK").name,
            "United Kingdom"
        )
        self.assertEqual(
            Country.objects.get(code="FR").name,
            "France"
        )

    def test_unknown_country_code_is_preserved(self):
        """An unrecognised country code is retained as its initial name."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654323 # Example Film (2023) {country-XX}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654323")
        country = Country.objects.get(code="XX")

        self.assertEqual(country.name, "XX")
        self.assertIn(country, film.countries.all())

    def test_import_without_country_metadata_preserves_existing_countries(self):
        """An import without country metadata does not remove existing countries."""

        country = Country.objects.create(
            name="United Kingdom",
            code="UK"
        )
        film = Film.objects.get(imdb_id="tt1234567")
        film.countries.add(country)

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Existing Film (2020)
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film.refresh_from_db()

        self.assertIn(country, film.countries.all())

    def test_film_imports_full_country_names_from_annotation(self):
        """Full country names are converted to canonical country codes."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654324 # Example Film (2023) {country-Australia, Belgium, Brazil, Mexico, USA}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654324")
        countries = {
            country.code: country.name
            for country in film.countries.all()
        }

        self.assertEqual(
            countries,
            {
                "AU": "Australia",
                "BE": "Belgium",
                "BR": "Brazil",
                "MX": "Mexico",
                "US": "United States",
            },
        )

    def test_repeated_film_appearances_preserve_notes_and_unique_representations(self):
        """Different appearances retain their annotations without duplicating representations."""

        Representation.objects.create(
            name="Gay",
            code="G",
            category="sexual_orientation",
            definition="A person who experiences same-sex attraction."
        )

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Example Film (2020) [G] - Main catalogue note
  Gay Cinema:
    imdb_id:
      - tt1234567 # Example Film (2020) [G] - Collection-specific note
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_run = import_prepared_kometa_catalogue(prepared_data)

        self.film.refresh_from_db()

        # One Film–Representation association.
        self.assertEqual(self.film.representations.count(), 1)
        self.assertEqual(
            self.film.representations.get().code,
            "G"
        )

        # Both collection memberships are retained.
        self.assertEqual(
            CollectionMembership.objects.filter(film=self.film).count(),
            2
        )

        # Both original source appearances are retained independently.
        appearances = SourceAppearance.objects.filter(
            import_run=import_run,
            film=self.film
        ).order_by("source_collection")

        self.assertEqual(appearances.count(), 2)

        main_appearance = appearances.get(
            source_collection="LGBTQ+ Collection"
        )
        collection_appearance = appearances.get(
            source_collection="Gay Cinema"
        )

        self.assertIn("Main catalogue note", main_appearance.annotation)
        self.assertIn("Collection-specific note", collection_appearance.annotation)

    def test_existing_kometa_title_is_updated_when_yaml_title_changes(self):
        """A corrected Kometa title updates an existing Film."""

        def import_title(title):
            yaml_content = f"""\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # {title} (2018)
"""

            with tempfile.TemporaryDirectory() as temporary_directory:
                file_path = Path(temporary_directory) / "Movies-LGBT.yml"
                file_path.write_text(yaml_content, encoding="utf-8")

                prepared_data = prepare_kometa_import(file_path)

            return import_prepared_kometa_catalogue(prepared_data)

        # Remove the Film created by setUp().
        # This allows the first Kometa import to create a new Film
        # using the title supplied in the YAML annotation.
        self.film.delete()

        # First import: create the Film using the original Kometa title.
        import_title("Old Kometa Title")

        # Second import: provide the corrected title in the YAML.
        import_title("Corrected Film Title")

        # Retrieve the Film created by the two Kometa imports.
        self.film = Film.objects.get(imdb_id="tt1234567")

        # Confirm that the corrected Kometa title has been saved.
        self.assertEqual(self.film.title, "Corrected Film Title")

    def test_existing_manually_curated_title_is_preserved(self):
        """A Kometa import does not overwrite a manually curated title."""

        def import_title(title):
            # Prepare a small YAML catalogue containing the supplied title.
            yaml_content = f"""\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # {title} (2018)
"""

            # Write the YAML to a temporary file for the importer.
            with tempfile.TemporaryDirectory() as temporary_directory:
                file_path = Path(temporary_directory) / "Movies-LGBT.yml"
                file_path.write_text(yaml_content, encoding="utf-8")

                prepared_data = prepare_kometa_import(file_path)

            # Import the prepared catalogue into the test database.
            return import_prepared_kometa_catalogue(prepared_data)

        # First import: create the Film using the original Kometa title.
        self.film.delete()
        import_title("Original Kometa Title")

        # Manually change the Film title to a curated title.
        film = Film.objects.get(imdb_id="tt1234567")
        film.title = "My Manually Curated Title"
        film.save(update_fields=["title"])

        # Second import: Kometa supplies a different title.
        import_title("New Kometa Title")

        # Retrieve the Film again to check its saved title.
        film.refresh_from_db()

        # The manually curated title must remain unchanged.
        self.assertEqual(film.title, "My Manually Curated Title")


    def test_new_film_imports_original_language(self):
        """A new Film receives its annotated original language."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt7654321 # Example New Film (2023) {language-German}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        film = Film.objects.get(imdb_id="tt7654321")

        self.assertEqual(film.original_language.name, "German")
        self.assertEqual(film.original_language.code, "de")


    def test_existing_film_imports_missing_original_language(self):
        """An existing Film receives a language when none is assigned."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Existing Curated Film (2020) {language-French}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        self.film.refresh_from_db()

        self.assertEqual(self.film.original_language.name, "French")
        self.assertEqual(self.film.original_language.code, "fr")


    def test_existing_original_language_is_preserved(self):
        """An imported language must not overwrite a curated language."""

        from films.models import Language

        curated_language = Language.objects.create(
            name="Spanish",
            code="es",
        )

        self.film.original_language = curated_language
        self.film.save()

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Existing Curated Film (2020) {language-German}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        self.film.refresh_from_db()

        self.assertEqual(self.film.original_language, curated_language)


    def test_existing_language_record_is_reused(self):
        """An existing Language record is reused rather than duplicated."""

        from films.models import Language

        german = Language.objects.create(
            name="German",
            code="de",
        )

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Existing Curated Film (2020) {language-German}
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        self.film.refresh_from_db()

        self.assertEqual(self.film.original_language, german)
        self.assertEqual(Language.objects.filter(name="German").count(), 1)

    def test_missing_language_annotation_does_not_assign_language(self):
        """An annotation without language metadata leaves the field empty."""

        yaml_content = """\
collections:
  LGBTQ+ Collection:
    imdb_id:
      - tt1234567 # Existing Curated Film (2020)
"""

        with tempfile.TemporaryDirectory() as temporary_directory:
            file_path = Path(temporary_directory) / "Movies-LGBT.yml"
            file_path.write_text(yaml_content, encoding="utf-8")

            prepared_data = prepare_kometa_import(file_path)

        import_prepared_kometa_catalogue(prepared_data)

        self.film.refresh_from_db()

        self.assertIsNone(self.film.original_language)