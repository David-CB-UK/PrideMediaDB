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


"""
Tests for the Kometa master catalogue.

These tests check that the source contains the
structure required for the catalogue import.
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

    def test_master_catalogue_report_records_duplicate_positions(self):
        """The report should record where repeated IDs appear."""
        data = {
            "collections": {
                "LGBTQ+ Collection": {
                    "imdb_id": [
                        "tt1234567",
                        "tt7654321",
                        "tt1234567",
                        "tt9876543",
                        "tt7654321",
                    ]
                }
            }
        }

        report = get_master_catalogue_report(data)

        self.assertEqual(
            report["duplicate_id_locations"],
            {
                "tt1234567": [1, 3],
                "tt7654321": [2, 5],
            }
        )