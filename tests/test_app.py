import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as app_module
from models import GradeBook


class TestRoutes(unittest.TestCase):
    def setUp(self):
        # throwaway in-memory gradebook so the real data/students.json is never touched
        self._real_book = app_module.gradebook
        app_module.gradebook = GradeBook()
        self.client = app_module.app.test_client()

    def tearDown(self):
        app_module.gradebook = self._real_book

    def test_add_valid_student_shows_average_and_status(self):
        r = self.client.post("/add", data={"name": "Ana", "score1": "80", "score2": "90", "score3": "85"},
                             follow_redirects=True)
        html = r.get_data(as_text=True)
        self.assertIn("Ana", html)
        self.assertIn("85.00", html)
        self.assertIn("Pass", html)

    def test_invalid_score_shows_readable_message(self):
        r = self.client.post("/add", data={"name": "Ben", "score1": "105", "score2": "90", "score3": "85"},
                             follow_redirects=True)
        self.assertIn("must be between 0 and 100", r.get_data(as_text=True))
        self.assertEqual(len(app_module.gradebook.students), 0)


if __name__ == "__main__":
    unittest.main()