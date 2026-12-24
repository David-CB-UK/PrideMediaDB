from django.db import models
from cloudinary.models import CloudinaryField


class ClassificationAuthority(models.Model):
    """Stores organisations responsible for film classifications."""

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10)
    website = models.URLField(blank=True)

    def __str__(self):
        """Return the authority name for readable display."""
        return self.name

class Classification(models.Model):
    """Stores classification categories belonging to an authority."""

    authority = models.ForeignKey(
        ClassificationAuthority,
        on_delete=models.PROTECT,
        related_name='classifications'
    )
    code = models.CharField(max_length=10)
    symbol = CloudinaryField('image', blank=True)
    # Stores the path to the classification symbol static image.
    symbol_reference = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    is_historical = models.BooleanField(default=False)

    def __str__(self):
        """Return the classification code and authority."""
        return f'{self.authority.code}: {self.code}'

class FilmClassification(models.Model):
    """Stores a film's classification status and classification record."""

    STATUS_CHOICES = [
        ('classified', 'Classified'),
        ('not_rated', 'NR - Not Rated'),
        ('unknown', 'Unknown'),
        ('exempt', 'Exempt'),
    ]

    film = models.ForeignKey(
        'films.Film',
        on_delete=models.CASCADE,
        related_name='classifications'
    )

    authority = models.ForeignKey(
        ClassificationAuthority,
        on_delete=models.PROTECT,
        related_name='film_classifications'
    )

    classification = models.ForeignKey(
        Classification,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='film_classifications'
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='unknown')
    release_date = models.DateField(null=True, blank=True)
    source = models.CharField(max_length=100, blank=True)
    source_reference = models.CharField(max_length=255, blank=True)
    verified = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the film title and classification status."""
        return f'{self.film.title} - {self.status}'

class ContentDescriptor(models.Model):
    """Stores reusable film content-advice categories."""

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        """Return the descriptor name."""
        return self.name

class ClassificationAdvice(models.Model):
    """Stores film-specific content advice from a classification source."""

    film_classification = models.ForeignKey(
        FilmClassification,
        on_delete=models.CASCADE,
        related_name='content_advice'
    )

    descriptor = models.ForeignKey(
        ContentDescriptor,
        on_delete=models.PROTECT,
        related_name='classification_advice'
    )

    advice = models.TextField(blank=True)
    source = models.CharField(max_length=100, blank=True)
    source_reference = models.CharField(max_length=255, blank=True)
    verified = models.BooleanField(default=False)

    def __str__(self):
        """Return the film title and descriptor."""
        return f'{self.film_classification.film.title} - {self.descriptor.name}'