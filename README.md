# Django_hw_system

Scaffold for a homework/assessment platform with:

- Django backend for authoring and API delivery
- React frontend for rendering student-facing assessments
- Two question types: Multiple Choice and Randomized Math
- Role-based API access for teacher and student
- Session-based delivery + submission/grading API

This is inspired by an xBlock-like author/deliver flow (without implementing Open edX internals).

## Project Structure

backend/
- Django + Django REST Framework API
- Admin authoring interface for teacher/editor

frontend/
- React (Vite) assessment player

## Backend Features

- Assessment model
- MultipleChoiceQuestion model:
	- prompt
	- choices JSON list
	- correct_choice_key
- MathQuestion model:
	- prompt_template with variables
	- variable_definitions for random ranges
	- expression for answer logic
	- answer_tolerance

When the teacher/admin edits questions in Django Admin or via API, delivery API returns assessment sessions for the React app.

## API Endpoints

- Auth:
	- POST /api/auth/login/
	- POST /api/auth/logout/
	- POST /api/auth/ensure-roles/ (teacher/superuser only)
- Teacher editor read:
	- GET /api/editor/assessments/
	- GET /api/editor/assessments/<id>/
- Teacher write APIs:
	- /api/manage/assessments/ (CRUD)
	- /api/manage/mcq-questions/ (CRUD)
	- /api/manage/math-questions/ (CRUD)
- Student delivery + submit:
	- GET /api/delivery/assessments/<id>/
	- POST /api/delivery/assessments/<id>/submit/

Delivery payload example:

```json
{
	"id": 1,
	"session_id": 77,
	"title": "Algebra Quiz",
	"description": "Mixed practice",
	"questions": [
		{
			"id": 10,
			"type": "multiple_choice",
			"order": 1,
			"prompt": "2 + 2 = ?",
			"choices": [
				{"key": "A", "text": "3"},
				{"key": "B", "text": "4"}
			]
		},
		{
			"id": 21,
			"type": "math",
			"order": 2,
			"prompt": "Solve: 7 + 5",
			"answer_tolerance": 0.0
		}
	]
}
```

## Run Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend_requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open Django Admin at:

- http://127.0.0.1:8000/admin/

Create an Assessment, add both question types, and mark assessment as published.

Create role groups once (while logged in as superuser via API):

```bash
curl -X POST http://127.0.0.1:8000/api/auth/ensure-roles/ \
	-H "Authorization: Token <SUPERUSER_TOKEN>"
```

Then assign users to `teacher` or `student` groups in Django Admin.

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

- http://127.0.0.1:5173

Login as student in the UI, load an assessment, answer questions, and submit for score.

## Notes

- Math expression evaluator is intentionally restricted to safe arithmetic operators.
- Math expression evaluator is intentionally restricted to safe arithmetic operators.
- Delivery creates a session snapshot so math randomization and answer keys are consistent through submission.
- Editor and write endpoints are restricted to teacher/superuser roles.