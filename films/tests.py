
from django.test import TestCase
from films.models import Film, Language, Representation
from django.db.models import ProtectedError
from django.db import IntegrityError, transaction


class LanguageModelTest(TestCase):

    def test_language_creation(self):
        language = Language.objects.create(
            name="English",
            code="en"
        )

        self.assertEqual(language.name, "English")
        self.assertEqual(language.code, "en")

    def test_language_string_representation(self):
        language = Language.objects.create(
            name="French",
            code="fr"
        )

        self.assertEqual(str(language), "French")

    def test_language_name_must_be_unique(self):
        Language.objects.create(name="English", code="en")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Language.objects.create(name="English", code="eng")

    def test_language_code_must_be_unique(self):
        Language.objects.create(name="English", code="en")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Language.objects.create(name="British English", code="en")


class FilmModelTest(TestCase):

    def test_film_creation(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire",
            release_date="2019-05-19",
            runtime=122
        )

        self.assertEqual(film.title, "Portrait of a Lady on Fire")
        self.assertEqual(film.runtime, 122)

    def test_films_can_have_duplicate_titles(self):
        Film.objects.create(title="The Stranger")
        Film.objects.create(title="The Stranger")

        self.assertEqual(
            Film.objects.filter(title="The Stranger").count(),
            2
        )

    def test_film_can_be_created_without_external_identifiers(self):
        film = Film.objects.create(title="Test Film")

        self.assertEqual(film.imdb_id, None)
        self.assertEqual(film.tmdb_id, None)
        self.assertEqual(film.tvdb_id, None)

    def test_film_can_have_original_language(self):
        language = Language.objects.create(
            name="French",
            code="fr"
        )

        film = Film.objects.create(
            title="Portrait of a Lady on Fire",
            original_language=language
        )

        self.assertEqual(film.original_language, language)

    def test_film_can_exist_without_original_language(self):
        film = Film.objects.create(title="Unknown Language Film")

        self.assertEqual(film.original_language, None)

    def test_language_cannot_be_deleted_when_used_by_film(self):
        language = Language.objects.create(
            name="French",
            code="fr"
        )

        Film.objects.create(
            title="Portrait of a Lady on Fire",
            original_language=language
        )

        with self.assertRaises(ProtectedError):
            language.delete()

    def test_imdb_id_must_be_unique(self):
        Film.objects.create(title="Film One", imdb_id="tt1234567")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Film.objects.create(title="Film Two", imdb_id="tt1234567")

    def test_tmdb_id_must_be_unique(self):
        Film.objects.create(title="Film One", tmdb_id="12345")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Film.objects.create(title="Film Two", tmdb_id="12345")

    def test_tvdb_id_must_be_unique(self):
        Film.objects.create(title="Film One", tvdb_id="67890")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Film.objects.create(title="Film Two", tvdb_id="67890")

    def test_created_at_is_set_when_film_is_created(self):
        film = Film.objects.create(title="Timestamp Test")

        self.assertTrue(film.created_at)

    def test_updated_at_is_set_when_film_is_created(self):
        film = Film.objects.create(title="Timestamp Test")

        self.assertTrue(film.updated_at)

    def test_representation_can_be_associated_with_multiple_films(self):
        representation = Representation.objects.create(
            name="Bisexual",
            code="Bi",
            category="sexual_orientation",
            definition="Attraction to more than one gender."
        )

        film_one = Film.objects.create(title="Film One")
        film_two = Film.objects.create(title="Film Two")

        film_one.representations.add(representation)
        film_two.representations.add(representation)

        self.assertEqual(representation.films.count(), 2)
        self.assertIn(film_one, representation.films.all())
        self.assertIn(film_two, representation.films.all())


class RepresentationModelTest(TestCase):

    def test_representation_creation(self):
        representation = Representation.objects.create(
            name="Bisexual",
            code="Bi",
            category="sexual_orientation",
            definition="Attraction to more than one gender",
        )

        self.assertIsInstance(representation, Representation)
        self.assertEqual(representation.name, "Bisexual")
        self.assertEqual(representation.code, "Bi")
        self.assertEqual(representation.category, "sexual_orientation")

    def test_representation_string_representation(self):
        representation = Representation.objects.create(
            name="Non-binary",
            code="NB",
            category="gender_identity",
            definition="A gender identity that is not exclusively male or female.",
        )

        self.assertEqual(str(representation), "Non-binary")

    def test_nb_is_retained_as_non_binary_code(self):
        representation = Representation.objects.create(
            name="Non-binary",
            code="NB",
            category="gender_identity",
            definition="A gender identity that is not exclusively male or female.",
        )

        self.assertEqual(representation.code, "NB")
        self.assertEqual(representation.name, "Non-binary")

    def test_representation_category_choices(self):
        choices = Representation.CATEGORY_CHOICES
        self.assertEqual(len(choices), 10)
        self.assertIn(("sexual_orientation", "Sexual orientation"), choices)
        self.assertIn(("gender_identity", "Gender identity"), choices)
        self.assertIn(("romantic_orientation", "Romantic orientation"), choices)
        self.assertIn(("sex_characteristics", "Sex characteristics"), choices)
        self.assertIn(("broader_identity", "Broader identity"), choices)
        self.assertIn(("gender_expression", "Gender expression"), choices)
        self.assertIn(("performance_and_culture", "Performance and culture"), choices)
        self.assertIn(("relationship_identity", "Relationship identity"), choices)
        self.assertIn(("umbrella_classification", "Umbrella classification"), choices)
        self.assertIn(("descriptive_metadata", "Descriptive metadata"), choices)

    def test_film_can_have_multiple_representations(self):
        film = Film.objects.create(title="Test Film")

        bisexual = Representation.objects.create(
            name="Bisexual",
            code="Bi",
            category="sexual_orientation",
            definition="Attraction to more than one gender."
        )

        transgender = Representation.objects.create(
            name="Transgender",
            code="T",
            category="gender_identity",
            definition="A gender identity different from sex assigned at birth."
        )

        film.representations.add(bisexual, transgender)

        self.assertEqual(film.representations.count(), 2)
        self.assertIn(bisexual, film.representations.all())
        self.assertIn(transgender, film.representations.all())
