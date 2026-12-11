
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