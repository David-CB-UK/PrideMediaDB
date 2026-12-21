
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from catalogue_import.models import ImportRun, SourceAppearance
from catalogue_import.kometa.extractor import extract_original_language
from catalogue_import.kometa.importer import LANGUAGE_MAPPINGS
from films.models import Language

import hashlib
from pathlib import Path

from django.conf import settings


class Command(BaseCommand):
    """Backfill original languages from saved Kometa source appearances."""

    help = "Backfill Film original languages from saved Kometa annotations."

    def add_arguments(self, parser):
        """Define the source file and database update options."""

        # Specify which Kometa YAML file to verify.
        parser.add_argument(
            "--file",
            default=str(
                Path(settings.BASE_DIR) / "data" / "kometa" / "Movies-LGBT.yml"
            ),
            help="Path to the Kometa master catalogue YAML file.",
        )

        # Require explicit permission before changing database records.
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply the changes. Without this option, run a dry-run.",
        )
        
    def handle(self, *args, **options):
        """Preview or apply original-language assignments."""

        # Use the most recent completed import as the source of evidence.
        import_run = ImportRun.objects.filter(
            status="completed"
        ).order_by("-started_at", "-pk").first()

        if import_run is None:
            raise CommandError("No completed catalogue import was found.")

        # Verify that the source file is the exact version used by this import.
        file_path = Path(options["file"])

        if not file_path.is_file():
            raise CommandError(f"Source file not found: {file_path}")

        current_hash = hashlib.sha256(
            file_path.read_bytes()
        ).hexdigest()

        if current_hash != import_run.source_sha256:
            raise CommandError(
                "Source file does not match the latest completed import. "
                "No changes have been made."
            )

        # Retrieve saved appearances linked to Films.
        appearances = SourceAppearance.objects.filter(
            import_run=import_run,
            film__isnull=False,
            identifier_type="imdb",
        ).select_related("film")

        # Collect distinct language annotations for each Film.
        film_languages = {}

        for appearance in appearances:
            language_name = extract_original_language(
                appearance.annotation
            )

            if language_name:
                film_languages.setdefault(
                    appearance.film_id, {}
                ).setdefault(language_name, appearance.film)

        # Separate safe assignments from conflicts and unsupported values.
        assignments = []
        conflicts = []
        unsupported = []

        for languages in film_languages.values():
            film = next(iter(languages.values()))

            if len(languages) > 1:
                conflicts.append((film, sorted(languages.keys())))
                continue

            language_name = next(iter(languages))
            language_code = LANGUAGE_MAPPINGS.get(language_name)

            if not language_code:
                unsupported.append((film, language_name))
                continue

            # Never overwrite an existing manually curated language.
            if film.original_language_id is not None:
                continue

            assignments.append((film, language_name, language_code))

        # Display the proposed operation.
        self.stdout.write("Original-language backfill report")
        self.stdout.write("----------------------------------")
        self.stdout.write(f"Import run: {import_run.pk}")
        self.stdout.write(f"Source appearances examined: {appearances.count()}")
        self.stdout.write(f"Proposed assignments: {len(assignments)}")
        self.stdout.write(f"Conflicts skipped: {len(conflicts)}")
        self.stdout.write(f"Unsupported languages skipped: {len(unsupported)}")

        for film, languages in conflicts:
            self.stdout.write(
                self.style.WARNING(
                    f"Conflict: {film.title} — {', '.join(languages)}"
                )
            )

        for film, language_name in unsupported:
            self.stdout.write(
                self.style.WARNING(
                    f"Unsupported language: {film.title} — {language_name}"
                )
            )

        # Default to dry-run unless --apply was supplied.
        if not options["apply"]:
            self.stdout.write(
                self.style.WARNING(
                    "DRY RUN: no database changes were made. "
                    "Use --apply to apply the assignments."
                )
            )
            return

        # Apply all safe assignments as one database transaction.
        with transaction.atomic():
            for film, language_name, language_code in assignments:
                language, created = Language.objects.get_or_create(
                    code=language_code,
                    defaults={"name": language_name},
                )

                film.original_language = language
                film.save(update_fields=["original_language"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Backfill completed. Assigned {len(assignments)} Films."
            )
        )
