
"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from catalogue_import.models import TMDbEnrichmentAttempt
from catalogue_import.tmdb.enrichment import TMDbEnrichmentService
from films.models import Film


class Command(BaseCommand):
    """Enrich catalogue films using their existing external identifiers."""

    help = "Enrich films with TMDb metadata using IMDb or TMDb IDs."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=100,
            help="Maximum number of films to process (default: 100).",
        )

        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply enrichment. Without this option, run a dry-run.",
        )

        parser.add_argument(
            "--retry-failed",
            action="store_true",
            help="Retry films whose latest attempt was unsuccessful.",
        )

        parser.add_argument(
            "--retry-errors",
            action="store_true",
            help="Retry only films whose latest attempt had an error.",
        )

    def handle(self, *args, **options):
        limit = options["limit"]

        if limit < 1:
            raise CommandError("--limit must be at least 1.")

        # Films without either identifier remain valid catalogue records.
        awaiting_identification = Film.objects.filter(
            Q(imdb_id__isnull=True) | Q(imdb_id=""),
            Q(tmdb_id__isnull=True) | Q(tmdb_id=""),
        ).count()

        # Only films with an identifier can be processed by this service.
        candidates = Film.objects.filter(
            Q(imdb_id__isnull=False) & ~Q(imdb_id="")
            | Q(tmdb_id__isnull=False) & ~Q(tmdb_id="")
        ).order_by("pk")

        # Read attempt history to determine which films are eligible.
        attempts = TMDbEnrichmentAttempt.objects.order_by(
            "film_id",
            "-attempted_at",
            "-pk",
        )

        latest_attempts = {}
        successful_films = set()

        for attempt in attempts:
            if attempt.status == "success":
                successful_films.add(attempt.film_id)

            if attempt.film_id not in latest_attempts:
                latest_attempts[attempt.film_id] = attempt

        eligible_films = []

        for film in candidates:
            previous_attempt = latest_attempts.get(film.pk)

            # Successful films are never automatically re-enriched.
            if film.pk in successful_films:
                continue

            # Targeted error retry: exclude all other films.
            if options["retry_errors"]:
                if previous_attempt and previous_attempt.status == "error":
                    eligible_films.append(film)
                continue

            # Normal processing: include films never attempted.
            if previous_attempt is None:
                eligible_films.append(film)
                continue

            # General retry: include previously unsuccessful films.
            if options["retry_failed"]:
                eligible_films.append(film)

        batch = eligible_films[:limit]

        # Report the proposed operation.
        self.stdout.write("TMDb enrichment report")
        self.stdout.write("----------------------")
        self.stdout.write(f"Films awaiting identification: {awaiting_identification}")
        self.stdout.write(f"Eligible films: {len(eligible_films)}")
        self.stdout.write(f"Batch size: {len(batch)}")
        self.stdout.write(f"Batch limit: {limit}")

        if options["retry_errors"]:
            self.stdout.write("Retry errors only: Yes")
        elif options["retry_failed"]:
            self.stdout.write("Retry failed attempts: Yes")
        else:
            self.stdout.write("Retry failed attempts: No")

        if not options["apply"]:
            self.stdout.write(
                self.style.WARNING(
                    "DRY RUN: no API requests or database changes were made. "
                    "Use --apply to proceed."
                )
            )
            return

        if not batch:
            self.stdout.write("No eligible films to process.")
            return

        service = TMDbEnrichmentService()

        totals = {
            "success": 0,
            "unmatched": 0,
            "ambiguous": 0,
            "error": 0,
        }

        for film in batch:
            self.stdout.write(f"Processing: {film.title} (ID {film.pk})")

            try:
                result = service.enrich_film(film)
                status = result.get("status", "error")
                reason = result.get("reason", "")

                if status not in totals:
                    status = "error"
                    reason = reason or "Unexpected enrichment result."

            except Exception as error:
                status = "error"
                reason = str(error)
                result = {}

            # Record artwork processing separately from film enrichment.
            artwork_result = result.get("artwork") or {}

            artwork_status = artwork_result.get("status", "skipped")
            artwork_reason = artwork_result.get("reason", "")
            artwork_records_processed = artwork_result.get(
                "records_processed",
                0,
            )

            # Keep unexpected artwork statuses within the model choices.
            if artwork_status not in {"success", "error", "skipped"}:
                artwork_status = "error"
                artwork_reason = (
                    artwork_reason or "Unexpected artwork processing result."
                )

            TMDbEnrichmentAttempt.objects.create(
                film=film,
                status=status,
                tmdb_id=result.get("tmdb_id") or "",
                reason=reason,
                artwork_status=artwork_status,
                artwork_reason=artwork_reason,
                artwork_records_processed=artwork_records_processed,
            )

            totals[status] += 1

        self.stdout.write("")
        self.stdout.write("TMDb enrichment results")
        self.stdout.write("-----------------------")

        for status, count in totals.items():
            self.stdout.write(f"{status.capitalize()}: {count}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Batch completed. Processed {len(batch)} films."
            )
        )
