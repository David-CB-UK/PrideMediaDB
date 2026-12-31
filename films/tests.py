
from django.test import TestCase
from films.models import Film, Language, Country, Collection, CollectionMembership, Genre, Keyword, ProductionCompany
from films import models
from representations.models import Representation
from django.db.models import ProtectedError
from django.db import IntegrityError, transaction
from django.core.exceptions import ValidationError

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

class GenreModelTest(TestCase):

    def test_genre_creation(self):
        genre = Genre.objects.create(
            tmdb_id=35,
            name="Comedy"
        )

        self.assertEqual(genre.tmdb_id, 35)
        self.assertEqual(genre.name, "Comedy")

    def test_genre_string_representation(self):
        genre = Genre.objects.create(
            tmdb_id=18,
            name="Drama"
        )

        self.assertEqual(str(genre), "Drama")

    def test_genre_tmdb_id_must_be_unique(self):
        Genre.objects.create(tmdb_id=35, name="Comedy")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Genre.objects.create(tmdb_id=35, name="Different Comedy")

    def test_genre_can_be_associated_with_multiple_films(self):
        genre = Genre.objects.create(tmdb_id=35, name="Comedy")

        film_one = Film.objects.create(title="Film One")
        film_two = Film.objects.create(title="Film Two")

        film_one.genres.add(genre)
        film_two.genres.add(genre)

        self.assertEqual(genre.films.count(), 2)
        self.assertIn(film_one, genre.films.all())
        self.assertIn(film_two, genre.films.all())

    def test_film_can_have_multiple_genres(self):
        film = Film.objects.create(title="Test Film")

        comedy = Genre.objects.create(tmdb_id=35, name="Comedy")
        drama = Genre.objects.create(tmdb_id=18, name="Drama")

        film.genres.add(comedy, drama)

        self.assertEqual(film.genres.count(), 2)
        self.assertIn(comedy, film.genres.all())
        self.assertIn(drama, film.genres.all())

    def test_film_can_exist_without_genres(self):
        film = Film.objects.create(title="Unknown Genre Film")

        self.assertEqual(film.genres.count(), 0)

class KeywordModelTest(TestCase):

    def test_keyword_creation(self):
        keyword = Keyword.objects.create(
            tmdb_id=12345,
            name="coming of age"
        )

        self.assertEqual(keyword.tmdb_id, 12345)
        self.assertEqual(keyword.name, "coming of age")

    def test_keyword_string_representation(self):
        keyword = Keyword.objects.create(
            tmdb_id=12346,
            name="friendship"
        )

        self.assertEqual(str(keyword), "friendship")

    def test_keyword_tmdb_id_must_be_unique(self):
        Keyword.objects.create(tmdb_id=12345, name="coming of age")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Keyword.objects.create(
                    tmdb_id=12345,
                    name="different keyword"
                )

    def test_keyword_can_be_associated_with_multiple_films(self):
        keyword = Keyword.objects.create(
            tmdb_id=12345,
            name="coming of age"
        )

        film_one = Film.objects.create(title="Film One")
        film_two = Film.objects.create(title="Film Two")

        film_one.keywords.add(keyword)
        film_two.keywords.add(keyword)

        self.assertEqual(keyword.films.count(), 2)
        self.assertIn(film_one, keyword.films.all())
        self.assertIn(film_two, keyword.films.all())

    def test_film_can_have_multiple_keywords(self):
        film = Film.objects.create(title="Test Film")

        friendship = Keyword.objects.create(
            tmdb_id=12345,
            name="friendship"
        )
        identity = Keyword.objects.create(
            tmdb_id=12346,
            name="identity"
        )

        film.keywords.add(friendship, identity)

        self.assertEqual(film.keywords.count(), 2)
        self.assertIn(friendship, film.keywords.all())
        self.assertIn(identity, film.keywords.all())

    def test_film_can_exist_without_keywords(self):
        film = Film.objects.create(title="Film Without Keywords")

        self.assertEqual(film.keywords.count(), 0)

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

class ProductionCompanyModelTest(TestCase):

    def test_production_company_creation(self):
        company = ProductionCompany.objects.create(
            tmdb_id=12345,
            name="Test Productions"
        )

        self.assertEqual(company.tmdb_id, 12345)
        self.assertEqual(company.name, "Test Productions")
        self.assertIsNone(company.origin_country)

    def test_production_company_string_representation(self):
        company = ProductionCompany.objects.create(
            tmdb_id=12346,
            name="Film Studios"
        )

        self.assertEqual(str(company), "Film Studios")

    def test_production_company_tmdb_id_must_be_unique(self):
        ProductionCompany.objects.create(
            tmdb_id=12345,
            name="Test Productions"
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                ProductionCompany.objects.create(
                    tmdb_id=12345,
                    name="Different Productions"
                )

    def test_production_company_can_have_an_origin_country(self):
        country = Country.objects.create(
            name="United Kingdom",
            code="GB"
        )

        company = ProductionCompany.objects.create(
            tmdb_id=12345,
            name="British Productions",
            origin_country=country
        )

        self.assertEqual(company.origin_country, country)
        self.assertIn(company, country.production_companies.all())

    def test_production_company_can_exist_without_origin_country(self):
        company = ProductionCompany.objects.create(
            tmdb_id=12346,
            name="International Productions"
        )

        self.assertIsNone(company.origin_country)

    def test_deleting_country_preserves_production_company(self):
        country = Country.objects.create(
            name="France",
            code="FR"
        )

        company = ProductionCompany.objects.create(
            tmdb_id=12347,
            name="French Productions",
            origin_country=country
        )

        country.delete()
        company.refresh_from_db()

        self.assertIsNone(company.origin_country)

    def test_production_company_can_be_associated_with_multiple_films(self):
        company = ProductionCompany.objects.create(
            tmdb_id=12345,
            name="Test Productions"
        )

        film_one = Film.objects.create(title="Film One")
        film_two = Film.objects.create(title="Film Two")

        film_one.production_companies.add(company)
        film_two.production_companies.add(company)

        self.assertEqual(company.films.count(), 2)
        self.assertIn(film_one, company.films.all())
        self.assertIn(film_two, company.films.all())

    def test_film_can_have_multiple_production_companies(self):
        film = Film.objects.create(title="Test Film")

        company_one = ProductionCompany.objects.create(
            tmdb_id=12345,
            name="Studio One"
        )
        company_two = ProductionCompany.objects.create(
            tmdb_id=12346,
            name="Studio Two"
        )

        film.production_companies.add(company_one, company_two)

        self.assertEqual(film.production_companies.count(), 2)
        self.assertIn(company_one, film.production_companies.all())
        self.assertIn(company_two, film.production_companies.all())

    def test_film_can_exist_without_production_companies(self):
        film = Film.objects.create(title="Independent Film")

        self.assertEqual(film.production_companies.count(), 0)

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

class FilmArtworkModelTest(TestCase):

    def test_artwork_can_be_linked_to_a_film(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        artwork = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg"
        )

        self.assertEqual(artwork.film, film)
        self.assertEqual(
            film.artworks.get(pk=artwork.pk),
            artwork
        )
        self.assertEqual(artwork.source_provider, "tmdb")
        self.assertEqual(artwork.source_reference, "/poster.jpg")

    def test_duplicate_artwork_source_reference_is_rejected(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg"
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                models.FilmArtwork.objects.create(
                    film=film,
                    artwork_type="poster",
                    source_provider="tmdb",
                    source_reference="/poster.jpg"
                )

    def test_artwork_can_be_selected_for_display(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        # Simulate artwork already uploaded to Cloudinary.
        # Use the selection method to test the actual selection behaviour.
        artwork = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg",
            image="film-artwork/test-poster"
        )

        artwork.select_for_display()
        artwork.refresh_from_db()

        self.assertTrue(artwork.is_selected)

    def test_only_one_artwork_per_type_can_be_selected(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster-1.jpg",
            is_selected=True
        )

        # A second selected poster for the same film must be rejected.
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                models.FilmArtwork.objects.create(
                    film=film,
                    artwork_type="poster",
                    source_provider="tmdb",
                    source_reference="/poster-2.jpg",
                    is_selected=True
                )

        # A selected backdrop should still be allowed.
        backdrop = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="backdrop",
            source_provider="tmdb",
            source_reference="/backdrop.jpg",
            is_selected=True
        )

        self.assertTrue(backdrop.is_selected)

    def test_selecting_new_artwork_replaces_previous_selection(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        first_poster = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster-1.jpg",
            image="film-artwork/poster-1"
        )

        second_poster = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster-2.jpg",
            image="film-artwork/poster-2"
        )

        first_poster.select_for_display()
        second_poster.select_for_display()

        first_poster.refresh_from_db()
        second_poster.refresh_from_db()

        self.assertFalse(first_poster.is_selected)
        self.assertTrue(second_poster.is_selected)

    def test_selecting_poster_does_not_deselect_backdrop(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        poster = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg",
            image="film-artwork/poster"
        )

        backdrop = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="backdrop",
            source_provider="tmdb",
            source_reference="/backdrop.jpg",
            image="film-artwork/backdrop"
        )

        backdrop.select_for_display()
        poster.select_for_display()

        poster.refresh_from_db()
        backdrop.refresh_from_db()

        self.assertTrue(poster.is_selected)
        self.assertTrue(backdrop.is_selected)

    def test_selecting_tmdb_poster_updates_featured_image(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        artwork = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg",
            image="film-artwork/test-poster"
        )

        artwork.select_for_display()

        film.refresh_from_db()

        self.assertEqual(
            film.featured_image.public_id,
            "film-artwork/test-poster"
        )
        self.assertEqual(
            film.featured_image_source,
            Film.FeaturedImageSource.TMDB
        )

    def test_tmdb_poster_cannot_overwrite_manual_poster(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire",
            featured_image="manual/curated-poster",
            featured_image_source=Film.FeaturedImageSource.MANUAL
        )

        artwork = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg",
            image="film-artwork/tmdb-poster"
        )

        with self.assertRaises(ValidationError):
            artwork.select_for_display()

        film.refresh_from_db()
        artwork.refresh_from_db()

        self.assertEqual(
            film.featured_image.public_id,
            "manual/curated-poster"
        )
        self.assertEqual(
            film.featured_image_source,
            Film.FeaturedImageSource.MANUAL
        )
        self.assertFalse(artwork.is_selected)

    def test_explicit_override_can_replace_manual_poster(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire",
            featured_image="manual/curated-poster",
            featured_image_source=Film.FeaturedImageSource.MANUAL
        )

        artwork = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg",
            image="film-artwork/tmdb-poster"
        )

        artwork.select_for_display(override_manual=True)

        film.refresh_from_db()
        artwork.refresh_from_db()

        self.assertEqual(
            film.featured_image.public_id,
            "film-artwork/tmdb-poster"
        )
        self.assertEqual(
            film.featured_image_source,
            Film.FeaturedImageSource.TMDB
        )
        self.assertTrue(artwork.is_selected)

    def test_poster_without_cloudinary_image_cannot_be_selected(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        artwork = models.FilmArtwork.objects.create(
            film=film,
            artwork_type="poster",
            source_provider="tmdb",
            source_reference="/poster.jpg"
        )

        with self.assertRaises(ValidationError):
            artwork.select_for_display()

        artwork.refresh_from_db()
        film.refresh_from_db()

        self.assertFalse(artwork.is_selected)
        self.assertEqual(
            film.featured_image_source,
            Film.FeaturedImageSource.PLACEHOLDER
        )

class FilmFeaturedImageSourceTest(TestCase):

    def test_new_film_featured_image_source_defaults_to_placeholder(self):
        film = Film.objects.create(
            title="Portrait of a Lady on Fire"
        )

        self.assertEqual(
            film.featured_image_source,
            "placeholder"
        )