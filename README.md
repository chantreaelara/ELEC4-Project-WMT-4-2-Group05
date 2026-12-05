# Student Gradebook (Flask)

ELEC4 Python Term Project, TITLE:

- **Group Number:** _(05)_
- **Section:** _(BSIT WMT 4-2)_
- **Members and contributions:**
     
  - _(Rechell Ann N. Petras:  started the project, including the Flask routes in `app.py`, the `Student` and `GradeBook` classes with validation in `models.py`, the page templates and basic layout, the Edit feature, the JSON API under `/api`, and saving data to a JSON file.)_
  - _(Rex R. Macaraeg: Incharge in documentation, cloned the project so that screesnshots will be included in the document needed.)_
  - _(Leslie D. Solomon: feat(ui): redesign interface with responsive layout, icons and safe delete. Added a responsive layout, SVG icons, delete confirmation dialogs, dashboard gauge tiles, an upgraded records table, a live-preview edit page, a Back button, and dismissible messages, modifying static/style.css, templates/base.html, templates/index.html, and templates/edit.html.)_
  - _(Jecelle R. Flores: made minimal UI revisions to the interface (static/style.css, templates/base.html, templates/index.html, and templates/edit.html), and presented the Jinja2 part of the demo, explaining how templates/index.html uses template inheritance (`{% extends %}`), the `for` loop for table rows, the `format` filter for 2-decimal averages, the `lower` filter for the Pass/Fail badge, and `if/else` for the student table or the empty-records message.)_
  - _(Novito G. Novida: handled the project documentation (title/members, problem & objectives, features, class/route overview, test summary, and limitations) and presented the Testing and Closing parts—running the live unittest demo for our 11 passing tests, explaining our limitations (JSON storage and no login), and wrapping up the presentation.)_


## Overview

A small web app for recording students and their assessment scores. It computes each student's average and shows Pass or Fail. It is built with Flask and Jinja2, with the core logic in two Python classes (`Student` and `GradeBook`).

Besides the required features, the project has an Edit page, a JSON API with full CRUD, and saving to a JSON file so the data survives a restart (no SQL or database needed).

## Objective

Show how to use Python classes, Flask routes, HTML forms and Jinja2 templates to build a simple record-keeping app with input validation and unit tests.

## Features

- Add a student with a name and **three required** assessment scores.
- Average = sum of scores ÷ number of scores.
- Table showing scores, average and Pass/Fail status.
- Passing grade: average **75 or higher**.
- Validation: rejects blank names, non-numeric scores, scores outside 0 to 100, and anything other than exactly 3 scores.
- Edit a student's name and scores.
- Remove one student, or Clear All.
- Summary: number of students, class average, passed and failed counts.
- JSON API (see below).
- Data is saved to `data/students.json` and loaded again at startup.

## Project structure

```
gradebook/
├── app.py                  Flask routes and JSON API
├── models.py               Student and GradeBook classes, validation, saving
├── requirements.txt        Dependencies (Flask)
├── README.md
├── .gitignore
├── data/
│   └── students.json      Saved student data (sample students included)
├── templates/
│   ├── base.html           Shared layout
│   ├── index.html          Add form and student table
│   └── edit.html           Edit form
├── static/
│   └── style.css
└── tests/
    ├── __init__.py
    ├── test_models.py      Tests for Student and GradeBook
    └── test_app.py         Tests for Flask routes
```

## Class and route overview

### Classes (`models.py`)

| Class | Purpose |
|-------|---------|
| `Student` | Holds an id, name and scores. `calculate_average()` returns the average and `get_status()` returns "Pass" or "Fail". |
| `GradeBook` | Holds all students. Adds, edits, removes and resets students, validates input, and saves to and loads from the JSON file. |
| `ValidationError` | Raised when input is invalid. Its message is shown to the user. |

### Web routes (`app.py`)

| Method | URL | Purpose |
|--------|-----|---------|
| GET | `/` | Show the add form and the student table |
| POST | `/add` | Add a student, then redirect to `/` |
| GET | `/edit/<id>` | Show the edit form with current values |
| POST | `/edit/<id>` | Save changes, then redirect to `/` |
| POST | `/remove/<id>` | Remove one student |
| POST | `/reset` | Clear all students |

The app uses the POST/Redirect/GET pattern, so refreshing the page does not resubmit a form. Errors are shown with Flask's `flash` messages.

## API

JSON only, under `/api`. Errors return `{"error": "..."}` with status 400 (bad input) or 404 (unknown id).

| Method | URL | Purpose |
|--------|-----|---------|
| GET | `/api/students` | List all students |
| GET | `/api/students/<id>` | Get one student |
| POST | `/api/students` | Create (returns 201) |
| PUT | `/api/students/<id>` | Update name and scores |
| DELETE | `/api/students/<id>` | Remove (returns 204) |
| GET | `/api/summary` | Class average, pass count, total |

Request body for POST and PUT:

```json
{"name": "Ana", "scores": [80, 90, 85]}
```

Example response:

```json
{"id": 1, "name": "Ana", "scores": [80.0, 90.0, 85.0], "average": 85.0, "status": "Pass"}
```

Try it (Git Bash):

```bash
curl -X POST http://127.0.0.1:5000/api/students -H "Content-Type: application/json" -d '{"name":"Ana","scores":[80,90,85]}'
curl http://127.0.0.1:5000/api/students
```

## How to run

1. Open a terminal in the project folder and create a virtual environment (first time only):

   ```
   python -m venv .venv
   ```

2. Activate it (PowerShell):

   ```
   .venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

4. Start the app:

   ```
   python app.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

## Testing

Run all tests from the project folder with the virtual environment active:

```
python -m unittest discover tests -v
```

Result: **Ran 11 tests, OK**.

### Test cases

| # | Test | Input | Expected result |
|---|------|-------|-----------------|
| 1 | Average calculation (`test_models`) | Scores 80, 90, 85 | Average is 85 |
| 2 | Score above 100 (`test_models`) | Score 105 | Rejected: "must be between 0 and 100" |
| 3 | Blank name (`test_models`) | Name of spaces only | Rejected |
| 4 | Non-numeric score (`test_models`) | Score "abc" | Rejected |
| 5 | Pass threshold (`test_models`) | Average 75, then 74.99 | 75 is Pass, 74.99 is Fail |
| 6 | Score limits (`test_models`) | Scores 0 and 100, then -1 | 0 and 100 accepted, -1 rejected |
| 7 | Missing score (`test_models`) | Third score blank | Rejected |
| 8 | Too few scores (`test_models`) | Only two scores | Rejected |
| 9 | Remove and reset (`test_models`) | Remove an id, remove id 999, reset | Valid id removed, unknown id returns False, reset empties the list |
| 10 | Add through the web form (`test_app`) | Ana, 80, 90, 85 | Page shows Ana, 85.00 and Pass |
| 11 | Invalid score through the web form (`test_app`) | Ben, score 105 | Error message shown, no student saved |

The route tests use their own in-memory `GradeBook`, so they never change `data/students.json`.

## Known limitations

- Data is saved in a single JSON file. This is fine for one user but not for many users at the same time, and it is not a real database.
- Clear All also empties the file, so the sample students do not come back by themselves. Keep a spare copy of `students.json` to restore them.
- No login or user accounts. Anyone who can open the page can edit or delete records.
- Exactly three scores are required for every student.
- `debug=True` is for development only and should not be used in production.
