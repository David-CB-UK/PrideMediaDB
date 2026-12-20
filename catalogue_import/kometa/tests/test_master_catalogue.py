
"""
Tests for the Kometa master catalogue.

These tests check that the source contains the
structure required for the catalogue import.

* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

from django.test import SimpleTestCase
from catalogue_import.kometa.validator import validate_master_catalogue
from pathlib import Path
from catalogue_import.kometa.yaml_reader import load_yaml
from catalogue_import.kometa.validator import get_master_catalogue_report

class TestMasterCatalogueValidation(SimpleTestCase):
    """Tests for validating the master film catalogue."""

    def setUp(self):
        # A small example of the structure used by the real YAML.
        self.valid_data = {
            "templates": {},
            "collections": {
                "LGBTQ+ Collection": {
                    "imdb_id": [
                        "tt0215495",
                        "tt0010281",
                    ]
                }
            }
        }

    def test_valid_master_catalogue(self):
        """A correctly structured master catalogue should pass."""
        errors = validate_master_catalogue(self.valid_data)

        self.assertEqual(errors, [])
    
    
    def test_real_yaml_master_catalogue(self):
        """The actual Kometa YAML should pass master validation."""

        # Find the project root and locate the source YAML file.
        project_root = Path(__file__).resolve().parents[3]
        source_path = project_root / "data" / "kometa" / "Movies-LGBT.yml"

        # Load the YAML using the existing reader.
        data = load_yaml(source_path)

        # Check the master catalogue structure and IMDb identifiers.
        errors = validate_master_catalogue(data)

        self.assertEqual(errors, [])

    def test_missing_collections_section(self):
        """The source must contain a collections section."""
        data = {"templates": {}}

        errors = validate_master_catalogue(data)

        self.assertTrue(errors)

    def test_missing_master_collection(self):
        """The master LGBTQ+ collection must exist."""
        data = {
            "templates": {},
            "collections": {}
        }

        errors = validate_master_catalogue(data)

        self.assertTrue(errors)

    def test_master_imdb_id_must_be_a_list(self):
        """The master IMDb identifiers must be stored in a list."""
        data = {
            "templates": {},
            "collections": {
                "LGBTQ+ Collection": {
                    "imdb_id": "tt0215495"
                }
            }
        }

        errors = validate_master_catalogue(data)

        self.assertTrue(errors)


    def test_invalid_imdb_identifier_is_reported(self):
        """IMDb identifiers must start with tt and contain digits."""
        self.valid_data["collections"]["LGBTQ+ Collection"]["imdb_id"] = [
            "not-an-imdb-id"
        ]

        errors = validate_master_catalogue(self.valid_data)

        self.assertTrue(errors)

    def test_missing_imdb_identifier_is_allowed(self):
        """Missing identifiers are retained for separate review."""
        self.valid_data["collections"]["LGBTQ+ Collection"]["imdb_id"] = [
            None
        ]

        errors = validate_master_catalogue(self.valid_data)

        self.assertEqual(errors, [])

    def test_duplicate_imdb_identifiers_are_allowed(self):
        """Repeated IDs must not be rejected during validation."""
        self.valid_data["collections"]["LGBTQ+ Collection"]["imdb_id"] = [
            "tt0215495",
            "tt0215495",
        ]

        errors = validate_master_catalogue(self.valid_data)

        self.assertEqual(errors, [])
    
    
    def test_master_catalogue_report_counts_entries(self):
        """The report should count all master catalogue entries."""
        self.valid_data["collections"]["LGBTQ+ Collection"]["imdb_id"] = [
            "tt0215495",
            "tt0010281",
            None,
        ]

        report = get_master_catalogue_report(self.valid_data)

        self.assertEqual(report["total_entries"], 3)
        self.assertEqual(report["valid_ids"], 2)
        self.assertEqual(report["missing_ids"], 1)

    def test_master_catalogue_report_identifies_duplicates(self):
        """The report should identify repeated IMDb identifiers."""
        self.valid_data["collections"]["LGBTQ+ Collection"]["imdb_id"] = [
            "tt0215495",
            "tt0215495",
            "tt0010281",
        ]

        report = get_master_catalogue_report(self.valid_data)

        self.assertEqual(report["duplicate_ids"], ["tt0215495"])
        self.assertEqual(report["duplicate_occurrences"], 1)

    def test_master_catalogue_report_counts_invalid_ids(self):
        """The report should count identifiers with an invalid format."""
        self.valid_data["collections"]["LGBTQ+ Collection"]["imdb_id"] = [
            "tt0215495",
            "not-an-imdb-id",
        ]

        report = get_master_catalogue_report(self.valid_data)

        self.assertEqual(report["valid_ids"], 1)
        self.assertEqual(report["invalid_ids"], 1)


    def test_catalogue_report_identifies_invalid_ids_with_positions(self):
        """Invalid IDs include their collection and original position."""
        from catalogue_import.kometa.validator import (
            get_catalogue_validation_report
        )

        sample_data = {
            "collections": {
                "LGBTQ+ Collection": {
                    "imdb_id": [
                        "tt1234567",
                        "tt0054403 The Trial of Oscar Wilde (1960)",
                    ]
                },
                "Boys on Film": {
                    "imdb_id": ["invalid-id"]
                },
            }
        }

        report = get_catalogue_validation_report(sample_data)

        self.assertEqual(len(report["invalid_entries"]), 2)
        self.assertEqual(
            report["invalid_entries"][0]["collection"],
            "LGBTQ+ Collection"
        )
        self.assertEqual(
            report["invalid_entries"][0]["position"], 1
        )
        self.assertEqual(
            report["invalid_entries"][0]["value"],
            "tt0054403 The Trial of Oscar Wilde (1960)"
        )

    def test_catalogue_report_identifies_missing_ids(self):
        """Missing IDs are reported without removing their positions."""
        from catalogue_import.kometa.validator import (
            get_catalogue_validation_report
        )

        sample_data = {
            "collections": {
                "Boys on Film": {
                    "imdb_id": ["tt1234567", None]
                }
            }
        }

        report = get_catalogue_validation_report(sample_data)

        self.assertEqual(len(report["missing_entries"]), 1)
        self.assertEqual(
            report["missing_entries"][0]["position"], 1
        )

    def test_catalogue_report_does_not_flag_cross_collection_memberships(self):
        """An ID appearing in different collections is not an error."""
        from catalogue_import.kometa.validator import (
            get_catalogue_validation_report
        )

        sample_data = {
            "collections": {
                "LGBTQ+ Collection": {
                    "imdb_id": ["tt1234567"]
                },
                "Boys on Film": {
                    "imdb_id": ["tt1234567"]
                }
            }
        }

        report = get_catalogue_validation_report(sample_data)

        self.assertEqual(report["invalid_entries"], [])
        self.assertEqual(report["missing_entries"], [])


    def test_catalogue_report_identifies_repeated_memberships(self):
        """Repeated IDs within one collection are reported."""
        from catalogue_import.kometa.validator import (
            get_catalogue_validation_report
        )

        sample_data = {
            "collections": {
                "Boys on Film": {
                    "imdb_id": [
                        "tt1234567",
                        "tt7654321",
                        "tt1234567",
                    ]
                }
            }
        }

        report = get_catalogue_validation_report(sample_data)

        self.assertEqual(len(report["duplicate_memberships"]), 1)
        self.assertEqual(
            report["duplicate_memberships"][0]["collection"],
            "Boys on Film"
        )
        self.assertEqual(
            report["duplicate_memberships"][0]["imdb_id"],
            "tt1234567"
        )
        self.assertEqual(
            report["duplicate_memberships"][0]["positions"],
            [0, 2]
        )
