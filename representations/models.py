from django.db import models
from cloudinary.models import CloudinaryField

# Create your models here.

class Representation(models.Model):
    """Stores LGBTQ+ identity and representation categories."""

    # Categories used to classify representations.
    CATEGORY_CHOICES = [
        ('sexual_orientation', 'Sexual orientation'),
        ('romantic_orientation', 'Romantic orientation'),
        ('gender_identity', 'Gender identity'),
        ('sex_characteristics', 'Sex characteristics'),
        ('broader_identity', 'Broader identity'),
        ('gender_expression', 'Gender expression'),
        ('performance_and_culture', 'Performance and culture'),
        ('subculture', 'Subculture'),
        ('relationship_identity', 'Relationship identity'),
        ('umbrella_classification', 'Umbrella classification'),
        ('descriptive_metadata', 'Descriptive metadata'),
        ('narrative_representation', 'Narrative representation'),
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
    # Stores the representation's pride flag image on Cloudinary.
    flag_image = CloudinaryField('image', blank=True)
    # Reference to the pride flag image, stored locally or hosted externally.
    flag_reference = models.CharField(max_length=500, blank=True)

    def __str__(self):
        """Return the representation name for readable display."""
        return self.name

    # Tells Django to keep using the existing films_representation database table after changed app location
    class Meta:
        db_table = 'films_representation'
