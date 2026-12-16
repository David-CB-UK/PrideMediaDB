from django.db import models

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

class Film(models.Model):
    """Stores the core information for a film."""
    # Film's display title
    title = models.CharField(max_length=255)
    # Film's original title, if different from the display title.
    original_title = models.CharField(max_length=255, blank=True)
    release_date = models.DateField(null=True, blank=True)
    # Duration of the film in minutes.
    runtime = models.PositiveIntegerField(null=True, blank=True)
    synopsis = models.TextField(blank=True)
    tagline = models.CharField(max_length=500, blank=True)
    # The language in which the film was originally produced. This is a foreign key to the Language model.
    original_language = models.ForeignKey(
        Language,
        on_delete=models.PROTECT,  # Prevents deletion of a language used by existing films.
        null=True,
        blank=True,
        related_name='films'  # Allows retrieval of all films associated with a language.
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


    # TODO:
    # Additional context, terminology clarifications and classification notes.         - ADD THIS TO FILM section
    # notes = models.TextField(blank=True)