"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

from django.db import transaction
from django.utils import timezone

from films.models import (
    Country,
    Film,
    FilmArtwork,
    Genre,
    Language,
    ProductionCompany,
)


TMDB_COUNTRY_CODE_ALIASES = {
    "GB": "UK",
}


class TMDbEnrichmentService:
    """Coordinates TMDb lookups and film metadata enrichment."""

    def __init__(self, client=None):
        """Allow a TMDb client to be supplied, particularly in tests."""
        from catalogue_import.tmdb.client import TMDbClient

        self.client = client or TMDbClient()
        self._tmdb_languages = None

    def find_tmdb_record(self, film):
        """Find a TMDb movie using its existing ID or IMDb ID."""

        if film.tmdb_id:
            return {
                "status": "matched",
                "tmdb_id": film.tmdb_id,
            }

        if not film.imdb_id:
            return {
                "status": "unmatched",
                "reason": "Film has no IMDb ID or TMDb ID.",
            }

        results = self.client.find_by_imdb_id(film.imdb_id)

        if not results:
            return {
                "status": "unmatched",
                "reason": "No TMDb match found.",
            }

        if len(results) > 1:
            return {
                "status": "ambiguous",
                "reason": "Multiple TMDb matches found.",
                "matches": results,
            }

        return {
            "status": "matched",
            "tmdb_id": str(results[0]["id"]),
        }

    def retrieve_movie_metadata(self, film):
        """Retrieve and map full TMDb metadata for a film."""

        from catalogue_import.tmdb.mapper import map_movie_details

        match = self.find_tmdb_record(film)

        if match["status"] != "matched":
            return match

        tmdb_id = match["tmdb_id"]

        try:
            details = self.client.get_movie_details(tmdb_id)
        except Exception as error:
            return {
                "status": "error",
                "reason": str(error),
                "tmdb_id": tmdb_id,
            }

        try:
            metadata = map_movie_details(details)
        except (KeyError, TypeError, ValueError) as error:
            return {
                "status": "error",
                "reason": f"Unable to map TMDb metadata: {error}",
                "tmdb_id": tmdb_id,
            }

        # Retrieve artwork separately so an artwork API failure
        # does not prevent the film's metadata from being enriched.
        try:
            artwork_data = self.client.get_movie_images(tmdb_id)

            artwork_result = {
                "status": "ready",
                "data": artwork_data,
            }

        except Exception as error:
            artwork_result = {
                "status": "error",
                "reason": str(error),
            }

        return {
            "status": "ready",
            "tmdb_id": tmdb_id,
            "metadata": metadata,
            "artwork": artwork_result,
        }

    def save_movie_artwork(self, film, artwork_data):
        """Save TMDb artwork references without replacing existing artwork."""

        artwork_types = {
            "posters": "poster",
            "backdrops": "backdrop",
            "logos": "logo",
        }

        # Map TMDb response fields to our artwork model fields.
        metadata_fields = {
            "width": "width",
            "height": "height",
            "language_code": "iso_639_1",
            "source_rating": "vote_average",
            "source_rating_count": "vote_count",
        }

        saved_artwork = []

        with transaction.atomic():
            for response_key, artwork_type in artwork_types.items():
                for item in artwork_data.get(response_key, []):
                    file_path = item.get("file_path")

                    # Ignore artwork without an image reference.
                    if not file_path:
                        continue

                    defaults = {
                        "artwork_type": artwork_type,
                    }

                    # Include metadata supplied by TMDb.
                    for model_field, source_field in metadata_fields.items():
                        value = item.get(source_field)

                        if value is not None:
                            defaults[model_field] = value

                    artwork, created = FilmArtwork.objects.get_or_create(
                        film=film,
                        source_provider="tmdb",
                        source_reference=file_path,
                        defaults=defaults,
                    )

                    # Refresh source metadata without overwriting
                    # the existing Cloudinary image or selection.
                    if not created:
                        update_fields = []

                        for model_field in metadata_fields:
                            if model_field not in defaults:
                                continue

                            new_value = defaults[model_field]

                            if getattr(artwork, model_field) != new_value:
                                setattr(artwork, model_field, new_value)
                                update_fields.append(model_field)

                        if update_fields:
                            update_fields.append("updated_at")
                            artwork.save(update_fields=update_fields)

                    saved_artwork.append(artwork)

        return saved_artwork

    def save_movie_metadata(self, film, metadata):
        """Save TMDb metadata without overwriting curated film information."""

        film_fields = metadata["film_fields"]

        with transaction.atomic():
            update_fields = []

            # Always retain the TMDb identifier.
            film.tmdb_id = film_fields["tmdb_id"]
            update_fields.append("tmdb_id")

            # Only fill catalogue fields when they are currently empty.
            protected_from_overwrite = {
                "original_title": "original_title",
                "release_date": "release_date",
                "runtime": "runtime",
                "tagline": "tagline",
            }

            for model_field, metadata_field in protected_from_overwrite.items():
                current_value = getattr(film, model_field)
                new_value = film_fields.get(metadata_field)

                if not current_value and new_value:
                    setattr(film, model_field, new_value)
                    update_fields.append(model_field)

            # Preserve an existing release year from the Kometa annotation.
            if not film.release_year and film.release_date:
                film.release_year = film.release_date.year
                update_fields.append("release_year")

            # Update TMDb-specific fields from the latest response.
            tmdb_fields = [
                "tmdb_popularity",
                "tmdb_vote_average",
                "tmdb_vote_count",
                "budget",
                "revenue",
                "homepage",
                "status",
                "adult",
            ]

            for field in tmdb_fields:
                if field in film_fields:
                    setattr(film, field, film_fields[field])
                    update_fields.append(field)

            # Record the successful TMDb metadata sync.
            film.tmdb_last_synced_at = timezone.now()
            update_fields.extend(["tmdb_last_synced_at", "updated_at"])

            film.save(update_fields=list(set(update_fields)))

            # Create or reuse genres.
            genres = []

            for item in metadata.get("genres", []):
                genre, _ = Genre.objects.update_or_create(
                    tmdb_id=item["id"],
                    defaults={"name": item["name"]},
                )
                genres.append(genre)

            if genres:
                film.genres.add(*genres)

            # Create or reuse spoken languages.
            languages = []

            for item in metadata.get("spoken_languages", []):
                code = item.get("iso_639_1")
                name = item.get("english_name") or item.get("name")

                if not code or not name:
                    continue

                language, _ = Language.objects.update_or_create(
                    code=code,
                    defaults={"name": name},
                )
                languages.append(language)

            # Resolve and save the original language.
            original_language_code = film_fields.get("original_language")

            if original_language_code:
                language = Language.objects.filter(
                    code=original_language_code
                ).first()

                if language is None:
                    if self._tmdb_languages is None:
                        self._tmdb_languages = self.client.get_languages()

                    tmdb_languages = self._tmdb_languages

                    language_data = next(
                        (
                            item for item in tmdb_languages
                            if item["iso_639_1"] == original_language_code
                        ),
                        None,
                    )

                    if language_data:
                        language, _ = Language.objects.get_or_create(
                            code=original_language_code,
                            defaults={
                                "name": language_data["english_name"],
                            },
                        )

                if language:
                    film.original_language = language
                    film.save(
                        update_fields=["original_language", "updated_at"]
                    )

            if original_language_code:
                language = Language.objects.filter(
                    code=original_language_code
                ).first()

                if language:
                    film.original_language = language
                    film.save(
                        update_fields=["original_language", "updated_at"]
                    )

            if languages:
                film.spoken_languages.add(*languages)

            # Create or reuse production countries.
            countries = []

            for item in metadata.get("production_countries", []):
                code = item.get("iso_3166_1")
                name = item.get("name")

                if not code or not name:
                    continue

                # Apply known TMDb-to-catalogue country-code aliases.
                catalogue_code = TMDB_COUNTRY_CODE_ALIASES.get(
                    code,
                    code,
                )

                # Reuse an existing record by its catalogue code.
                country = Country.objects.filter(
                    code=catalogue_code
                ).first()

                if country is None:
                    # Reuse an existing record by name if necessary.
                    country = Country.objects.filter(
                        name=name
                    ).first()

                if country is None:
                    country = Country.objects.create(
                        code=catalogue_code,
                        name=name,
                    )

                countries.append(country)

            if countries:
                film.countries.add(*countries)

            # Create or reuse production companies.
            companies = []

            for item in metadata.get("production_companies", []):
                company_id = item.get("id")
                company_name = item.get("name")

                if not company_id or not company_name:
                    continue

                origin_country = None
                country_code = item.get("origin_country")

                if country_code:
                    catalogue_code = TMDB_COUNTRY_CODE_ALIASES.get(
                        country_code,
                        country_code,
                    )

                    origin_country = Country.objects.filter(
                        code=catalogue_code
                    ).first()

                company, _ = ProductionCompany.objects.update_or_create(
                    tmdb_id=company_id,
                    defaults={
                        "name": company_name,
                        "origin_country": origin_country,
                    },
                )
                companies.append(company)

            if companies:
                film.production_companies.add(*companies)

        return film

    def enrich_film(self, film):
        """Find, retrieve and save TMDb metadata for one film."""

        result = self.retrieve_movie_metadata(film)

        if result["status"] != "ready":
            return result

        try:
            self.save_movie_metadata(
                film,
                result["metadata"],
            )
        except Exception as error:
            return {
                "status": "error",
                "reason": f"Unable to save TMDb metadata: {error}",
                "tmdb_id": result["tmdb_id"],
            }

        # Save artwork references separately from film metadata.
        artwork_result = {
            "status": "skipped",
            "records_processed": 0,
        }

        artwork = result.get("artwork", {})

        if artwork.get("status") == "ready":
            try:
                saved_artwork = self.save_movie_artwork(
                    film,
                    artwork.get("data", {}),
                )

                artwork_result = {
                    "status": "success",
                    "records_processed": len(saved_artwork),
                }

            except Exception as error:
                artwork_result = {
                    "status": "error",
                    "reason": str(error),
                    "records_processed": 0,
                }

        elif artwork.get("status") == "error":
            artwork_result = {
                "status": "error",
                "reason": artwork.get("reason"),
                "records_processed": 0,
            }

        return {
            "status": "success",
            "tmdb_id": result["tmdb_id"],
            "film_id": film.pk,
            "artwork": artwork_result,
        }