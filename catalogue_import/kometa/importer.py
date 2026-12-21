"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

import hashlib
from pathlib import Path

from catalogue_import.kometa.yaml_reader import load_yaml
from catalogue_import.kometa.extractor import (
    extract_imdb_memberships,
    extract_builder_references,
    extract_collection_metadata,
    extract_release_year,
    extract_film_title,
    extract_runtime,
    extract_original_title,
    extract_original_language,
    extract_countries,
    extract_representation_codes,
)
from catalogue_import.kometa.validator import validate_master_catalogue
from django.db import transaction

from catalogue_import.models import (
    CatalogueSource,
    ImportRun,
    SourceAppearance,
)
from films.models import Country, Collection, CollectionMembership, Film, Language
from django.utils import timezone
from representations.models import Representation

COUNTRY_MAPPINGS = {
    "UK": ("UK", "United Kingdom"),
    "FR": ("FR", "France"),
    "DE": ("DE", "Germany"),
    "SE": ("SE", "Sweden"),
    "AUSTRALIA": ("AU", "Australia"),
    "BELGIUM": ("BE", "Belgium"),
    "BRAZIL": ("BR", "Brazil"),
    "MEXICO": ("MX", "Mexico"),
    "USA": ("US", "United States"),
}

LANGUAGE_MAPPINGS = {
    "Danish": "da",
    "French": "fr",
    "German": "de",
    "Hindi": "hi",
    "Portuguese": "pt",
    "Spanish": "es",
    "Thai": "th",
}


def prepare_kometa_import(file_path):
    """Read, validate and prepare a Kometa catalogue for import."""

    file_path = Path(file_path)
    file_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()

    data = load_yaml(file_path)
    validation_errors = validate_master_catalogue(data)

    memberships = extract_imdb_memberships(data)
    collection_metadata = extract_collection_metadata(data)
    builder_references = extract_builder_references(data)

    return {
        "source_filename": file_path.name,
        "source_sha256": file_hash,
        "validation_errors": validation_errors,
        "memberships": memberships,
        "collection_metadata": collection_metadata,
        "builder_references": builder_references,
    }

@transaction.atomic
def import_prepared_kometa_catalogue(prepared_data):
    """Save prepared Kometa appearances and import history."""

    if prepared_data["validation_errors"]:
        raise ValueError("Cannot import an invalid Kometa catalogue.")

    source, created = CatalogueSource.objects.get_or_create(
        name="Kometa Master Catalogue",
        defaults={
            "source_type": "yaml",
            "description": "Master Kometa film catalogue.",
        },
    )

    # Check the most recent completed import for this source.
    existing_import = ImportRun.objects.filter(
        source=source,
        status="completed",
    ).order_by("-started_at", "-pk").first()

    # Skip only when the latest completed import has the same file hash.
    if existing_import and existing_import.source_sha256 == prepared_data["source_sha256"]:
        return existing_import

    import_run = ImportRun.objects.create(
        source=source,
        source_filename=prepared_data["source_filename"],
        source_sha256=prepared_data["source_sha256"],
        status="running",
    )

    for collection_data in prepared_data["collection_metadata"]:
      Collection.objects.update_or_create(
          name=collection_data["collection"],
          defaults={
              "kometa_metadata": {
                  "builders": collection_data["builders"],
                  "builder_definitions": collection_data["builder_definitions"],
                  "configuration": collection_data["configuration"],
              },
          },
      )

    for membership in prepared_data["memberships"]:
        imdb_id = membership["imdb_id"]
        annotation = membership["annotation"] or ""

        film = None

        if imdb_id:
            from films.models import Film

            film = Film.objects.filter(imdb_id=imdb_id).first()

            if film is None:
                film = Film.objects.create(
                    title=extract_film_title(annotation)
                    or f"Uncatalogued film ({imdb_id})",
                    release_year=extract_release_year(annotation),
                    imdb_id=imdb_id,
                    needs_enrichment=True,
                    runtime=extract_runtime(annotation),
                    original_title=extract_original_title(annotation) or "",
                )

            else:
                # Get the most recent completed Kometa appearance
                # for this Film in the current collection.
                previous_appearance = SourceAppearance.objects.filter(
                    film=film,
                    source_collection=membership["collection"],
                    identifier_type="imdb",
                    identifier_value=imdb_id,
                    import_run__status="completed",
                ).order_by(
                    "-import_run__started_at",
                    "-pk",
                ).first()

                # Extract the title supplied by the current YAML annotation.
                kometa_title = extract_film_title(annotation)

                # Update the title only when it still matches the
                # previous Kometa title. This helps protect manually
                # curated Film titles from being overwritten.
                if (
                    previous_appearance
                    and film.title == previous_appearance.title
                    and kometa_title
                    and film.title != kometa_title
                ):
                    film.title = kometa_title

                # Fill a missing release year without overwriting
                # an existing release year.
                if film.release_year is None:
                    film.release_year = extract_release_year(annotation)

                # Save only the fields that have actually changed.
                film.save(update_fields=["title", "release_year"])

                # Save only the fields that have actually changed.
                film.save(update_fields=["title", "release_year"])

            # Import the original language when one is supplied.
            # Never overwrite an existing manually curated language.
            if film.original_language is None:
                language_name = extract_original_language(annotation)

                language_code = LANGUAGE_MAPPINGS.get(language_name)

                if language_code:
                    language, created = Language.objects.get_or_create(
                        code=language_code,
                        defaults={"name": language_name},
                    )

                    film.original_language = language
                    film.save(update_fields=["original_language"])

            # Import country relationships.
            for country_code in extract_countries(annotation):
                country_code = country_code.upper()
                country_code, country_name = COUNTRY_MAPPINGS.get(
                    country_code,
                    (country_code, country_code),
)

                country, created = Country.objects.get_or_create(
                    code=country_code,
                    defaults={"name": country_name}
                )

                film.countries.add(country)

            if film is not None:
              collection = Collection.objects.get(
                  name=membership["collection"]
              )

              existing_membership = CollectionMembership.objects.filter(
                  collection=collection,
                  film=film
              ).first()

              if existing_membership is None:
                  CollectionMembership.objects.create(
                      collection=collection,
                      film=film,
                      position=membership["position"],
                      annotation=annotation,
                      kometa_managed=True,
                  )
              elif existing_membership.kometa_managed:
                  existing_membership.position = membership["position"]
                  existing_membership.annotation = annotation
                  existing_membership.needs_review = False
                  existing_membership.removed_from_kometa_at = None
                  existing_membership.save()

            for representation_code in dict.fromkeys(
                extract_representation_codes(annotation)
            ):
                representation = Representation.objects.filter(
                    code=representation_code
                ).first()

                if representation:
                    film.representations.add(representation)

        SourceAppearance.objects.create(
            import_run=import_run,
            film=film,
            source_collection=membership["collection"],
            identifier_type="imdb" if imdb_id else "",
            identifier_value=imdb_id or "",
            title=extract_film_title(annotation) or "",
            release_year=extract_release_year(annotation),
            annotation=annotation,
            source_position=membership["position"],
        )


    # Identify the Film and Collection combinations in the current YAML.
    current_memberships = {
        (item["collection"], item["imdb_id"])
        for item in prepared_data["memberships"]
        if item["imdb_id"]
    }

    # Check existing Kometa-managed memberships against the new source.
    existing_memberships = CollectionMembership.objects.filter(
        kometa_managed=True
    ).select_related("collection", "film")

    for existing_membership in existing_memberships:
        membership_key = (
            existing_membership.collection.name,
            existing_membership.film.imdb_id,
        )

        # Retain missing memberships but flag them for review.
        if membership_key not in current_memberships:
            existing_membership.needs_review = True
            existing_membership.removed_from_kometa_at = timezone.now()
            existing_membership.save(
                update_fields=["needs_review", "removed_from_kometa_at"]
            )


    # Preserve non-IMDb builder references as unresolved source appearances.
    # These references are not matched to Films or resolved through external APIs.
    for reference in prepared_data["builder_references"]:
        SourceAppearance.objects.create(
            import_run=import_run,
            film=None,
            source_collection=reference["collection"],
            identifier_type=reference["identifier_type"],
            identifier_value=reference["identifier_value"],
            source_position=reference["position"],
        )

    import_run.status = "completed"
    import_run.completed_at = timezone.now()
    import_run.save(update_fields=["status", "completed_at"])

    return import_run
