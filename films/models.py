from django.db import models, transaction
from django.utils import timezone
from cloudinary.models import CloudinaryField
from django.core.exceptions import ValidationError

# Create your models here.

class Language(models.Model):
    """Stores languages used to identify a film's original language."""
    # Name of the language.
    name = models.CharField(max_length=100, unique=True)
    # Short code identifier for language.
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        """Return the language name for readable display."""
        return self.name

class Country(models.Model):
    """Stores countries associated with films."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        """Return the country name for readable display."""
        return self.name


class Collection(models.Model):
    """Stores groups of films, such as Christmas LGBTQ and Boys on Film series."""

    name = models.CharField(max_length=255, unique=True)
    kometa_metadata = models.JSONField(default=dict, blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='child_collections'
    )

    def __str__(self):
        """Return the collection name for readable display."""
        return self.name

class Film(models.Model):
    """Stores the core information for a film."""
    # Film's display title
    title = models.CharField(max_length=255)
    # Film's original title, if different from the display title.
    original_title = models.CharField(max_length=255, blank=True)
    release_date = models.DateField(null=True, blank=True)
    release_year = models.PositiveIntegerField(null=True, blank=True)
    # Indicates whether the film record needs further catalogue information.
    needs_enrichment = models.BooleanField(default=False)

    # Duration of the film in minutes.
    runtime = models.PositiveIntegerField(null=True, blank=True)
    synopsis = models.TextField(blank=True)

    # Stores the film's poster image on Cloudinary.
    featured_image = CloudinaryField('image', default='placeholder')
    class FeaturedImageSource(models.TextChoices):
        PLACEHOLDER = "placeholder", "Placeholder"
        MANUAL = "manual", "Manually curated"
        TMDB = "tmdb", "TMDb"
        OTHER = "other", "Other provider"

    featured_image_source = models.CharField(
        max_length=20,
        choices=FeaturedImageSource.choices,
        default=FeaturedImageSource.PLACEHOLDER
    )
    tagline = models.CharField(max_length=500, blank=True)

    # The language in which the film was originally produced.
    original_language = models.ForeignKey(
        Language,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='films'
    )

    # All languages spoken in the film.
    spoken_languages = models.ManyToManyField(
        Language,
        blank=True,
        related_name='spoken_in_films'
    )

    # Countries associated with this film.
    countries = models.ManyToManyField(
        Country,
        blank=True,
        related_name='films'
    )

    # LGBTQ+ representations associated with this film.
    representations = models.ManyToManyField(
        'representations.Representation',
        blank=True,
        related_name='films',
        db_table='films_film_representations'
    )

    # Currently, real-world IDs sit between 6 and 10 characters, making 20 a safe choice for database string field.
    imdb_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    tmdb_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    tvdb_id = models.CharField(max_length=20, unique=True, null=True, blank=True)

    # TMDb metadata
    tmdb_popularity = models.FloatField(null=True, blank=True)
    tmdb_vote_average = models.FloatField(null=True, blank=True)
    tmdb_vote_count = models.PositiveIntegerField(null=True, blank=True)

    budget = models.BigIntegerField(null=True, blank=True)
    revenue = models.BigIntegerField(null=True, blank=True)

    homepage = models.URLField(blank=True)
    status = models.CharField(max_length=50, blank=True)
    adult = models.BooleanField(null=True, blank=True)

    tmdb_last_synced_at = models.DateTimeField(null=True, blank=True)

    # Timestamp fields to track when a film record was created and last updated.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the film title for readable display."""
        return self.title

    # Genres associated with this film.
    genres = models.ManyToManyField(
        'Genre',
        blank=True,
        related_name='films'
    )

    # Keywords associated with this film.
    keywords = models.ManyToManyField(
        'Keyword',
        blank=True,
        related_name='films'
    )

    # Production companies associated with this film.
    production_companies = models.ManyToManyField(
        'ProductionCompany',
        blank=True,
        related_name='films'
    )

class FilmArtwork(models.Model):
    """Stores additional artwork associated with a film."""

    class ArtworkType(models.TextChoices):
        POSTER = "poster", "Poster"
        BACKDROP = "backdrop", "Backdrop"
        STILL = "still", "Still"
        LOGO = "logo", "Logo"
        BANNER = "banner", "Banner"

    film = models.ForeignKey(
        Film,
        on_delete=models.CASCADE,
        related_name="artworks"
    )

    artwork_type = models.CharField(
        max_length=20,
        choices=ArtworkType.choices
    )

    # Identifies the provider, such as TMDb or a future backup source.
    source_provider = models.CharField(max_length=30)

    # Stores the provider's image path or reference, not a constructed image URL.
    source_reference = models.CharField(max_length=500)

    # Image dimensions supplied by the artwork provider.
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)

    # Language associated with the artwork, where supplied.
    language_code = models.CharField(
        max_length=10,
        null=True,
        blank=True
    )

    # Provider-supplied artwork rating and number of votes.
    source_rating = models.FloatField(null=True, blank=True)
    source_rating_count = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    # Stores the downloaded artwork in Cloudinary when available.
    image = CloudinaryField(
        "image",
        blank=True,
        null=True
    )

    # Indicates whether this artwork is the selected image for its type.
    is_selected = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["film", "source_provider", "source_reference"],
                name="unique_film_artwork_source"
            ),
            models.UniqueConstraint(
                fields=["film", "artwork_type"],
                condition=models.Q(is_selected=True),
                name="unique_selected_artwork_per_film_type"
            )
        ]

    def __str__(self):
        return f"{self.get_artwork_type_display()} for {self.film.title}"

    def select_for_display(self, *, override_manual=False):
        """Select artwork and synchronise the displayed poster when appropriate."""

        if self.pk is None:
            raise ValueError(
                "Artwork must be saved before it can be selected."
            )

        # Artwork must have an uploaded image before selection.
        if not self.image:
            raise ValidationError(
                "Artwork must have a Cloudinary image before it "
                "can be selected."
            )

        with transaction.atomic():
            # Lock the film while changing its artwork selection.
            film = Film.objects.select_for_update().get(pk=self.film_id)

            # Protect manually curated posters from automatic replacement.
            if (
                self.artwork_type == self.ArtworkType.POSTER
                and film.featured_image_source == Film.FeaturedImageSource.MANUAL
                and not override_manual
            ):
                raise ValidationError(
                    "This film has a manually curated poster. "
                    "An explicit override is required."
                )

            now = timezone.now()

            # Deselect previously selected artwork of the same type.
            type(self).objects.filter(
                film_id=self.film_id,
                artwork_type=self.artwork_type,
                is_selected=True
            ).exclude(pk=self.pk).update(
                is_selected=False,
                updated_at=now
            )

            # Select this artwork.
            self.is_selected = True
            self.updated_at = now
            self.save(update_fields=["is_selected", "updated_at"])

            # Synchronise a selected poster with the Film display field.
            if self.artwork_type == self.ArtworkType.POSTER and self.image:

                film.featured_image = self.image

                provider = self.source_provider.casefold()

                if provider == "tmdb":
                    film.featured_image_source = (
                        Film.FeaturedImageSource.TMDB
                    )
                elif provider == "manual":
                    film.featured_image_source = (
                        Film.FeaturedImageSource.MANUAL
                    )
                else:
                    film.featured_image_source = (
                        Film.FeaturedImageSource.OTHER
                    )

                film.save(update_fields=[
                    "featured_image",
                    "featured_image_source",
                    "updated_at"
                ])

class ProductionCompany(models.Model):
    """A production company recorded by TMDb."""

    tmdb_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=255)
    origin_country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='production_companies'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Keyword(models.Model):
    """A film keyword recorded by TMDb."""

    tmdb_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Genre(models.Model):
    """A film genre recorded by TMDb."""

    tmdb_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class CollectionMembership(models.Model):
    """Links films to collections while preserving their source appearances."""

    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        related_name='memberships'
    )

    film = models.ForeignKey(
        Film,
        on_delete=models.CASCADE,
        related_name='collection_memberships'
    )

    position = models.PositiveIntegerField()

    # Preserve the original Kometa annotation, including titles, years, [Short] markers and representation codes.
    annotation = models.TextField(blank=True)

    # Identify whether this collection membership is managed by the Kometa importer.
    kometa_managed = models.BooleanField(default=False)

    # Flag memberships that require manual review during catalogue reconciliation.
    needs_review = models.BooleanField(default=False)
    # Record when a Kometa-managed membership disappears from the source YAML.
    removed_from_kometa_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        """Return the film and collection names for readable display."""
        return f"{self.film.title} in {self.collection.name}"

    # TODO:
    # Additional context, terminology clarifications and classification notes.         - ADD THIS TO FILM section
    # notes = models.TextField(blank=True)
