import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import GradeBook, ValidationError


class TestGradeBook(unittest.TestCase):
    def setUp(self):
        self.book = GradeBook()

    def test_1_average_of_80_90_85_is_85(self):
        s = self.book.add_student("Ana", ["80", "90", "85"])
        self.assertEqual(s.calculate_average(), 85)

    def test_2_score_105_rejected(self):
        with self.assertRaises(ValidationError) as ctx:
            self.book.add_student("Ben", ["105", "90", "85"])
        self.assertIn("between 0 and 100", str(ctx.exception))

    def test_3_blank_name_rejected(self):
        with self.assertRaises(ValidationError):
            self.book.add_student("   ", ["80", "90", "85"])

    def test_4_non_numeric_score_rejected(self):
        with self.assertRaises(ValidationError):
            self.book.add_student("Cy", ["abc", "90", "85"])

    def test_5_boundary_75_passes_74_99_fails(self):
        self.assertEqual(self.book.add_student("D", ["75", "75", "75"]).get_status(), "Pass")
        self.assertEqual(self.book.add_student("E", ["74.99", "74.99", "74.99"]).get_status(), "Fail")

    def test_6_boundaries_0_and_100_accepted_negative_rejected(self):
        self.book.add_student("F", ["0", "100", "50"])
        with self.assertRaises(ValidationError):
            self.book.add_student("G", ["-1", "50", "50"])

    def test_7_missing_score_rejected(self):
        with self.assertRaises(ValidationError):
            self.book.add_student("H", ["80", "90", ""])

    def test_8_two_scores_rejected(self):
        with self.assertRaises(ValidationError):
            self.book.add_student("I", ["80", "90"])

    def test_9_remove_and_reset(self):
        s = self.book.add_student("J", ["80", "80", "80"])
        self.assertTrue(self.book.remove_student(s.id))
        self.assertFalse(self.book.remove_student(999))
        self.book.add_student("K", ["80", "80", "80"])
        self.book.reset()
        self.assertEqual(self.book.students, [])


if __name__ == "__main__":
    unittest.main()