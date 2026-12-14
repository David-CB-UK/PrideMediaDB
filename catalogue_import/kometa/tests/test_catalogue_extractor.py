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
                    "position": 0,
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


    def test_source_appearances_keep_active_and_inactive_separate(self):
        from io import StringIO
        from ruamel.yaml import YAML
        from catalogue_import.kometa.extractor import (
            extract_source_appearances
        )

        source = """collections:
  Test Collection:
    imdb_id:
      - tt0000001 # First film
      # - tt0000002 # Inactive film
      - tt0000003 # Third film
"""

        yaml = YAML(typ="rt")
        data = yaml.load(StringIO(source))

        result = extract_source_appearances(data)

        self.assertEqual(
            ["tt0000001", "tt0000003"],
            [entry["imdb_id"] for entry in result["active"]]
        )

        self.assertEqual(
            [4, 6],
            [entry["source_line"] for entry in result["active"]]
        )

        self.assertEqual(1, len(result["inactive"]))
        self.assertEqual("tt0000002", result["inactive"][0]["imdb_id"])
        self.assertEqual(5, result["inactive"][0]["source_line"])

        self.assertNotIn(
            "tt0000002",
            result["active"][0]["raw_comment"]
        )


    def test_extract_collection_configuration_separates_data(self):
        from io import StringIO
        from ruamel.yaml import YAML
        from catalogue_import.kometa.extractor import (
            extract_collection_configuration
        )

        source = """collections:
            Combined Collection:
                imdb_id:
                - tt0000001
                tmdb_collection: 102008
                smart_filter:
                    all:
                        label: LGBTQ+
                        duration.gte: 10
                summary: A test collection
                item_genre:
                - LGBTQ+
                item_label:
                - LGBTQ+
                - Short
                url_poster: "https://example.com/poster.jpg"
                file_poster: /config/assets/test.jpg
                sort_title: "!Test"
                collection_order: release
                template:
                    name: Collection
            """

        yaml = YAML(typ="rt")
        data = yaml.load(StringIO(source))

        result = extract_collection_configuration(data)

        collection = result["collections"][0]

        self.assertEqual(
            collection["membership_sources"],
            {
                "imdb_id": ["tt0000001"],
                "tmdb_collection": 102008,
            }
        )

        self.assertEqual(
            collection["collection_metadata"],
            {
                "summary": "A test collection",
                "url_poster": "https://example.com/poster.jpg",
            }
        )

        self.assertEqual(
            collection["item_updates"],
            {
                "item_genre": ["LGBTQ+"],
                "item_label": ["LGBTQ+", "Short"],
            }
        )

        self.assertEqual(
            collection["kometa_settings"],
            {
                "file_poster": "/config/assets/test.jpg",
                "sort_title": "!Test",
                "collection_order": "release",
                "template": {"name": "Collection"},
            }
        )

        self.assertEqual(collection["other_settings"], {})

        self.assertNotIn(
            "smart_filter",
            collection["membership_sources"]
        )

    def test_extract_external_membership_sources(self):
        from catalogue_import.kometa.extractor import (
        extract_external_membership_sources
        )

        data = {
            "collections": {
                "Test Collection": {
                    "imdb_list": [
                        "ls123456789",
                        "ls987654321",
                    ],
                    "tmdb_collection": 102008,
                    "tmdb_list": 1211632,
                    "tvdb_list": "https://thetvdb.com/series/heartstopper",
                    "tvdb_show": "395494,",
                }
            }
        }

        result = extract_external_membership_sources(data)

        self.assertEqual(len(result), 6)

        self.assertEqual(
            result[0],
            {
                "collection": "Test Collection",
                "source_type": "imdb_list",
                "source_value": "ls123456789",
                "position": 0,
                "source_line": None,
                "raw_comment": None,
            }
        )

        self.assertEqual(
            result[1]["source_value"],
            "ls987654321"
        )

        self.assertEqual(
            result[2]["source_type"],
            "tmdb_collection"
        )

        self.assertEqual(
            result[3]["source_type"],
            "tmdb_list"
        )

        self.assertEqual(
            result[4]["source_type"],
            "tvdb_list"
        )

        self.assertEqual(
            result[5]["source_type"],
            "tvdb_show"
        )


    def test_external_sources_preserve_source_locations(self):
        from io import StringIO
        from ruamel.yaml import YAML
        from catalogue_import.kometa.extractor import (
            extract_external_membership_sources
        )

        source = """collections:
        Test Collection:
            imdb_list:
            - ls123456789 # Primary IMDb list
            tmdb_collection: 102008 # TMDb collection reference
        """

        yaml = YAML(typ="rt")
        data = yaml.load(StringIO(source))

        result = extract_external_membership_sources(data)

        self.assertEqual(result[0]["source_line"], 4)
        self.assertEqual(
            result[0]["raw_comment"],
            "# Primary IMDb list"
        )

        self.assertEqual(result[1]["source_line"], 5)
        self.assertEqual(
            result[1]["raw_comment"],
            "# TMDb collection reference"
        )
