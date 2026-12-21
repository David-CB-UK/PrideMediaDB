"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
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

        # Get the comments preserved by the round-trip YAML reader.
        comments = getattr(imdb_ids, "ca", None)

        # Go through each IMDb ID and its position.
        for position, imdb_id in enumerate(imdb_ids):

            # Get the inline comment attached to this IMDb entry.
            annotation = None

            if comments and position in comments.items:
                comment_data = comments.items[position]

                if comment_data[0]:
                    # Remove the trailing newline while retaining the annotation text.
                    annotation = comment_data[0].value.rstrip("\n")

            elif imdb_id is None and comments and comments.end:
                # Preserve annotations attached to empty final list entries.
                item_line = imdb_ids.lc.item(position)[0]

                for comment in comments.end:
                    if comment.start_mark.line == item_line:
                        annotation = comment.value.rstrip("\n")
                        break

            # Add the membership and its source annotation.
            memberships.append({
                "collection": collection_name,
                "imdb_id": imdb_id,
                "position": position,
                "annotation": annotation,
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

def extract_builder_references(data):
    """
    Extract individual references from non-IMDb Kometa collection builders.

    Each reference retains its collection, builder type, original identifier
    value and position. Smart filters are excluded because they are dynamic
    collection rules rather than individual source references.
    """

    references = []

    collections = data.get("collections", {})

    # These builders contain identifiable external source references.
    reference_builders = (
        "imdb_list",
        "tmdb_collection",
        "tmdb_list",
        "tmdb_person",
        "tvdb_list",
        "tvdb_show",
    )

    for collection_name, collection_data in collections.items():
        for builder in reference_builders:
            if builder not in collection_data:
                continue

            builder_values = collection_data[builder]

            # List builders can contain multiple references.
            # Scalar builders contain one reference.
            if isinstance(builder_values, list):
                values = builder_values
            else:
                values = [builder_values]

            for position, value in enumerate(values):
                references.append({
                    "collection": collection_name,
                    "identifier_type": builder,
                    "identifier_value": str(value),
                    "position": position,
                })

    return references

def extract_collection_metadata(data):
        """Extract collection configuration separately from film memberships."""

        collections = data.get("collections", {})
        metadata = []

        for collection_name, collection_data in collections.items():
            if not isinstance(collection_data, dict):
                raise ValueError(
                    f"Collection '{collection_name}' must be a dictionary."
                )

            builders = discover_collection_builders({
                "collections": {collection_name: collection_data}
            })

            builder_keys = (
                builders[0]["builders"] if builders else []
            )

            # Preserve each builder's original definition and value.
            builder_definitions = {
                key: collection_data[key]
                for key in builder_keys
            }

            configuration = {
                key: value
                for key, value in collection_data.items()
                if key not in builder_keys
            }

            metadata.append({
                "collection": collection_name,
                "builders": builder_keys,
                "builder_definitions": builder_definitions,
                "configuration": configuration,
            })

        return metadata

def extract_annotation_metadata(annotation):
    """
    Extract key-value metadata from curly-brace Kometa annotations.

    Args:
        annotation: Original Kometa annotation text.

    Returns:
        A dictionary containing the metadata keys and values.
    """

    if not annotation:
        return {}

    metadata = {}

    # Find metadata entries in curly braces.
    matches = re.findall(r"\{([^{}]+)\}", annotation)

    for match in matches:
        if "-" not in match:
            continue
        # The split("-", 1) is important: it splits only at the first hyphen,
        # preserving any further hyphens in the metadata value.
        key, value = match.split("-", 1)

        metadata[key.strip().lower()] = value.strip()

    return metadata

def extract_original_title(annotation):
    """Extract the original film title from a Kometa annotation."""

    metadata = extract_annotation_metadata(annotation)
    return metadata.get("original_title")

def extract_original_language(annotation):
    """Extract the original language from a Kometa annotation."""

    metadata = extract_annotation_metadata(annotation)

    return metadata.get("language")

def extract_runtime(annotation):
    """Extract the film runtime in minutes from a Kometa annotation."""

    metadata = extract_annotation_metadata(annotation)
    runtime = metadata.get("runtime")

    if runtime:
        match = re.search(r"\d+", runtime)

        if match:
            return int(match.group())

    # Support the legacy format, such as (UK, 12 mins).
    if annotation:
        match = re.search(
            r"\([^,()]+,\s*(\d+)\s*mins?\)",
            annotation,
            flags=re.IGNORECASE,
        )

        if match:
            return int(match.group(1))

    return None


def extract_countries(annotation):
    """Extract production countries from a Kometa annotation."""

    metadata = extract_annotation_metadata(annotation)
    country = metadata.get("country")

    # Support the legacy format, such as (UK, 12 mins).
    if not country and annotation:
        match = re.search(
            r"\(([^,()]+),\s*\d+\s*mins?\)",
            annotation,
            flags=re.IGNORECASE,
        )

        if match:
            country = match.group(1).strip()

    if not country:
        return []

    return [
        value.strip()
        for value in country.split(",")
        if value.strip()
    ]

def extract_director(annotation):
    """Extract the director from a Kometa annotation."""

    metadata = extract_annotation_metadata(annotation)
    director = metadata.get("director")

    if director:
        return director

    # Support legacy annotations such as Dir. Oliver Mason.
    if annotation:
        match = re.search(
            r"\bDir\.\s*(.+?)(?=\s+\[[^\]]*\]|\s+\{[^}]*\}|$)",
            annotation,
            flags=re.IGNORECASE,
        )

        if match:
            return match.group(1).strip()

    return None

def extract_film_metadata(annotation):
    """
    Extract all supported film metadata from one Kometa annotation.

    Args:
        annotation: Original Kometa annotation text.

    Returns:
        A dictionary containing the extracted film metadata.
    """

    return {
        "title": extract_film_title(annotation),
        "release_year": extract_release_year(annotation),
        "original_title": extract_original_title(annotation),
        "original_language": extract_original_language(annotation),
        "runtime": extract_runtime(annotation),
        "countries": extract_countries(annotation),
        "director": extract_director(annotation),
        "film_format": extract_film_format(annotation),
        "representation_codes": extract_representation_codes(annotation),
    }

def extract_film_format(annotation):
    """Extract the film format from a Kometa annotation."""

    if not annotation:
        return None

    match = re.search(r"\[Short\]", annotation, flags=re.IGNORECASE)

    if match:
        return "Short"

    return None

def extract_representation_codes(annotation):
    """Extract representation codes from square-bracket annotations."""

    if not annotation:
        return []

    # These annotations describe formats or other metadata, not identities.
    excluded_values = {
        "short",
        "documentary",
        "christmas",
        "swedish",
    }

    # Find square-bracket values and split combined representation codes.
    matches = re.findall(r"\[([^\[\]]+)\]", annotation)

    codes = []

    for match in matches:
        value = match.strip()

        if value.casefold() in excluded_values:
            continue

        # Ignore descriptive annotations such as review notes.
        if not re.fullmatch(r"[A-Za-z0-9]+(?:/[A-Za-z0-9]+)*", value):
            continue

        # Split combined codes such as T/NB and G/Q.
        codes.extend(value.split("/"))

    return codes

def extract_release_year(annotation):
    """Extract a four-digit release year from a Kometa annotation."""

    if not annotation:
        return None

    # Find a four-digit year enclosed in parentheses.
    match = re.search(r"\((\d{4})(?:\s+\[Short\])?\)", annotation, flags=re.IGNORECASE)

    if match:
        return int(match.group(1))

    return None

def extract_film_title(annotation):
    """Extract the film title from a Kometa annotation."""

    if not annotation:
        return None

    # Remove the YAML comment marker and surrounding whitespace.
    annotation = annotation.lstrip("#").strip()

    # Remove leading annotation markers without affecting punctuation
    # occurring inside a legitimate film title.
    annotation = re.sub(r"^\*+\s*", "", annotation)

    # Remove curly-brace metadata, such as original title and director.
    annotation = re.sub(r"\s*\{[^}]*\}", "", annotation)

    # Remove legacy director annotations, such as Dir. Oliver Mason.
    annotation = re.sub(
        r"\s+Dir\.\s*.+$",
        "",
        annotation,
        flags=re.IGNORECASE,
    )

    # Remove legacy country and runtime annotations, such as (UK, 12 mins).
    annotation = re.sub(
        r"\s+\([^(),]+,\s*\d+\s*mins?\)\s*$",
        "",
        annotation,
        flags=re.IGNORECASE,
    )

    # Remove recognised format annotations.
    annotation = re.sub(r"\s*\[Short\]", "", annotation, flags=re.IGNORECASE)

    # Remove square-bracket annotations from the film title.
    annotation = re.sub(r"\s*\[[^\[\]]+\]", "", annotation)

    # Remove an empty year placeholder.
    annotation = re.sub(r"\s*\(\s*\)", "", annotation)

    # Find the position of a four-digit year after removing metadata.
    match = re.search(r"\s*\(\d{4}\)", annotation)

    # Remove trailing annotation markers.
    annotation = re.sub(r"\*+\s*$", "", annotation).strip()

    if match:
        title = annotation[:match.start()].strip()
    else:
        # Some annotations contain descriptive notes separated by **.
        # Only treat standalone markers as separators, not title punctuation.
        description_marker = re.search(r"\s+\*{2,}(?=\s)", annotation)

        if description_marker:
            title = annotation[:description_marker.start()].strip()
        else:
            title = annotation

    if not title:
        return None

    return title
