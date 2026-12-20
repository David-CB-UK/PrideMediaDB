
"""
Validation functions for the Kometa catalogue source.

Note that Python's built-in regular expression module is used to check whether an IMDb identifier follows a particular text pattern.

* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

import re
from collections import Counter

def validate_master_catalogue(data):
    """
    Check that the source contains a correctly structured
    master LGBTQ+ film catalogue.

    Returns a list of errors. An empty list means the
    required structure is present.
    """

    errors = []

    # The YAML source should load as a dictionary.
    if not isinstance(data, dict):
        return ["The YAML source must contain a dictionary."]

    # Check that the collections section exists.
    collections = data.get("collections")

    if not isinstance(collections, dict):
        return ["The source must contain a collections dictionary."]

    # Check that the master collection exists.
    master = collections.get("LGBTQ+ Collection")

    if not isinstance(master, dict):
        return ["The LGBTQ+ Collection must exist as a dictionary."]

    # Check that IMDb identifiers are stored in a list.
    imdb_ids = master.get("imdb_id")

    if not isinstance(imdb_ids, list):
        errors.append("The master collection's imdb_id must be a list.")

    # Check the format of each populated IMDb identifier.
    if isinstance(imdb_ids, list):
        for imdb_id in imdb_ids:
            if imdb_id is not None and not re.fullmatch(r"tt\d+", str(imdb_id)):
                errors.append(
                    f"Invalid IMDb identifier: {imdb_id}"
                )

    return errors


def get_master_catalogue_report(data):
    """
    Summarise the quality of IMDb identifiers in the master catalogue.

    This report identifies missing, invalid and repeated identifiers
    without changing or removing any source entries.
    """

    # Check that the source has the required structure first.
    if not isinstance(data, dict):
        raise ValueError("The YAML source must contain a dictionary.")

    collections = data.get("collections")

    if not isinstance(collections, dict):
        raise ValueError("The source must contain a collections dictionary.")

    master = collections.get("LGBTQ+ Collection")

    if not isinstance(master, dict):
        raise ValueError("The LGBTQ+ Collection must exist as a dictionary.")

    imdb_ids = master.get("imdb_id")

    if not isinstance(imdb_ids, list):
        raise ValueError("The master collection's imdb_id must be a list.")

    # Separate valid, missing and invalid identifiers.
    valid_ids = []
    missing_ids = 0
    invalid_ids = 0

    for imdb_id in imdb_ids:
        if imdb_id is None:
            missing_ids += 1
        elif re.fullmatch(r"tt\d+", str(imdb_id)):
            valid_ids.append(imdb_id)
        else:
            invalid_ids += 1

    # Count how often each valid IMDb identifier appears.
    id_counts = Counter(valid_ids)

    # An identifier is a duplicate if it appears more than once.
    duplicate_ids = [
        imdb_id
        for imdb_id, count in id_counts.items()
        if count > 1
    ]

    # Count additional appearances beyond the first occurrence.
    duplicate_occurrences = sum(
        count - 1
        for count in id_counts.values()
        if count > 1
    )

    return {
        "total_entries": len(imdb_ids),
        "valid_ids": len(valid_ids),
        "missing_ids": missing_ids,
        "invalid_ids": invalid_ids,
        "duplicate_ids": duplicate_ids,
        "duplicate_occurrences": duplicate_occurrences,
    }

def get_catalogue_validation_report(data):
    """
    Report missing and invalid IMDb identifiers across all collections.

    Each reported entry includes its collection, original position
    and source value. Repeated IDs across collections are allowed.
    """

    # Check that the YAML source contains a collections dictionary.
    if not isinstance(data, dict):
        raise ValueError("The YAML source must contain a dictionary.")

    collections = data.get("collections")

    if not isinstance(collections, dict):
        raise ValueError("The source must contain a collections dictionary.")

    # Store entries requiring manual review.
    missing_entries = []
    invalid_entries = []
    duplicate_memberships = []

    # Count valid identifiers across all collections.
    valid_ids = 0

    # Check every collection and its IMDb identifiers.
    for collection_name, collection_data in collections.items():

        if not isinstance(collection_data, dict):
            raise ValueError(
                f"Collection '{collection_name}' must be a dictionary."
            )

        imdb_ids = collection_data.get("imdb_id", [])

        if not isinstance(imdb_ids, list):
            raise ValueError(
                f"IMDb IDs for collection '{collection_name}' must be a list."
            )

        # Store positions of each IMDb ID within this collection.
        collection_id_positions = {}

        # Retain each entry's original position.
        for position, imdb_id in enumerate(imdb_ids):

            entry = {
                "collection": collection_name,
                "position": position,
                "value": imdb_id,
            }

            # Record the position of each populated IMDb ID.
            if imdb_id is not None:
                collection_id_positions.setdefault(imdb_id, []).append(position)

            if imdb_id is None:
                missing_entries.append(entry)

            elif re.fullmatch(r"tt\d+", str(imdb_id)):
                valid_ids += 1

            else:
                invalid_entries.append(entry)

        # Report repeated IMDb IDs within this collection.
        for imdb_id, positions in collection_id_positions.items():
            if len(positions) > 1:
                duplicate_memberships.append({
                    "collection": collection_name,
                    "imdb_id": imdb_id,
                    "positions": positions,
                    "count": len(positions),
                })

    return {
        "total_entries": valid_ids + len(missing_entries) + len(invalid_entries),
        "valid_ids": valid_ids,
        "missing_entries": missing_entries,
        "invalid_entries": invalid_entries,
        "duplicate_memberships": duplicate_memberships,
    }
