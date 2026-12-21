
from django.test import TestCase
from films.models import Film, Language, Country, Collection, CollectionMembership
from representations.models import Representation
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


class CountryModelTest(TestCase):

    def test_country_creation(self):
        country = Country.objects.create(
            name="United Kingdom",
            code="UK"
        )

        self.assertEqual(country.name, "United Kingdom")
        self.assertEqual(country.code, "UK")

    def test_country_name_must_be_unique(self):
        Country.objects.create(name="United Kingdom", code="UK")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Country.objects.create(name="United Kingdom", code="UK-GB")

    def test_country_code_must_be_unique(self):
        Country.objects.create(name="United Kingdom", code="UK")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Country.objects.create(name="Another Country", code="UK")


class FilmModelTest(TestCase):

    def test_film_creation(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire",
            release_date="2019-05-19",
            runtime=122
        )

        self.assertEqual(film.title, "Portrait of a Lady on Fire")
        self.assertEqual(film.runtime, 122)

    def test_film_can_store_release_year(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire",
            release_year=2019,
            release_date="2019-05-19"
        )

        self.assertEqual(film.release_year, 2019)
        self.assertEqual(str(film.release_date), "2019-05-19")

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

    def test_film_can_have_multiple_countries(self):
        film = Film.objects.create(title="Test Film")

        uk = Country.objects.create(name="United Kingdom", code="UK")
        france = Country.objects.create(name="France", code="FR")

        film.countries.add(uk, france)

        self.assertEqual(film.countries.count(), 2)
        self.assertIn(uk, film.countries.all())
        self.assertIn(france, film.countries.all())

    def test_country_can_be_associated_with_multiple_films(self):
        country = Country.objects.create(
            name="United Kingdom",
            code="UK"
        )

        film_one = Film.objects.create(title="Film One")
        film_two = Film.objects.create(title="Film Two")

        film_one.countries.add(country)
        film_two.countries.add(country)

        self.assertEqual(
            Film.objects.filter(countries=country).count(),
            2
        )

    def test_film_can_exist_without_countries(self):
        film = Film.objects.create(title="Unknown Country Film")

        self.assertEqual(film.countries.count(), 0)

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

    def test_film_can_be_marked_as_needing_enrichment(self):
        film = Film.objects.create(
            title="Test Film",
            needs_enrichment=True
        )

        self.assertTrue(film.needs_enrichment)


class CollectionModelTest(TestCase):

    def test_collection_creation(self):
        collection = Collection.objects.create(
            name="Christmas LGBTQ"
        )

        self.assertEqual(collection.name, "Christmas LGBTQ")
        self.assertEqual(str(collection), "Christmas LGBTQ")

    def test_collection_name_must_be_unique(self):
        Collection.objects.create(name="Christmas LGBTQ")

        # Check that attempting to create a duplicate collection raises a database error.
        with self.assertRaises(IntegrityError):
            # transaction.atomic() tells Django to treat a group of database operations as one transaction;
            # Isolate the database operation so the transaction can roll back on failure.
            with transaction.atomic():
                Collection.objects.create(name="Christmas LGBTQ")

    def test_collection_can_have_a_parent_collection(self):
        parent = Collection.objects.create(
            name="Boys on Film"
        )

        child = Collection.objects.create(
            name="Boys on Film 1",
            parent=parent
        )

        self.assertEqual(child.parent, parent)

    def test_parent_collection_can_access_child_collections(self):
        parent = Collection.objects.create(
            name="Boys on Film"
        )

        child_one = Collection.objects.create(
            name="Boys on Film 1",
            parent=parent
        )

        child_two = Collection.objects.create(
            name="Boys on Film 2",
            parent=parent
        )

        self.assertEqual(parent.child_collections.count(), 2)
        self.assertIn(child_one, parent.child_collections.all())
        self.assertIn(child_two, parent.child_collections.all())

    def test_collection_stores_kometa_metadata(self):
        metadata = {
            "builders": ["imdb_id", "tmdb_collection"],
            "configuration": {
                "sort_title": "!BoF01",
                "item_genre": ["LGBTQ+"],
            },
        }

        collection = Collection.objects.create(
            name="Boys On Film",
            kometa_metadata=metadata,
        )

        self.assertEqual(collection.kometa_metadata, metadata)


class CollectionMembershipModelTest(TestCase):

    def test_collection_membership_creation(self):
        collection = Collection.objects.create(
            name="Boys on Film 1"
        )

        film = Film.objects.create(
            title="Test Short Film",
            imdb_id="tt1234567"
        )

        membership = CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=0,
            annotation="# Test Short Film (2020) [Short]"
        )

        self.assertEqual(membership.collection, collection)
        self.assertEqual(membership.film, film)
        self.assertEqual(membership.position, 0)
        self.assertEqual(
            membership.annotation,
            "# Test Short Film (2020) [Short]"
        )

    def test_film_can_appear_twice_in_same_collection(self):
        collection = Collection.objects.create(
            name="LGBTQ+ Collection"
        )

        film = Film.objects.create(
            title="Test Film",
            imdb_id="tt1234567"
        )

        CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=10,
            annotation="# Test Film (2020)"
        )

        CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=20,
            annotation="# Test Film (2020) [Short]"
        )

        self.assertEqual(collection.memberships.count(), 2)

    def test_repeated_memberships_preserve_separate_annotations(self):
        collection = Collection.objects.create(
            name="LGBTQ+ Collection"
        )

        film = Film.objects.create(
            title="Test Film",
            imdb_id="tt1234567"
        )

        CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=10,
            annotation="# Test Film (2020)"
        )

        CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=20,
            annotation="# Test Film (2020) [Short]"
        )

        memberships = collection.memberships.order_by("position")

        self.assertEqual(memberships[0].position, 10)
        self.assertEqual(memberships[1].position, 20)

        self.assertEqual(
            memberships[0].annotation,
            "# Test Film (2020)"
        )

        self.assertEqual(
            memberships[1].annotation,
            "# Test Film (2020) [Short]"
        )

    def test_membership_can_be_marked_as_kometa_managed(self):
        collection = Collection.objects.create(name="Boys On Film")
        film = Film.objects.create(title="Test Film")

        membership = CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=1,
            kometa_managed=True,
        )

        self.assertTrue(membership.kometa_managed)

    def test_membership_defaults_to_not_kometa_managed(self):
        collection = Collection.objects.create(name="Manual Collection")
        film = Film.objects.create(title="Manual Film")

        membership = CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=1,
        )

        self.assertFalse(membership.kometa_managed)

    def test_membership_can_be_marked_as_needing_review(self):
        collection = Collection.objects.create(name="Boys On Film")
        film = Film.objects.create(title="Test Film")

        membership = CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=1,
            needs_review=True,
        )

        self.assertTrue(membership.needs_review)

    def test_membership_can_record_when_removed_from_kometa(self):
        collection = Collection.objects.create(name="Boys On Film")
        film = Film.objects.create(title="Test Film")

        membership = CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=1,
        )

        self.assertIsNone(membership.removed_from_kometa_at)

    def test_membership_defaults_to_not_needing_review(self):
        collection = Collection.objects.create(name="Manual Collection")
        film = Film.objects.create(title="Manual Film")

        membership = CollectionMembership.objects.create(
            collection=collection,
            film=film,
            position=1,
        )

        self.assertFalse(membership.needs_review)
