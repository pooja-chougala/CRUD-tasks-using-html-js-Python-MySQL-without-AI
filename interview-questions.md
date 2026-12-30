# Interview Questions and Answers

Sample answers for discussing this user-management CRUD project and reviewing common Python full-stack topics. Adapt the answers to your own experience; do not describe features as implemented if they are only possible improvements.

## Questions about this project

### 1. What does this project do?

It is a single-page user manager. The browser lets a user create, list, edit, and delete records. JavaScript calls a FastAPI REST API, and the API reads and writes those records in MySQL.

### 2. What technologies are used, and what does each part do?

HTML defines the interface, CSS styles it, and browser JavaScript handles interactions and API calls. Python with FastAPI provides the API and serves the page. MySQL stores the records, and `mysql-connector-python` executes database queries.

### 3. What happens when the page first loads?

FastAPI serves `static/index.html` at `/`. The page loads its CSS and JavaScript from `/static`. The JavaScript then requests `GET /api/users` and renders the returned records in the table.

### 4. How does creating a user work?

The form handler prevents a normal page submission, builds a JSON object, and sends `POST /api/users`. FastAPI validates it with the `UserCreate` Pydantic model, hashes the password, inserts the record with a parameterized query, and commits the transaction. The browser shows a message and reloads the list.

### 5. How does editing work, and what happens if the password is blank?

Clicking **Edit** copies the selected user's ID, name, and email into the form. Submitting sends `PUT /api/users/{id}`. The password is optional on update; when omitted or blank, the SQL update preserves the existing password.

### 6. How are passwords stored?

The backend creates a random salt and uses PBKDF2-HMAC-SHA256 to derive a hash. The encoded value stores the algorithm, iteration count, salt, and hash. The original password is not stored, and API responses exclude the password field.

### 7. Does this project include login or authentication?

No. It hashes passwords submitted for user records, but it does not provide login, sessions, tokens, authorization, or access control. Those features would be needed before exposing user-management operations to untrusted users.

### 8. How does the application avoid SQL injection?

It passes user values separately from SQL text using MySQL Connector's `%s` placeholders. It does not construct SQL by concatenating input strings.

### 9. How are invalid input and duplicate emails handled?

Pydantic validates required fields, lengths, and the email format. Invalid requests receive FastAPI's `422` response. MySQL's unique constraint on `emailid` rejects duplicates, which the API reports as `409 Conflict`.

### 10. Why is there a `UserResponse` model?

It defines the public shape of API responses. The model contains only the ID, first name, last name, and email, which prevents the password hash from being included in user responses.

### 11. Why use parameterized SQL instead of an ORM?

This project uses `mysql-connector-python` directly, so its queries and transaction behavior are explicit and easy to follow for a small CRUD app. An ORM could reduce repeated SQL and provide model relationships and migrations as the application grows, but it is not used here.

### 12. How are database connections and cursors cleaned up?

The `database_cursor()` context manager opens the connection and cursor, yields them to the route, and closes both in `finally` blocks. This cleanup also happens when an operation raises an exception.

### 13. Why does the API use `commit()`?

Creating, updating, and deleting records change database state. `commit()` makes those changes persistent. Read-only queries do not need a commit.

### 14. What happens if MySQL is unavailable?

The MySQL exception handler logs the failure and returns `503 Service Unavailable` with an error message. The browser displays the API error in its status area.

### 15. What would you improve before deploying this project?

I would add authentication and authorization, protect secrets through deployment environment configuration, use HTTPS, add automated unit and integration tests, and configure production hosting and database backups. I would also review validation, logging, rate limits, and database connection management for the expected deployment.

## Python and backend questions

### 16. What is the difference between a list, tuple, set, and dictionary?

A list is an ordered, mutable sequence. A tuple is an ordered, typically immutable sequence. A set stores unique values and is useful for membership checks. A dictionary maps unique keys to values.

### 17. What is a virtual environment and why use one?

A virtual environment isolates a project's installed packages from other Python projects and the global interpreter. This project uses `.venv` so its dependencies can be installed from `requirements.txt` without affecting other projects.

### 18. What is a Python decorator?

A decorator wraps a function to add or change behavior without rewriting the function itself. FastAPI route declarations such as `@app.get("/api/users")` are decorators that register functions as request handlers.

### 19. What is a context manager?

A context manager sets up a resource and ensures cleanup when its block exits, including when an error occurs. The project's `database_cursor()` uses `@contextmanager` to close the cursor and connection reliably.

### 20. What are type hints?

Type hints describe the expected types of parameters, variables, and return values. They improve readability and support editor and static-analysis tools, though Python does not enforce most annotations at runtime by itself.

### 21. What is FastAPI dependency or request validation doing here?

FastAPI uses the Pydantic models in route parameters to parse and validate request bodies. If the body does not meet the model's constraints, FastAPI returns a validation response without running the route's database operation.

### 22. What is the difference between synchronous and asynchronous Python code?

Synchronous code runs an operation and waits for it to finish before continuing. Asynchronous code can yield control while waiting for supported I/O. This project uses regular synchronous route functions and the synchronous MySQL connector; an `async` route alone would not make that database driver non-blocking.

### 23. What is the GIL?

In standard CPython, the Global Interpreter Lock allows only one thread at a time to execute Python bytecode within a process. It can limit CPU-bound multithreaded Python work, while I/O-bound concurrency can still be useful. The GIL does not replace database or application-level concurrency controls.

### 24. How should errors be handled in a backend?

Handle expected errors explicitly, return appropriate HTTP status codes, and log enough context for maintainers without exposing sensitive data to clients. Avoid swallowing unexpected errors or returning success-shaped responses when an operation failed.

## Frontend, API, and database questions

### 25. What is a REST API?

A REST-style API exposes resources through URLs and uses HTTP methods to express operations. Here, `/api/users` represents the user collection and `/api/users/{id}` represents one user; `GET`, `POST`, `PUT`, and `DELETE` list, create, update, and remove records.

### 26. What is the difference between `PUT` and `PATCH`?

`PUT` generally represents replacing or fully updating a resource at a URL, while `PATCH` represents a partial update. This project uses `PUT` for its update operation, where the name and email fields are supplied and the password is optional.

### 27. What do common HTTP status codes mean in this app?

`200` means a read or update succeeded, `201` means a record was created, and `204` means a record was deleted without a response body. `404` means the user ID was not found, `409` means an email conflicts with an existing record, `422` means the request failed validation, and `503` means a database operation could not be completed.

### 28. What is CORS? Does this app need CORS configuration?

CORS is a browser policy that controls whether a page from one origin can call a server at another origin. When this app is opened from FastAPI, the page and API share an origin, so the current setup does not require CORS middleware. If the frontend is hosted on another origin, the backend must configure allowed origins deliberately.

### 29. Why use `async`/`await` in browser JavaScript?

Network requests take time. `await` lets the code wait for a `fetch()` response without blocking the browser's main thread, and `try`/`catch` can handle failures in a readable way.

### 30. How does the frontend reduce the risk of HTML injection when rendering records?

The script creates DOM elements and assigns user-provided text with `textContent` rather than inserting it as HTML. That treats the values as text instead of parsing them as markup.

### 31. What is a database index, and where is one used here?

An index helps the database find rows without scanning the entire table, though it consumes storage and can add write overhead. The unique constraint on `emailid` also creates an index in MySQL, supporting uniqueness checks and lookups on that column.

### 32. What is a database transaction?

A transaction groups database operations into a unit that can be committed or rolled back. This project commits successful create, update, and delete operations so changes persist.

### 33. How would you test this application?

I would test the API routes for successful CRUD operations and edge cases such as invalid input, duplicate emails, missing IDs, and database failures. Unit tests can isolate validation and helper behavior; integration tests can use a dedicated test database. The interactive `/docs` page and the PowerShell examples in the README are useful for manual checks.

### 34. How would you deploy the frontend and backend on different origins?

I would configure the frontend to use the deployed API URL and configure FastAPI's CORS middleware to allow only the frontend's trusted origin(s). I would use HTTPS, keep database credentials in the hosting environment, provision the schema, and run the API with a production server configuration rather than development reload mode.

### 35. What is the difference between authentication and authorization?

Authentication establishes who a requester is. Authorization determines what that authenticated requester is allowed to do. This project implements neither; adding a password column alone does not provide either behavior.
