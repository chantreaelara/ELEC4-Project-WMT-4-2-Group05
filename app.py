"""Flask routes and request handling for the Student Grade Management System."""
import os

from flask import (
    Flask, render_template, request, redirect, url_for, flash, jsonify, abort,
)

from models import (
    GradeBook, ValidationError, DuplicateNameError,
    PASSING_AVERAGE, MAX_SCORE, MIN_SCORE,
)

app = Flask(__name__)
app.secret_key = "dev-only-change-me"   # needed for flash(); not a real secret

# Students are saved to data/students.json and reloaded on every start.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "students.json")
gradebook = GradeBook(DATA_FILE)


def _form_scores():
    """Collect the three score inputs from an HTML form."""
    return [
        request.form.get("score1", ""),
        request.form.get("score2", ""),
        request.form.get("score3", ""),
    ]


# =====================================================================
# Web pages
# =====================================================================
@app.route("/")
def index():
    return render_template(
        "index.html",
        students=gradebook.students,
        class_average=gradebook.class_average(),
        passed=gradebook.count_passed(),
        threshold=PASSING_AVERAGE,
        min_score=MIN_SCORE,
        max_score=MAX_SCORE,
    )


@app.route("/add", methods=["POST"])
def add():
    try:
        student = gradebook.add_student(request.form.get("name", ""), _form_scores())
        flash(f"Added {student.name}.", "ok")
    except ValidationError as error:       # also catches DuplicateNameError
        flash(str(error), "error")
    return redirect(url_for("index"))      # POST/Redirect/GET


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit(student_id):
    student = gradebook.get_student(student_id)
    if student is None:
        flash("That student no longer exists.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            gradebook.update_student(
                student_id, request.form.get("name", ""), _form_scores()
            )
            flash(f"Updated {student.name}.", "ok")
            return redirect(url_for("index"))
        except ValidationError as error:   # also catches DuplicateNameError
            flash(str(error), "error")
            return redirect(url_for("edit", student_id=student_id))

    return render_template(
        "edit.html", student=student, min_score=MIN_SCORE, max_score=MAX_SCORE
    )


@app.route("/remove/<int:student_id>", methods=["POST"])
def remove(student_id):
    if gradebook.remove_student(student_id):
        flash("Student removed.", "ok")
    else:
        flash("That student no longer exists.", "error")
    return redirect(url_for("index"))


@app.route("/reset", methods=["POST"])
def reset():
    gradebook.reset()
    flash("All students cleared.", "ok")
    return redirect(url_for("index"))


# =====================================================================
# JSON API  (all under /api)
# =====================================================================
def _json_payload():
    """Return (name, raw_scores) from the JSON body, or raise ValidationError."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    scores = data.get("scores")
    if not isinstance(scores, list):
        raise ValidationError('"scores" must be a list, e.g. [80, 90].')
    name = data.get("name")
    if name is not None and not isinstance(name, str):
        raise ValidationError('"name" must be a string.')
    # Let the model do the number checking; just turn each item into text.
    raw_scores = ["" if s is None else str(s) for s in scores]
    return name, raw_scores


def _api_student_or_404(student_id):
    student = gradebook.get_student(student_id)
    if student is None:
        abort(404, description="Student not found.")
    return student


@app.route("/api/students", methods=["GET"])
def api_list():
    return jsonify([s.to_dict() for s in gradebook.students])


@app.route("/api/students/<int:student_id>", methods=["GET"])
def api_get(student_id):
    return jsonify(_api_student_or_404(student_id).to_dict())


@app.route("/api/students", methods=["POST"])
def api_create():
    try:
        name, raw_scores = _json_payload()
        student = gradebook.add_student(name, raw_scores)
    except DuplicateNameError as error:
        return jsonify(error=str(error)), 409
    except ValidationError as error:
        return jsonify(error=str(error)), 400
    response = jsonify(student.to_dict())
    response.status_code = 201
    response.headers["Location"] = url_for("api_get", student_id=student.id)
    return response


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def api_update(student_id):
    _api_student_or_404(student_id)
    try:
        name, raw_scores = _json_payload()
        student = gradebook.update_student(student_id, name, raw_scores)
    except DuplicateNameError as error:
        return jsonify(error=str(error)), 409
    except ValidationError as error:
        return jsonify(error=str(error)), 400
    return jsonify(student.to_dict())


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def api_delete(student_id):
    _api_student_or_404(student_id)
    gradebook.remove_student(student_id)
    return "", 204


@app.route("/api/summary", methods=["GET"])
def api_summary():
    average = gradebook.class_average()
    return jsonify(
        total_students=len(gradebook.students),
        class_average=None if average is None else round(average, 2),
        passed=gradebook.count_passed(),
        passing_average=PASSING_AVERAGE,
    )


@app.errorhandler(404)
@app.errorhandler(405)
def api_error(error):
    """Return JSON errors for /api URLs; normal HTML pages elsewhere."""
    if request.path.startswith("/api/"):
        return jsonify(error=error.description), error.code
    return error


if __name__ == "__main__":
    app.run(debug=True)