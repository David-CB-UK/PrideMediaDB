"""
* Tests created with assistance from ChatGPT (OpenAI GPT-6).
"""

from django.test import SimpleTestCase
import tempfile
from pathlib import Path

from catalogue_import.kometa.yaml_reader import load_yaml
from catalogue_import.kometa.extractor import (
    extract_collection_metadata,
    extract_imdb_memberships,
    extract_builder_references,
    extract_film_title,
)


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
                "annotation": None,
            },
            {
                "collection": "LGBTQ+ Collection",
                "imdb_id": "tt0109045",
                "position": 1,
                "annotation": None,
            },
            {
                "collection": "Boys on Film",
                "imdb_id": "tt0112471",
                "position": 0,
                "annotation": None,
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
                    "annotation": None,
                },
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000002",
                    "position": 1,
                    "annotation": None,
                },
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000003",
                    "position": 2,
                    "annotation": None,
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

    def test_extract_imdb_inline_annotation(self):
        """
        Extract the inline comment attached to an IMDb entry.
        """

        with tempfile.TemporaryDirectory() as temporary_directory:

            yaml_path = Path(temporary_directory) / "test.yml"

            yaml_path.write_text(
                "collections:\n"
                "  LGBTQ+ Collection:\n"
                "    imdb_id:\n"
                "      - tt0010281 # I Don't Want to Be a Man [Q]\n",
                encoding="utf-8",
            )

            data = load_yaml(yaml_path)

            result = extract_imdb_memberships(data)

            expected = [
                {
                    "collection": "LGBTQ+ Collection",
                    "imdb_id": "tt0010281",
                    "position": 0,
                    "annotation": "# I Don't Want to Be a Man [Q]",
                }
            ]

            self.assertEqual(result, expected)

    def test_extract_imdb_without_annotation(self):
        """IMDb entries without comments return None for annotation."""

        yaml_content = (
            "collections:\n"
            "  Test Collection:\n"
            "    imdb_id:\n"
            "      - tt0000001\n"
        )

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yml", encoding="utf-8"
        ) as yaml_file:
            yaml_file.write(yaml_content)
            yaml_file.flush()

            data = load_yaml(yaml_file.name)

        result = extract_imdb_memberships(data)

        self.assertEqual(
            result,
            [
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000001",
                    "position": 0,
                    "annotation": None,
                }
            ],
        )

    def test_repeated_imdb_ids_preserve_separate_annotations(self):
        """Repeated IMDb IDs retain their individual annotations."""

        yaml_content = (
            "collections:\n"
            "  First Collection:\n"
            "    imdb_id:\n"
            "      - tt0000001  # First annotation\n"
            "  Second Collection:\n"
            "    imdb_id:\n"
            "      - tt0000001  # Second annotation\n"
        )

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yml", encoding="utf-8"
        ) as yaml_file:
            yaml_file.write(yaml_content)
            yaml_file.flush()

            data = load_yaml(yaml_file.name)

        result = extract_imdb_memberships(data)

        self.assertEqual(
            result,
            [
                {
                    "collection": "First Collection",
                    "imdb_id": "tt0000001",
                    "position": 0,
                    "annotation": "# First annotation",
                },
                {
                    "collection": "Second Collection",
                    "imdb_id": "tt0000001",
                    "position": 0,
                    "annotation": "# Second annotation",
                },
            ],
        )

    def test_empty_imdb_ids_are_preserved_without_renumbering(self):
        """Empty IMDb entries are preserved with their original positions."""

        yaml_content = (
            "collections:\n"
            "  Test Collection:\n"
            "    imdb_id:\n"
            "      - tt0000001\n"
            "      - \n"
            "      - tt0000002\n"
        )

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yml", encoding="utf-8"
        ) as yaml_file:
            yaml_file.write(yaml_content)
            yaml_file.flush()

            data = load_yaml(yaml_file.name)

        result = extract_imdb_memberships(data)

        self.assertEqual(
            result,
            [
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000001",
                    "position": 0,
                    "annotation": None,
                },
                {
                    "collection": "Test Collection",
                    "imdb_id": None,
                    "position": 1,
                    "annotation": None,
                },
                {
                    "collection": "Test Collection",
                    "imdb_id": "tt0000002",
                    "position": 2,
                    "annotation": None,
                },
            ],
        )

    def test_extract_collection_metadata(self):
        data = {
            "collections": {
                "Boys On Film 1. Hard Love": {
                    "imdb_id": ["tt1073162"],
                    "url_poster": "https://www.themoviedb.org/t/p/w1280/example.jpg",
                    "sort_title": "!BoF01",
                    "item_genre": ["LGBTQ+"],
                    "item_label": [
                        "Boys on Film",
                        "Boys on Film 1",
                        "LGBTQ+",
                        "LGBT",
                        "Short",
                    ],
                    "summary": "Test collection summary",
                }
            }
        }

        result = extract_collection_metadata(data)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["collection"],
            "Boys On Film 1. Hard Love",
        )
        self.assertEqual(
            result[0]["configuration"]["url_poster"],
            "https://www.themoviedb.org/t/p/w1280/example.jpg",
        )
        self.assertEqual(
            result[0]["configuration"]["item_label"],
            ["Boys on Film", "Boys on Film 1", "LGBTQ+", "LGBT", "Short"],
        )

    def test_extract_collection_metadata_preserves_unknown_settings(self):
        data = {
            "collections": {
                "Test Collection": {
                    "imdb_id": ["tt0010281"],
                    "custom_setting": "preserve me",
                }
            }
        }

        result = extract_collection_metadata(data)

        self.assertEqual(
            result[0]["configuration"]["custom_setting"],
            "preserve me",
        )

    def test_extract_collection_metadata_preserves_multiple_builders(self):
        data = {
            "collections": {
                "Test Collection": {
                    "imdb_id": ["tt0010281"],
                    "tmdb_collection": 12345,
                    "item_label": ["LGBTQ+"],
                }
            }
        }

        result = extract_collection_metadata(data)

        self.assertEqual(
            result[0]["builders"],
            ["imdb_id", "tmdb_collection"],
        )
        self.assertEqual(
            result[0]["configuration"]["item_label"],
            ["LGBTQ+"],
        )

        # Preserve the original values for every builder type.
        self.assertEqual(
            result[0]["builder_definitions"],
            {
                "imdb_id": ["tt0010281"],
                "tmdb_collection": 12345,
            },
        )


    def test_extract_collection_metadata_without_imdb_builder(self):
        data = {
            "collections": {
                "TMDb Collection": {
                    "tmdb_collection": 12345,
                    "url_poster": "https://example.com/poster.jpg",
                    "summary": "A TMDb collection",
                }
            }
        }

        result = extract_collection_metadata(data)

        self.assertEqual(
            result[0]["builders"],
            ["tmdb_collection"],
        )
        self.assertEqual(
            result[0]["configuration"]["summary"],
            "A TMDb collection",
        )

    def test_extracts_entries_without_imdb_ids(self):
        """Entries without IMDb IDs remain in the extracted memberships."""

        from ruamel.yaml import YAML
        from catalogue_import.kometa.extractor import (
            extract_imdb_memberships
        )

        yaml = YAML(typ="rt")

        sample_yaml = """
        collections:
            Test Collection:
                imdb_id:
                - tt0000001 # First film (2020)
                - # Second film (2021)
                - tt0000003 # Third film (2022)
        """

        data = yaml.load(sample_yaml)
        imdb_ids = data["collections"]["Test Collection"]["imdb_id"]
        # print("PARSED ENTRIES:", list(enumerate(imdb_ids)))
        result = extract_imdb_memberships(data)

        self.assertEqual(len(result), 3)
        self.assertEqual(result[1]["imdb_id"], None)
        self.assertEqual(result[1]["position"], 1)

    def test_extract_release_year_from_annotation(self):
        from catalogue_import.kometa.extractor import (
            extract_release_year
        )

        annotation = "# Portrait of a Lady on Fire (2019)"

        result = extract_release_year(annotation)

        self.assertEqual(result, 2019)

    def test_extract_release_year_from_short_film_annotation(self):
        from catalogue_import.kometa.extractor import (
            extract_release_year
        )

        annotation = "# Example Short Film (2020) [Short]"

        result = extract_release_year(annotation)

        self.assertEqual(result, 2020)

    def test_extract_release_year_returns_none_without_year(self):
        from catalogue_import.kometa.extractor import (
            extract_release_year
        )

        annotation = "# Example Film [Short]"

        result = extract_release_year(annotation)

        self.assertEqual(result, None)

    def test_extract_film_title_from_annotation(self):
        from catalogue_import.kometa.extractor import (
            extract_film_title
        )

        annotation = "# Portrait of a Lady on Fire (2019)"

        result = extract_film_title(annotation)

        self.assertEqual(result, "Portrait of a Lady on Fire")

    def test_extract_film_title_from_short_annotation(self):
        from catalogue_import.kometa.extractor import (
            extract_film_title
        )

        annotation = "# Example Short Film (2020) [Short]"

        result = extract_film_title(annotation)

        self.assertEqual(result, "Example Short Film")

    def test_extract_release_year_returns_none_without_year(self):
        from catalogue_import.kometa.extractor import (
            extract_release_year
        )

        annotation = "# Example Film [Short]"

        result = extract_release_year(annotation)

        self.assertEqual(result, None)

class BuilderReferenceExtractionTest(SimpleTestCase):
    """Tests extraction of non-IMDb Kometa builder references."""

    def test_extracts_builder_references_and_preserves_values(self):
        """Builder references retain their original identifiers and collections."""

        data = {
            "collections": {
                "IMDb Lists": {
                    "imdb_list": [
                        "ls507989915",
                        "ls4108590789",
                    ],
                },
                "TMDb Collection": {
                    "tmdb_collection": 545187,
                },
                "TVDb List": {
                    "tvdb_list": "https://thetvdb.com/series/heartstopper",
                },
                "TVDb Show": {
                    "tvdb_show": "395494,",
                },
                "Repeated TMDb ID": {
                    "tmdb_collection": 545187,
                },
                "Dynamic Shorts": {
                    "smart_filter": {
                        "all": {
                            "label": "LGBTQ+",
                            "duration.gte": 10,
                        },
                    },
                },
            },
        }

        references = extract_builder_references(data)

        self.assertEqual(len(references), 6)

        self.assertEqual(
            references[0],
            {
                "collection": "IMDb Lists",
                "identifier_type": "imdb_list",
                "identifier_value": "ls507989915",
                "position": 0,
            },
        )

        self.assertEqual(references[1]["identifier_value"], "ls4108590789")
        self.assertEqual(references[2]["identifier_value"], "545187")
        self.assertEqual(
            references[3]["identifier_value"],
            "https://thetvdb.com/series/heartstopper",
        )
        self.assertEqual(references[4]["identifier_value"], "395494,")
        self.assertEqual(references[5]["identifier_value"], "545187")

        # The repeated identifier remains a separate collection appearance.
        self.assertEqual(references[2]["collection"], "TMDb Collection")
        self.assertEqual(references[5]["collection"], "Repeated TMDb ID")

        # Dynamic smart filters are configuration, not individual references.
        self.assertNotIn(
            "Dynamic Shorts",
            [reference["collection"] for reference in references],
        )

class FilmTitleExtractionTest(SimpleTestCase):
    """Tests extraction of film titles from Kometa annotations."""

    def test_extracts_title_with_year(self):
        self.assertEqual(
            extract_film_title("# Ben-Hur (1959) ** homosexual subtext"),
            "Ben-Hur",
        )

    def test_extracts_title_without_year_and_description(self):
        self.assertEqual(
            extract_film_title(
                "# A Streetcar Named Desire ** significant LGBT themes"
            ),
            "A Streetcar Named Desire",
        )

    def test_removes_leading_annotation_markers(self):
        self.assertEqual(
            extract_film_title("# ** Spartacus Restored Edition (1960)"),
            "Spartacus Restored Edition",
        )

    def test_preserves_asterisks_inside_film_title(self):
        self.assertEqual(
            extract_film_title("# Totally F***ed Up (1993)"),
            "Totally F***ed Up",
        )

    def test_preserves_original_title_annotation_separately(self):
        self.assertEqual(
            extract_film_title("# Dear Tenant (2020) {original_title-Qin ai de fang ke}"),
            "Dear Tenant",
        )

    def test_removes_list_checked_annotation(self):
        self.assertEqual(
            extract_film_title("# Blood Out of a Stone (2018) *** List Checked ***"),
            "Blood Out of a Stone",
        )
