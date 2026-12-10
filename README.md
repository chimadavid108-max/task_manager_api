Task Manager API

A multi-user task management REST API built with Python, FastAPI, SQLAlchemy and SQLite. Users can register, sign in with a JWT bearer token, and manage their own tasks. Each user's task data is isolated from other accounts.

Features

Authentication and account security

- Register an account with an email address and password.
- Log in and receive a signed JWT access token.
- Retrieve the authenticated user's account details.
- Passwords are hashed with bcrypt; plaintext passwords are never stored.
- Access tokens use HS256 and expire after 15 minutes.
- Failed login attempts are rate-limited: five failed attempts per email within a rolling 60-second window.

Task management

- Create, retrieve, partially update ("PATCH") and delete tasks.
- Mark tasks as completed and reopen them.
- Keep task ownership private: users can access only their own tasks.
- Automatically manage "completed_at" when task status changes.

Task organization and productivity

- Filter by status and priority.
- Search task titles and descriptions.
- Sort by creation date, due date or priority, ascending or descending.
- Paginate with "limit" and "offset".
- View overdue tasks and task statistics, including completion rate.

Validation and error handling

- Trim text fields and validate supported status and priority values.
- Enforce title and description length limits.
- Reject past due dates on create and update.
- Return consistent error bodies in the form "{"detail": "..."}".

Technology stack

Technology| Purpose
Python| Application language
FastAPI| REST API framework
Pydantic| Request validation and response schemas
SQLAlchemy| ORM and database access
SQLite| Default database
bcrypt| Password hashing
PyJWT| JWT creation and verification
python-dotenv| Load environment variables
Uvicorn| ASGI server
Pytest, HTTPX, pytest-cov| Automated tests and coverage
Black, Flake8| Formatting and linting

Project structure

task_manager_api/
├── routers/
│   ├── __init__.py
│   ├── authentication.py
│   └── tasks.py
├── tests/
│   ├── test_create.py
│   ├── test_delete.py
│   ├── test_ownership.py
│   ├── test_read.py
│   ├── test_security.py
│   ├── test_tokens.py
│   └── test_update.py
├── account.py
├── config.py
├── crud.py
├── database.py
├── exceptions.py
├── handlers.py
├── main.py
├── models.py
├── rate_limit.py
├── schemas.py
├── security.py
├── tokens.py
├── requirements.txt
├── pytest.ini
├── .flake8
├── .gitignore
└── README.md

Architecture

File| Responsibility
"main.py"| Creates the FastAPI app, database tables, routers and exception handlers
"config.py"| Loads application and database configuration
"database.py"| Configures the SQLAlchemy engine, sessions and database dependency
"models.py"| Defines the "User" and "Task" database models
"schemas.py"| Defines Pydantic request/response schemas and validation
"account.py"| Implements registration, login and current-account lookup
"security.py"| Hashes and verifies passwords with bcrypt
"tokens.py"| Creates and validates JWT access tokens
"rate_limit.py"| Tracks failed login attempts in memory
"crud.py"| Implements task database operations and statistics
"routers/authentication.py"| Registration, login and current-user endpoints
"routers/tasks.py"| Authenticated task endpoints
"exceptions.py"| Defines application-specific exceptions
"handlers.py"| Converts exceptions into HTTP error responses
"tests/"| Automated tests for task operations, authentication, security and ownership

Getting started

1. Clone the repository

git clone https://github.com/chimadavid108-max/task_manager_api
cd task_manager_api

2. Create and activate a virtual environment

python -m venv .venv

Linux/macOS:

source .venv/bin/activate

Windows:

.venv\Scripts\activate

3. Install dependencies

python -m pip install --upgrade pip
pip install -r requirements.txt

4. Configure environment variables

Create a ".env" file in the project root. "SECRET_KEY" is required: the application will not start if it is missing or shorter than 32 characters.

Generate a suitable key with Python:

python -c "import secrets; print(secrets.token_urlsafe(48))"

Add the generated value to ".env":

SECRET_KEY=replace_with_your_generated_secret_key
DB_PATH=task.db
LIST_LIMIT=10
LIST_OFFSET=0

Keep ".env" private and do not commit it to version control. The default database is "task.db" in the project directory. "DATABASE_URL", if supplied, overrides "DB_PATH".

5. Start the API

uvicorn main:app --reload

The local API will be available at "http://127.0.0.1:8000".

Interactive documentation

Once the server is running:

Resource| URL
Swagger UI| http://127.0.0.1:8000/docs
ReDoc| http://127.0.0.1:8000/redoc
Health check| http://127.0.0.1:8000/health

Use Swagger UI's Authorize control to provide a bearer token when testing protected endpoints.

Authentication

All "/tasks" endpoints require a valid access token. Registration and login are public.

Register

POST /auth/register
Content-Type: application/json

{
  "email": "dave@example.com",
  "password": "a-strong-password"
}

Returns "201 Created" with the account's "id" and "email". The password and password hash are not returned.

Log in

POST /auth/login
Content-Type: application/json

{
  "email": "dave@example.com",
  "password": "a-strong-password"
}

A successful login returns:

{
  "access_token": "<jwt>",
  "token_type": "bearer"
}

Send the token with every protected task request:

Authorization: Bearer <jwt>

The token expires after 15 minutes. Log in again to obtain another token.

Get the current account

GET /auth/me
Authorization: Bearer <jwt>

Returns the authenticated user's "id" and "email".

Authentication endpoints

Method| Endpoint| Description| Common responses
POST| "/auth/register"| Create an account| 201, 409, 422
POST| "/auth/login"| Authenticate and receive a token| 200, 401, 422, 429
GET| "/auth/me"| Get the current account| 200, 401

Task endpoints

Every endpoint in this section requires "Authorization: Bearer <jwt>". A user can view, modify or delete only tasks belonging to their own account. A task owned by another user is treated as not found.

Method| Endpoint| Description| Common responses
POST| "/tasks"| Create a task| 201, 401, 422
GET| "/tasks"| List tasks (filter, search, sort, paginate)| 200, 401, 422
GET| "/tasks/overdue"| List overdue tasks| 200, 401, 422
GET| "/tasks/stats"| Get task statistics| 200, 401
GET| "/tasks/{task_id}"| Get one task| 200, 401, 404, 422
PATCH| "/tasks/{task_id}"| Update selected fields| 200, 400, 401, 404, 422
DELETE| "/tasks/{task_id}"| Delete a task| 204, 401, 404
POST| "/tasks/{task_id}/complete"| Mark a task as done| 200, 401, 404
POST| "/tasks/{task_id}/reopen"| Set a task back to "todo"| 200, 401, 404
GET| "/health"| Health check| 200

Create a task

POST /tasks
Authorization: Bearer <jwt>
Content-Type: application/json

{
  "title": "Learn FastAPI",
  "description": "Build a task management API",
  "priority": "high",
  "due_date": "2027-01-15"
}

The "status" defaults to "todo" and "priority" defaults to "medium" when omitted.

List, filter and sort tasks

"GET /tasks" supports these query parameters:

Parameter| Description| Default
"q"| Search title and description| none
"status"| "todo", "in_progress" or "done"| none
"priority"| "low", "medium" or "high"| none
"sort_by"| "created_at", "due_date" or "priority"| "created_at"
"order"| "asc" or "desc"| "desc"
"limit"| Results per page (1–100)| 10
"offset"| Number of results to skip| 0

Examples:

GET /tasks?status=todo
GET /tasks?q=fastapi
GET /tasks?sort_by=priority&order=desc
GET /tasks?limit=20&offset=10
GET /tasks?q=project&status=todo&priority=high&sort_by=due_date&order=asc

Update, complete, reopen and delete

"PATCH" changes only the fields included in the request. At least one field must be supplied.

PATCH /tasks/1
Authorization: Bearer <jwt>
Content-Type: application/json

{
  "title": "Finish the FastAPI project",
  "status": "in_progress"
}

Use these endpoints to change task state:

POST /tasks/1/complete
POST /tasks/1/reopen

Delete a task with "DELETE /tasks/1".

Overdue tasks

"GET /tasks/overdue" returns unfinished tasks whose due dates are earlier than the server's current local date, with the most overdue tasks first. Tasks without a due date and tasks with status "done" are excluded.

Statistics

"GET /tasks/stats" returns counts for the authenticated user's tasks:

{
  "total": 14,
  "by_status": {
    "todo": 8,
    "in_progress": 1,
    "done": 5
  },
  "by_priority": {
    "low": 5,
    "medium": 4,
    "high": 5
  },
  "overdue": 3,
  "completion_rate": 0.36
}

Every status and priority key is included, even when its count is zero. "completion_rate" is the completed-task count divided by the total, rounded to two decimal places; it is "0.0" when there are no tasks.

Task fields and business rules

Field| Type| Description
"id"| integer| Unique task identifier
"title"| string| Required; 1–100 characters
"description"| string or null| Optional; up to 1,000 characters
"status"| string| "todo", "in_progress" or "done"
"priority"| string| "low", "medium" or "high"
"due_date"| date or null| Deadline in "YYYY-MM-DD" format
"created_at"| datetime| Creation timestamp
"updated_at"| datetime| Last-update timestamp
"completed_at"| datetime or null| Completion timestamp

Additional rules:

- Task titles do not need to be unique.
- "completed_at" is set when a task enters "done" and cleared when it moves out of "done". Completing an already completed task preserves its original completion time.
- Clients cannot set "completed_at" directly.
- A due date cannot be in the past when creating or updating a task.
- In "PATCH", "title", "status" and "priority" cannot be "null". "description" and "due_date" can be set to "null" to clear them.
- Priority ordering is "low < medium < high".
- Tasks without a due date sort last when sorting by "due_date". Ties are broken by newest task ID.

Configuration

Variable| Description| Default
"SECRET_KEY"| Secret used to sign and verify JWTs; must be at least 32 characters| Required
"DATABASE_URL"| Full SQLAlchemy database URL; overrides "DB_PATH"| unset
"DB_PATH"| SQLite database filename, resolved inside the project directory| "task.db"
"LIST_LIMIT"| Default page size| "10"
"LIST_OFFSET"| Default pagination offset| "0"

The access-token lifetime is currently configured as 15 minutes in "config.py". Failed login attempts are tracked in process memory and limited to five attempts per email within 60 seconds.

Running tests

Set "SECRET_KEY" in ".env" before running the tests, because the application imports the token configuration during startup.

pytest
pytest -v
pytest tests/test_security.py -v
pytest tests/test_ownership.py -v

# Coverage for core application modules
pytest --cov=crud --cov=schemas --cov=routers --cov-report=term-missing

The test fixtures use an isolated in-memory SQLite database, so the normal "task.db" file is not used by the test database. The tests cover task CRUD, validation, authentication, password hashing, JWT behavior, login rate limiting and user-level task ownership.

Code quality

black .
black --check .
flake8 .

Security notes and current limitations

- Passwords are hashed with bcrypt. Passwords longer than bcrypt's 72-byte input limit are rejected.
- JWT signing depends on the private "SECRET_KEY". Use a unique, strong key and never commit it.
- Login rate limiting is stored in process memory. It resets when the process restarts and is not shared across multiple server workers.
- The API uses bearer tokens with a 15-minute lifetime; there is no refresh-token endpoint or logout/revocation mechanism.
- Timestamps are generated in UTC, but the current datetime serialization does not include an explicit timezone suffix.
- Due-date validation and overdue checks use the server's local date.
- In search queries, "%" and "_" act as SQL wildcard characters.
- SQLite case-insensitive search is reliable for ASCII text only.
- Database tables are created at application startup. There are no schema migrations yet.

Possible future improvements

- Refresh tokens and token revocation.
- Persistent, shared rate limiting for multi-worker deployments.
- Database migrations with Alembic.
- Docker and deployment configuration.
- Recurring tasks and reminders.

Author

Built as a Python backend project to practice API design, authentication, database modeling, validation, testing and secure user-data separation.
