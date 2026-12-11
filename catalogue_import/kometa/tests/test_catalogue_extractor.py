
from django.test import SimpleTestCase


class TestCatalogueExtractor(SimpleTestCase):
    """
    Tests the extraction of film IDs and collection memberships.
    """

    def test_extract_imdb_collection_memberships(self):
        sample_data = {
            "collections": {
                "LGBTQ+ Collection": {
                    "imdb_id": [
                        "tt0112471",
                        "tt0109045",
                    ]
                },
                "Boys on Film": {
                    "imdb_id": [
                        "tt0112471",
                    ]
                },
            }
        }

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        result = extract_imdb_memberships(sample_data)

        expected = [
            {
                "collection": "LGBTQ+ Collection",
                "imdb_id": "tt0112471",
                "position": 0,
            },
            {
                "collection": "LGBTQ+ Collection",
                "imdb_id": "tt0109045",
                "position": 1,
            },
            {
                "collection": "Boys on Film",
                "imdb_id": "tt0112471",
                "position": 0,
            },
        ]

        self.assertEqual(result, expected)

    def test_collection_without_imdb_id(self):
        """A collection without IMDb IDs returns no memberships."""

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        data = {
            "collections": {
                "Empty Collection": {}
            }
        }

        result = extract_imdb_memberships(data)

        self.assertEqual(result, [])

    def test_collection_with_empty_imdb_list(self):
        """An empty IMDb ID list returns no memberships."""

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        data = {
            "collections": {
                "Empty Collection": {
                    "imdb_id": []
                }
            }
        }

        result = extract_imdb_memberships(data)

        self.assertEqual(result, [])

    def test_multiple_imdb_ids_preserve_positions(self):
        """IMDb IDs retain their original positions."""

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        data = {
            "collections": {
                "Test Collection": {
                    "imdb_id": [
                        "tt0000001",
                        "tt0000002",
                        "tt0000003"
                    ]
                }
            }
        }

        result = extract_imdb_memberships(data)

        self.assertEqual(
            result,
            [
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000001",
                    "position": 0
                },
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000002",
                    "position": 1
                },
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000003",
                    "position": 2
                }
            ]
        )

    def test_missing_collections_section(self):
        """Missing collections returns no memberships."""

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        data = {}

        result = extract_imdb_memberships(data)

        self.assertEqual(result, [])

    def test_invalid_collection_data_raises_error(self):
        """A collection that is not a dictionary raises ValueError."""

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        data = {
            "collections": {
                "Invalid Collection": "not a dictionary"
            }
        }

        with self.assertRaises(ValueError):
            extract_imdb_memberships(data)

    def test_invalid_imdb_id_field_raises_error(self):
        """An IMDb ID field that is not a list raises ValueError."""

        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        data = {
            "collections": {
                "Invalid Collection": {
                    "imdb_id": "tt0112471"
                }
            }
        }

        with self.assertRaises(ValueError):
            extract_imdb_memberships(data)
        
    def test_discover_collection_builder_types(self):
        """Identify all builder types used by each collection."""

        from catalogue_import.kometa.extractor import (
            discover_collection_builders
        )

        data = {
            "collections": {
                "LGBTQ Horror": {
                    "imdb_list": ["ls527122422"],
                    "imdb_id": ["tt9247314"],
                },
                "Another Gay Movie Collection": {
                    "tmdb_collection": 102008,
                },
                "LGBTQ+ Short": {
                    "smart_filter": {
                        "all": {
                            "label": "LGBTQ+",
                            "duration.gte": 10,
                        }
                    }
                },
            }
        }

        result = discover_collection_builders(data)

        expected = [
            {
                "collection": "LGBTQ Horror",
                "builders": ["imdb_list", "imdb_id"],
            },
            {
                "collection": "Another Gay Movie Collection",
                "builders": ["tmdb_collection"],
            },
            {
                "collection": "LGBTQ+ Short",
                "builders": ["smart_filter"],
            },
        ]

        self.assertEqual(result, expected)    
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