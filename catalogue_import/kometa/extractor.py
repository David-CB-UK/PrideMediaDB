"""
AI Assistance Acknowledgement

ChatGPT was used as a support tool during development to explain
programming concepts, suggest code improvements and assist with
troubleshooting and testing.

AI-generated code suggestions were reviewed and tested during
development. The use of AI was to support the learner's understanding
and implementation, not to independently complete the project or
produce the assignment as a whole.
"""


import re

def extract_imdb_memberships(data):
    """
    Extract IMDb IDs and their collection memberships.

    Args:
        data: Parsed Kometa YAML data.

    Returns:
        A list of dictionaries containing collection names,
        IMDb IDs and their original positions.

    Raises:
        ValueError: If the collection data has an invalid structure.
    """

    memberships = []

    # Get the collections from the parsed YAML data.
    collections = data.get("collections", {})

    # Check that each collection contains a dictionary.
    for collection_name, collection_data in collections.items():

        if not isinstance(collection_data, dict):
            raise ValueError(
                f"Collection '{collection_name}' must be a dictionary."
            )

        # Get the IMDb IDs for this collection.
        imdb_ids = collection_data.get("imdb_id", [])

        # Check that IMDb IDs are stored in a list.
        if not isinstance(imdb_ids, list):
            raise ValueError(
                f"IMDb IDs for collection '{collection_name}' must be a list."
            )

        # Go through each IMDb ID and its position.
        for position, imdb_id in enumerate(imdb_ids):

            # Add the membership to our results.
            memberships.append({
                "collection": collection_name,
                "imdb_id": imdb_id,
                "position": position,
            })

    return memberships

def discover_collection_builders(data):
    """
    Identify the builder types used by each Kometa collection.

    Args:
        data: Parsed Kometa YAML data.

    Returns:
        A list of dictionaries containing collection names
        and the builder types used by each collection.

    Raises:
        ValueError: If a collection has an invalid structure.
    """

    # These are the collection builder types used by Kometa.
    builder_types = {
        "imdb_id",
        "imdb_list",
        "tmdb_collection",
        "tmdb_list",
        "tmdb_person",
        "tvdb_list",
        "tvdb_show",
        "smart_filter",
    }

    # Get the collections from the parsed YAML data.
    collections = data.get("collections", {})

    # Store the discovered builders for each collection.
    results = []

    # Check each collection.
    for collection_name, collection_data in collections.items():

        # Check that each collection contains a dictionary.
        if not isinstance(collection_data, dict):
            raise ValueError(
                f"Collection '{collection_name}' must be a dictionary."
            )

        # Identify builder types while preserving their source order.
        builders = [
            key for key in collection_data
            if key in builder_types
        ]

        # Add the collection and its builders to the results.
        results.append({
            "collection": collection_name,
            "builders": builders,
        })

    return results


def _find_comment_tokens(item):
    """
    Recursively find ruamel.yaml comment tokens.
    """

    if hasattr(item, "value") and hasattr(item, "start_mark"):
        yield item

    elif isinstance(item, dict):
        for value in item.values():
            yield from _find_comment_tokens(value)

    elif isinstance(item, (list, tuple)):
        for value in item:
            yield from _find_comment_tokens(value)


def extract_source_appearances(data):
    """
    Extract active and commented-out IMDb entries from
    ruamel.yaml round-trip data.

    Active entries represent current collection memberships.
    Inactive entries preserve commented-out source records.

    Returns:
        A dictionary containing separate active and inactive lists.
    """

    active = []
    inactive = []

    collections = data.get("collections", {})

    for collection_name, collection_data in collections.items():

        if not isinstance(collection_data, dict):
            raise ValueError(
                f"Collection '{collection_name}' must be a dictionary."
            )

        entries = collection_data.get("imdb_id")

        if entries is None:
            continue

        if not isinstance(entries, list):
            raise ValueError(
                f"IMDb IDs for collection '{collection_name}' must be a list."
            )

        # Extract active IMDb entries.
        for position, imdb_id in enumerate(entries):

            location = entries.lc.item(position)
            source_line = location[0] + 1 if location else None

            comment_tokens = list(
                _find_comment_tokens(entries.ca.items.get(position))
            )

            # Keep annotations but exclude commented-out IMDb entries.
            comment_lines = []

            for token in comment_tokens:
                for line in token.value.splitlines(keepends=True):
                    if re.match(
                        r"^\s*#\s*-\s*tt\d+\b",
                        line
                    ):
                        continue

                    comment_lines.append(line)

            raw_comment = "".join(comment_lines).strip() or None

            active.append({
                "collection": collection_name,
                "imdb_id": str(imdb_id),
                "position": position,
                "source_line": source_line,
                "raw_comment": raw_comment,
                "status": "active",
            })

        # Find commented-out IMDb entries.
        comment_data = (
            entries.ca.comment,
            entries.ca.items,
        )

        for token in _find_comment_tokens(comment_data):

            for offset, line in enumerate(token.value.splitlines()):

                match = re.match(
                    r"^\s*#\s*-\s*(tt\d+)\b(.*)$",
                    line
                )

                if match:
                    inactive.append({
                        "collection": collection_name,
                        "imdb_id": match.group(1),
                        "source_line": token.start_mark.line + offset + 1,
                        "raw_comment": line,
                        "status": "inactive",
                    })

    # Avoid duplicate records caused by overlapping comment metadata.
    unique_inactive = []
    seen = set()

    for entry in inactive:
        key = (
            entry["collection"],
            entry["imdb_id"],
            entry["source_line"],
        )

        if key not in seen:
            seen.add(key)
            unique_inactive.append(entry)

    return {
        "active": active,
        "inactive": unique_inactive,
    }


def extract_collection_configuration(data):
    """
    Extract collection settings and configuration from Kometa YAML.

    Separates membership sources, collection metadata,
    item updates and Kometa-specific settings.

    Returns:
        A dictionary containing template definitions
        and extracted collection configurations.
    """

    membership_source_types = {
        "imdb_id",
        "imdb_list",
        "tmdb_collection",
        "tmdb_list",
        "tvdb_list",
        "tvdb_show",
    }

    collection_metadata_fields = {
        "summary",
        "url_poster",
    }

    item_update_fields = {
        "item_genre",
        "item_label",
    }

    kometa_setting_fields = {
        "file_poster",
        "sort_title",
        "collection_order",
        "template",
        "sync_mode",
        "optional",
        "visible_library",
        "visible_home",
        "visible_shared",
    }

    templates = data.get("templates", {})
    collections = data.get("collections", {})

    if not isinstance(templates, dict):
        raise ValueError("Templates must be a dictionary.")

    if not isinstance(collections, dict):
        raise ValueError("Collections must be a dictionary.")

    results = []

    for collection_name, collection_data in collections.items():

        if not isinstance(collection_data, dict):
            raise ValueError(
                f"Collection '{collection_name}' must be a dictionary."
            )

        membership_sources = {}
        collection_metadata = {}
        item_updates = {}
        kometa_settings = {}
        other_settings = {}

        for key, value in collection_data.items():
            # Kometa short-film filters are outside the website scope.
            # Short films will be processed using the curated research list,
            # API enrichment and retained [Short] annotations.
            if key == "smart_filter":
                continue

            if key in membership_source_types:
                membership_sources[key] = value

            elif key in collection_metadata_fields:
                collection_metadata[key] = value

            elif key in item_update_fields:
                item_updates[key] = value

            elif key in kometa_setting_fields:
                kometa_settings[key] = value

            else:
                other_settings[key] = value

        results.append({
            "collection": collection_name,
            "membership_sources": membership_sources,
            "collection_metadata": collection_metadata,
            "item_updates": item_updates,
            "kometa_settings": kometa_settings,
            "other_settings": other_settings,
        })

    return {
        "templates": templates,
        "collections": results,
    }


def extract_external_membership_sources(data):
    """
    Extract non-IMDb-ID membership sources from Kometa collections.

    Preserves source values, positions, physical line numbers
    and associated comments.
    """

    source_types = {
        "imdb_list",
        "tmdb_collection",
        "tmdb_list",
        "tvdb_list",
        "tvdb_show",
    }

    if not isinstance(data, dict):
        raise ValueError("The YAML source must be a dictionary.")

    collections = data.get("collections", {})

    if not isinstance(collections, dict):
        raise ValueError("Collections must be a dictionary.")

    results = []

    for collection_name, collection_data in collections.items():

        if not isinstance(collection_data, dict):
            raise ValueError(
                f"Collection '{collection_name}' must be a dictionary."
            )

        for source_type, source_value in collection_data.items():

            if source_type not in source_types:
                continue

            if isinstance(source_value, list):

                for position, value in enumerate(source_value):

                    source_lc = getattr(source_value, "lc", None)
                    location = (
                        source_lc.item(position)
                        if source_lc is not None
                        else None
                    )

                    source_line = location[0] + 1 if location else None

                    source_ca = getattr(source_value, "ca", None)
                    comment_items = getattr(source_ca, "items", {})
                    comment_data = comment_items.get(position)

                    comment_tokens = _find_comment_tokens(comment_data)

                    raw_comment = "".join(
                        token.value for token in comment_tokens
                    ).strip() or None

                    results.append({
                        "collection": collection_name,
                        "source_type": source_type,
                        "source_value": value,
                        "position": position,
                        "source_line": source_line,
                        "raw_comment": raw_comment,
                    })

            else:

                collection_lc = getattr(collection_data, "lc", None)
                location = (
                    collection_lc.value(source_type)
                    if collection_lc is not None
                    else None
                )

                source_line = location[0] + 1 if location else None

                collection_ca = getattr(collection_data, "ca", None)
                comment_items = getattr(collection_ca, "items", {})
                comment_data = comment_items.get(source_type)

                comment_tokens = _find_comment_tokens(comment_data)

                raw_comment = "".join(
                    token.value for token in comment_tokens
                ).strip() or None

                results.append({
                    "collection": collection_name,
                    "source_type": source_type,
                    "source_value": source_value,
                    "position": None,
                    "source_line": source_line,
                    "raw_comment": raw_comment,
                })

    return results
