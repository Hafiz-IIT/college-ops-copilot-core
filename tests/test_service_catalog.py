import unittest

from service_catalog import ServiceCatalog, ServiceDefinition, default_catalog


class ServiceCatalogTests(unittest.TestCase):
    def test_default_catalog_routes_complete_exam_request(self):
        result = default_catalog().assess(
            "exam",
            {"student_id": "S1", "course_code": "ML"},
        )
        self.assertEqual(result["outcome"], "ROUTE")
        self.assertEqual(result["office"], "examinations")

    def test_custom_service_can_be_added_without_code_change(self):
        catalog = ServiceCatalog([
            ServiceDefinition("library", "library", frozenset({"student_id"}), 12)
        ])
        result = catalog.assess("library", {"student_id": "S1"})
        self.assertEqual(result["office"], "library")

    def test_duplicate_normalized_categories_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate service category"):
            ServiceCatalog([
                ServiceDefinition("exam", "one", frozenset(), 12),
                ServiceDefinition(" EXAM ", "two", frozenset(), 24),
            ])

    def test_invalid_service_definition_is_rejected(self):
        for args in (
            (" ", "office", frozenset(), 12),
            ("exam", "", frozenset(), 12),
            ("exam", "office", frozenset(), 0),
            ("exam", "office", {"student_id"}, 12),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                ServiceDefinition(*args)

    def test_assessment_normalizes_category_and_fields(self):
        result = default_catalog().assess(
            " EXAM ", {" student_id ": " S1 ", " course_code ": " DS "},
        )
        self.assertEqual(result["outcome"], "ROUTE")


if __name__ == "__main__":
    unittest.main()
