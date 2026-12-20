"""
Kometa master catalogue import management command.

Created with assistance from ChatGPT (OpenAI GPT-6).

The command previews the proposed import by default.
Database changes are only made when the explicit --apply option is supplied.
"""

from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from catalogue_import.kometa.importer import (
    prepare_kometa_import,
    import_prepared_kometa_catalogue,
)
from films.models import Film


class Command(BaseCommand):
    """Preview or import the Kometa master catalogue."""

    help = "Preview or import the Kometa master catalogue."

    def add_arguments(self, parser):
        """Define the source file argument and optional database import flag."""

        parser.add_argument(
            "file_path",
            type=str,
            help="Path to the Kometa Movies-LGBT.yml file.",
        )

        # Database changes require an explicit --apply option.
        # Without it, the command runs in dry-run mode.
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply the import to the database. Without this option, run a dry-run.",
        )

    def handle(self, *args, **options):
        """Prepare, validate and optionally import the catalogue."""

        file_path = Path(options["file_path"])

        # Check that the supplied source file exists before processing it.
        if not file_path.is_file():
            raise CommandError(f"File not found: {file_path}")

        # Read and prepare the YAML without making database changes.
        try:
            prepared_data = prepare_kometa_import(file_path)
        except Exception as error:
            raise CommandError(f"Could not prepare catalogue: {error}") from error

        # Reject invalid catalogues before any database writes can take place.
        if prepared_data["validation_errors"]:
            raise CommandError(
                "Catalogue validation failed:\n"
                + "\n".join(prepared_data["validation_errors"])
            )

        memberships = prepared_data["memberships"]

        builder_references = prepared_data["builder_references"]

        # Include IMDb memberships and individual non-IMDb references.
        total_appearances = len(memberships) + len(builder_references)

        # Count individual unresolved references by their original builder type.
        builder_reference_counts = {}

        for reference in builder_references:
            builder = reference["identifier_type"]
            builder_reference_counts[builder] = (
                builder_reference_counts.get(builder, 0) + 1
            )

        # Count distinct IMDb IDs rather than individual appearances.
        # A Film may appear in more than one Kometa collection.
        imdb_ids = {
            item["imdb_id"]
            for item in memberships
            if item["imdb_id"]
        }

        # Compare the source IMDb IDs against Films already in the database.
        existing_films = Film.objects.filter(imdb_id__in=imdb_ids).count()
        new_films = len(imdb_ids) - existing_films

        # Entries without IMDb IDs are retained as unresolved appearances.
        unresolved = sum(
            1 for item in memberships if not item["imdb_id"]
        )

        # Identify additional builder types.
        # Their original definitions and values are preserved in collection metadata.
        # They are not resolved through external APIs by this importer.
        builder_types = {}

        for collection in prepared_data["collection_metadata"]:
            for builder in collection["builders"]:
                if builder != "imdb_id":
                    builder_types[builder] = (
                        builder_types.get(builder, 0) + 1
                    )

        # Display the import preview and source identification information.
        self.stdout.write("Kometa catalogue import report")
        self.stdout.write("--------------------------------")
        self.stdout.write(f"File: {file_path.name}")
        self.stdout.write(f"SHA-256: {prepared_data['source_sha256']}")
        self.stdout.write(
            f"Collections: {len(prepared_data['collection_metadata'])}"
        )
        self.stdout.write(f"IMDb appearances: {len(memberships)}")
        self.stdout.write(
            f"Additional builder references: {len(builder_references)}"
        )
        self.stdout.write(f"Total source appearances: {total_appearances}")
        self.stdout.write(f"Distinct IMDb IDs: {len(imdb_ids)}")
        self.stdout.write(f"Existing Films: {existing_films}")
        self.stdout.write(f"New Films: {new_films}")
        self.stdout.write(
            f"Unresolved entries without IMDb IDs: {unresolved}"
        )

        # Report additional builder types so their presence is visible.
        # Their original definitions remain stored in Collection.kometa_metadata.
        if builder_types:
            self.stdout.write(
                "Additional builder types preserved in collection metadata:"
            )

            for builder, count in sorted(builder_types.items()):
                self.stdout.write(f"  {builder}: {count}")

        # Report individual non-IMDb references retained as unresolved appearances.
        if builder_reference_counts:
            self.stdout.write("Individual unresolved builder references:")

            for builder, count in sorted(builder_reference_counts.items()):
                self.stdout.write(f"  {builder}: {count}")

        # Stop here unless the user explicitly requests database changes.
        if not options["apply"]:
            self.stdout.write(
                self.style.WARNING(
                    "DRY RUN: no database changes were made. "
                    "Use --apply to import."
                )
            )
            return

        # Apply the prepared catalogue through the database importer.
        # The importer handles Films, Collections, appearances and memberships.
        import_run = import_prepared_kometa_catalogue(prepared_data)

        self.stdout.write(
            self.style.SUCCESS(
                f"Import completed. Import run ID: {import_run.pk}"
            )
        )
