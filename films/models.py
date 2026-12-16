from django.db import models

# Create your models here.

class Language(models.Model):
    """Stores languages used to identify a film's original language."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        """Return the language name for readable display."""
        return self.name

class Film(models.Model):
    """Stores the core information for a film."""
    title = models.CharField(max_length=255)
    original_title = models.CharField(max_length=255, blank=True)
    release_date = models.DateField(null=True, blank=True)
    runtime = models.PositiveIntegerField(null=True, blank=True)
    synopsis = models.TextField(blank=True)
    tagline = models.CharField(max_length=500, blank=True)
    original_language = models.ForeignKey(
        Language,
        on_delete=models.PROTECT,  # Prevents deletion of a language used by existing films.
        null=True,
        blank=True,
        related_name='films'  # Allows retrieval of all films associated with a language.
    )

    # LGBTQ+ representations associated with this film.
    representations = models.ManyToManyField(
        'Representation',
        blank=True,
        related_name='films'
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

class Representation(models.Model):
    """Stores LGBTQ+ identity and representation categories."""

    # Approved categories used to classify representations.
    CATEGORY_CHOICES = [
        ('sexual_orientation', 'Sexual orientation'),
        ('romantic_orientation', 'Romantic orientation'),
        ('gender_identity', 'Gender identity'),
        ('sex_characteristics', 'Sex characteristics'),
        ('broader_identity', 'Broader identity'),
        ('gender_expression', 'Gender expression'),
        ('performance_and_culture', 'Performance and culture'),
        ('relationship_identity', 'Relationship identity'),
        ('umbrella_classification', 'Umbrella classification'),
        ('descriptive_metadata', 'Descriptive metadata'),
    ]

    # Full display name of the representation.
    name = models.CharField(max_length=100, unique=True)
    # Short, unique code used to identify the representation.
    code = models.CharField(max_length=20, unique=True)

    # Main classification category for the representation.
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    # Explanation of the identity or representation category.
    definition = models.TextField()
    # Alternative names and search terms for the representation.
    aliases = models.JSONField(default=list, blank=True)

    # Name of the associated pride flag, where applicable.
    flag_name = models.CharField(max_length=100, blank=True)
    # Reference to the pride flag image, stored locally or hosted externally.
    flag_reference = models.CharField(max_length=500, blank=True)

    # Additional context, terminology clarifications and classification notes.         - ADD THIS TO FILM section
    # notes = models.TextField(blank=True)

    # Approved categories used to classify representations.



    def __str__(self):
        """Return the representation name for readable display."""
        return self.name
