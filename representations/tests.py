
from django.test import TestCase
from representations.models import Representation
from representations.lookup import find_representation


class RepresentationModelTest(TestCase):

    def test_representation_creation(self):
        representation = Representation.objects.create(
            name="Bisexual",
            code="B",
            aliases=["Bi"],
            category="sexual_orientation",
            definition="Attraction to more than one gender"
        )

        self.assertIsInstance(representation, Representation)
        self.assertEqual(representation.name, "Bisexual")
        self.assertEqual(representation.code, "B")
        self.assertEqual(representation.category, "sexual_orientation")

    def test_representation_string_representation(self):
        representation = Representation.objects.create(
            name="Non-binary",
            code="NB",
            category="gender_identity",
            definition="A gender identity that is not exclusively male or female."
        )

        self.assertEqual(str(representation), "Non-binary")

    def test_nb_is_retained_as_non_binary_code(self):
        representation = Representation.objects.create(
            name="Non-binary",
            code="NB",
            category="gender_identity",
            definition="A gender identity that is not exclusively male or female."
        )

        self.assertEqual(representation.code, "NB")
        self.assertEqual(representation.name, "Non-binary")

    def test_representation_category_choices(self):
        choices = Representation.CATEGORY_CHOICES
        self.assertEqual(len(choices), 12)
        self.assertIn(("sexual_orientation", "Sexual orientation"), choices)
        self.assertIn(("gender_identity", "Gender identity"), choices)
        self.assertIn(("romantic_orientation", "Romantic orientation"), choices)
        self.assertIn(("sex_characteristics", "Sex characteristics"), choices)
        self.assertIn(("broader_identity", "Broader identity"), choices)
        self.assertIn(("gender_expression", "Gender expression"), choices)
        self.assertIn(("performance_and_culture", "Performance and culture"), choices)
        self.assertIn(("subculture", "Subculture"), choices)
        self.assertIn(("relationship_identity", "Relationship identity"), choices)
        self.assertIn(("umbrella_classification", "Umbrella classification"), choices)
        self.assertIn(("descriptive_metadata", "Descriptive metadata"), choices)
        self.assertIn(("narrative_representation", "Narrative representation"),choices)

    def test_representation_can_be_found_by_code_alias_or_name(self):
        representation = Representation.objects.create(
            name="Bisexual",
            code="B",
            aliases=["Bi", "Bisexuality"],
            category="sexual_orientation",
            definition="Attraction to more than one gender"
        )

        self.assertEqual(find_representation("B"), representation)
        self.assertEqual(find_representation("Bi"), representation)
        self.assertEqual(find_representation("BI"), representation)
        self.assertEqual(find_representation("Bisexual"), representation)
        self.assertEqual(find_representation("Bisexuality"), representation)

    def test_representation_lookup_handles_invalid_values(self):
        self.assertEqual(find_representation("Unknown"), None)
        self.assertEqual(find_representation(""), None)
        self.assertEqual(find_representation("   "), None)
        self.assertEqual(find_representation(None), None)
        self.assertEqual(find_representation(123), None)