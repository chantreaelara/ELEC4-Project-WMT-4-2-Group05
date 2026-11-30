"""Core logic for the Student Grade Management System.

All validation, averaging and Pass/Fail decisions happen here in Python.
app.py only passes form data in and sends results to the templates.
"""
import json
import math
import os

PASSING_AVERAGE = 75.0   # documented passing threshold (average >= 75 passes)
MIN_SCORE = 0.0
MAX_SCORE = 100.0
MIN_ASSESSMENTS = 3      # required scores
MAX_ASSESSMENTS = 3      # all three are required


class ValidationError(ValueError):
    """Raised with a readable message when user input is not acceptable."""


class DuplicateNameError(ValidationError):
    """Raised when another student already has this name."""


class Student:
    """One student and their assessment scores."""

    def __init__(self, student_id, name, scores):
        self.id = student_id
        self.name = name
        self.scores = scores          # list of floats

    def calculate_average(self):
        """Final average = sum of scores / number of scores."""
        total = 0.0
        for score in self.scores:
            total += score
        return total / len(self.scores)

    def get_status(self):
        """Return 'Pass' if the average meets the threshold, else 'Fail'."""
        if self.calculate_average() >= PASSING_AVERAGE:
            return "Pass"
        return "Fail"

    def to_dict(self):
        """Plain-dict form used by the JSON API."""
        return {
            "id": self.id,
            "name": self.name,
            "scores": self.scores,
            "average": round(self.calculate_average(), 2),
            "status": self.get_status(),
        }


class GradeBook:
    """Keeps students in memory and, optionally, in a JSON file.

    If data_file is given, students are loaded from it at startup and the
    file is rewritten after every change, so data survives restarts.
    With data_file=None everything stays in memory only (handy for tests).
    """

    def __init__(self, data_file=None):
        self.data_file = data_file
        self.students = []
        self._next_id = 1
        self._load()

    # ---------- saving / loading ----------
    def _load(self):
        """Read students from the JSON file. Missing or broken file = start empty."""
        if not self.data_file or not os.path.exists(self.data_file):
            return
        try:
            with open(self.data_file, encoding="utf-8") as f:
                data = json.load(f)
            students = []
            for item in data.get("students", []):
                scores = [float(x) for x in item["scores"]]
                students.append(Student(int(item["id"]), str(item["name"]), scores))
            self.students = students
            highest = max((s.id for s in students), default=0)
            self._next_id = max(int(data.get("next_id", 1)), highest + 1)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            print(f"Warning: could not read {self.data_file}; starting empty.")
            self.students = []
            self._next_id = 1

    def _save(self):
        """Write all students to the JSON file (no-op when data_file is None)."""
        if not self.data_file:
            return
        folder = os.path.dirname(self.data_file)
        if folder:
            os.makedirs(folder, exist_ok=True)
        data = {
            "next_id": self._next_id,
            "students": [
                {"id": s.id, "name": s.name, "scores": s.scores}
                for s in self.students
            ],
        }
        temp_path = self.data_file + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(temp_path, self.data_file)   # safe replace, avoids half-written file

    # ---------- validation helpers ----------
    @staticmethod
    def _clean_name(name):
        name = (name or "").strip()
        if not name:
            raise ValidationError("Student name cannot be blank.")
        return name

    @staticmethod
    def _normalize_name(name):
        """Lowercase and collapse spaces so 'Ana  Cruz' == 'ana cruz'."""
        return " ".join(name.split()).casefold()

    def _check_duplicate_name(self, name, ignore_id=None):
        """Raise DuplicateNameError if another student already has this name.

        ignore_id lets a student keep their own name when being edited.
        """
        target = self._normalize_name(name)
        for s in self.students:
            if s.id != ignore_id and self._normalize_name(s.name) == target:
                raise DuplicateNameError(
                    f'A student named "{s.name}" already exists.'
                )

    @staticmethod
    def _parse_score(raw, label):
        raw = (raw or "").strip()
        try:
            value = float(raw)
        except ValueError:
            raise ValidationError(f"{label} must be a number (got '{raw}').")
        if math.isnan(value) or math.isinf(value):
            raise ValidationError(f"{label} must be a real number.")
        if value < MIN_SCORE or value > MAX_SCORE:
            raise ValidationError(
                f"{label} must be between {MIN_SCORE:g} and {MAX_SCORE:g} (got {value:g})."
            )
        return value

    def _validate(self, name, raw_scores, required=MIN_ASSESSMENTS, ignore_id=None):
        """Return (clean_name, list_of_float_scores) or raise ValidationError.

        Shared by add and update so both enforce exactly the same rules.
        raw_scores: list of strings. Empty strings beyond the first
        `required` are skipped (optional assessments).
        """
        name = self._clean_name(name)
        self._check_duplicate_name(name, ignore_id)
        if required == MAX_ASSESSMENTS:
            if len(raw_scores) != required:
                raise ValidationError(f"Exactly {required} scores are required.")
        elif len(raw_scores) < required:
            raise ValidationError(f"At least {required} scores are required.")
        elif len(raw_scores) > MAX_ASSESSMENTS:
            raise ValidationError(f"At most {MAX_ASSESSMENTS} scores are allowed.")
        scores = []
        for i, raw in enumerate(raw_scores, start=1):
            if i > required and not (raw or "").strip():
                continue                      # optional score left empty
            scores.append(self._parse_score(raw, f"Assessment {i}"))
        return name, scores

    # ---------- operations ----------
    def add_student(self, name, raw_scores, required=MIN_ASSESSMENTS):
        """Validate input and add a student."""
        name, scores = self._validate(name, raw_scores, required)
        student = Student(self._next_id, name, scores)
        self._next_id += 1
        self.students.append(student)
        self._save()
        return student

    def get_student(self, student_id):
        """Return the Student with this id, or None."""
        for student in self.students:
            if student.id == student_id:
                return student
        return None

    def update_student(self, student_id, name, raw_scores, required=MIN_ASSESSMENTS):
        """Validate input and replace a student's name and scores.

        Returns the Student, or None if the id does not exist. Validation
        runs first, so a bad edit never leaves a half-changed record.
        """
        student = self.get_student(student_id)
        if student is None:
            return None
        name, scores = self._validate(name, raw_scores, required, ignore_id=student_id)
        student.name = name
        student.scores = scores
        self._save()
        return student

    def remove_student(self, student_id):
        student = self.get_student(student_id)
        if student is None:
            return False
        self.students.remove(student)
        self._save()
        return True

    def reset(self):
        self.students = []
        self._next_id = 1
        self._save()

    def class_average(self):
        if not self.students:
            return None
        total = 0.0
        for s in self.students:
            total += s.calculate_average()
        return total / len(self.students)

    def count_passed(self):
        return sum(1 for s in self.students if s.get_status() == "Pass")
