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
)
from catalogue_import.kometa.validator import validate_master_catalogue
from django.db import transaction

from catalogue_import.models import (
    CatalogueSource,
    ImportRun,
    SourceAppearance,
)
from films.models import Collection, CollectionMembership, Film
from django.utils import timezone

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
                )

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
