import unittest

from college_ops_copilot_core import Ticket


class CollegeOpsTests(unittest.TestCase):
    def test_complete_ticket_routes(self):
        result = Ticket("1", "exam", {"student_id": "S", "course_code": "ML"}).assess()
        self.assertEqual(result["office"], "examinations")
        self.assertEqual(result["outcome"], "ROUTE")

    def test_missing_field_asks(self):
        result = Ticket("1", "fees", {"student_id": "S"}).assess()
        self.assertEqual(result["outcome"], "ASK")
        self.assertIn("payment_reference", result["missing"])

    def test_whitespace_only_required_fields_are_missing(self):
        result = Ticket("1", " fees ", {"student_id": " S1 ", "payment_reference": "   "}).assess()
        self.assertEqual(result["outcome"], "ASK")
        self.assertEqual(result["missing"], ["payment_reference"])

    def test_invalid_ticket_identity_and_field_types_are_rejected(self):
        with self.assertRaises(ValueError):
            Ticket(" ", "exam", {})
        with self.assertRaises(ValueError):
            Ticket("1", "exam", {"student_id": 123})

    def test_unknown_category_asks_for_clarification(self):
        result = Ticket("1", "other", {}).assess()
        self.assertEqual(result["outcome"], "ASK")
        self.assertIsNone(result["office"])

    def test_empty_field_names_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "field names must be non-empty"):
            Ticket("1", "exam", {" ": "S1"})

    def test_whitespace_colliding_field_names_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique after whitespace normalization"):
            Ticket("1", "exam", {"student_id": "S1", " student_id ": "S2"})

    def test_distinct_field_names_with_whitespace_are_normalized(self):
        result = Ticket("1", "exam", {" student_id ": " S1 ", " course_code ": " ML "}).assess()
        self.assertEqual(result["outcome"], "ROUTE")


if __name__ == "__main__":
    unittest.main()
