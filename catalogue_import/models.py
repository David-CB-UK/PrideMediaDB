from django.db import models


class CatalogueSource(models.Model):
    """
    Identifies an external catalogue or data source used
    to populate or reconcile PrideMediaDB records.
    """
    # Identifies the source, e.g. Kometa Master Catalogue.
    name = models.CharField(max_length=100, unique=True)
    # Allows a source to be deactivated without deleting its history.
    source_type = models.CharField(max_length=30)
    # Optional explanation of the source.
    description = models.TextField(blank=True)
    # Allows a source to be deactivated without deleting its history.
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class ImportRun(models.Model):
    """
    Records an individual attempt to import a catalogue source,
    including the file version and the outcome.
    """

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("running", "Running"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    source = models.ForeignKey(
        CatalogueSource,
        on_delete=models.PROTECT,
        related_name="import_runs"
    )

    source_filename = models.CharField(max_length=255)

    source_sha256 = models.CharField(max_length=64)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    started_at = models.DateTimeField(auto_now_add=True)

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.source.name} - {self.source_filename} ({self.status})"

class SourceAppearance(models.Model):
    """
    Preserves an individual occurrence of a work in a source
    catalogue, whether or not it has been matched to a Film.
    """

    import_run = models.ForeignKey(
        ImportRun,
        on_delete=models.PROTECT,
        related_name="appearances"
    )

    film = models.ForeignKey(
        "films.Film",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="source_appearances"
    )

    source_collection = models.CharField(max_length=255)

    identifier_type = models.CharField(max_length=30, blank=True)

    identifier_value = models.CharField(max_length=255, blank=True)

    title = models.CharField(max_length=255, blank=True)

    release_year = models.PositiveIntegerField(null=True, blank=True)

    annotation = models.TextField(blank=True)

    source_position = models.PositiveIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title or 'Unidentified work'} - {self.source_collection}"

class TMDbEnrichmentAttempt(models.Model):
    """Records the outcome of an individual TMDb enrichment attempt."""

    STATUS_CHOICES = [
        ("success", "Success"),
        ("unmatched", "Unmatched"),
        ("ambiguous", "Ambiguous"),
        ("error", "Error"),
    ]

    film = models.ForeignKey(
        "films.Film",
        on_delete=models.CASCADE,
        related_name="tmdb_enrichment_attempts",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
    )

    tmdb_id = models.CharField(
        max_length=20,
        blank=True,
    )

    reason = models.TextField(blank=True)

    artwork_status = models.CharField(
        max_length=20,
        choices=[
            ("success", "Success"),
            ("error", "Error"),
            ("skipped", "Skipped"),
        ],
        default="skipped",
    )

    artwork_reason = models.TextField(blank=True)

    artwork_records_processed = models.PositiveIntegerField(default=0)

    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attempted_at"]

        indexes = [
            models.Index(fields=["film", "status"]),
            models.Index(fields=["status", "attempted_at"]),
        ]

    def __str__(self):
        return f"{self.film.title} - TMDb {self.status}"