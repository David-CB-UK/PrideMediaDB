from django.db import models
from cloudinary.models import CloudinaryField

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
    tagline = models.CharField(max_length=500, blank=True)
    # The language in which the film was originally produced. This is a foreign key to the Language model.
    original_language = models.ForeignKey(
        Language,
        on_delete=models.PROTECT,  # Prevents deletion of a language used by existing films.
        null=True,
        blank=True,
        related_name='films'  # Allows retrieval of all films associated with a language.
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

    # Timestamp fields to track when a film record was created and last updated.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the film title for readable display."""
        return self.title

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
