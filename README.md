# User Management CRUD

A single-page user management application built with HTML, CSS, browser JavaScript, Python, FastAPI, and MySQL. It supports creating, viewing, updating, and deleting user records without a full page reload.

The browser communicates with a FastAPI REST API. FastAPI validates requests and reads or writes records in MySQL. Passwords are stored as salted PBKDF2 hashes and are not included in API responses. This project does not implement login or user authentication.

## Project structure

```text
.
├── main.py                 # FastAPI app, validation, API routes, and database access
├── database.sql            # Creates the database and users table
├── requirements.txt        # Python dependencies
├── README.md
├── interview-questions.md  # Project and Python full-stack interview Q&A
└── static/
    ├── index.html          # User form and records table
    ├── style.css           # Page styles
    └── script.js           # Browser interactions and API requests
```

## Requirements

- Python 3.10 or later
- MySQL Server
- A MySQL account that can create/use the project database

## Installation and setup (Windows PowerShell)

Run the following commands from the project directory (the directory containing `main.py`).

### 1. Create the database

Start MySQL, then open the included `database.sql` in MySQL Workbench and execute it. It creates the `crud python` database and `users` table.

Alternatively, if the MySQL command-line client is installed, run this from PowerShell:

```powershell
cmd /c "mysql -u root -p < database.sql"
```

Enter your MySQL password when prompted.

### 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use `.venv\Scripts\python.exe` instead of `python` in the remaining commands.

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure the MySQL connection

Set the connection values in the same PowerShell window that will run the server. Replace the sample password with your MySQL password:

```powershell
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "your-mysql-password"
$env:MYSQL_DATABASE = "crud python"
```

The application reads these environment variables when opening a database connection. Defaults are `127.0.0.1`, `3306`, `root`, an empty password, and `crud python`. The project does not load a `.env` file.

### 5. Start the application

Make sure MySQL is running, then start FastAPI from the project directory:

```powershell
python -m uvicorn main:app --reload
```

Open:

- Application: <http://127.0.0.1:8000/>
- Interactive API documentation: <http://127.0.0.1:8000/docs>

Keep the terminal open while using the app; press `Ctrl+C` to stop the server. Open the application through FastAPI rather than opening `static/index.html` directly, so the static files and API requests use the correct paths.

## How the application is implemented

### 1. Browser interface

`static/index.html` provides a user form and records table. `static/script.js` listens for form submissions and row actions, sends requests using `fetch()`, then updates the table and status message without navigating away.

The form handler sends `POST` when adding a user and `PUT` when editing one:

```javascript
await request(userId ? `/api/users/${userId}` : "/api/users", {
  method: userId ? "PUT" : "POST",
  body: JSON.stringify(user),
});
```

After a successful write, the script resets the form and reloads the list with `GET /api/users`. Selecting **Edit** fills in the form; a blank password during an update leaves the stored password unchanged.

### 2. Request validation and response models

`main.py` uses Pydantic models to validate incoming data. For example, a new user must have names, a valid-looking email, and a password between 8 and 128 characters:

```python
class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: str = Field(min_length=3, max_length=255,
                         pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)
```

The API uses `UserResponse` for returned user data, so responses contain the ID, first name, last name, and email, but not the password or its hash.

### 3. Database operations

`get_connection()` reads the MySQL settings from the environment. The `database_cursor()` context manager opens a connection and cursor for an operation and closes them afterward.

CRUD handlers execute parameterized SQL with MySQL Connector. For example, creating a user inserts values using `%s` placeholders and commits the transaction:

```python
cursor.execute(
    """
    INSERT INTO users (firstname, lastname, emailid, password)
    VALUES (%s, %s, %s, %s)
    """,
    (firstname, lastname, email, password_hash),
)
connection.commit()
```

The user-provided values are supplied separately from the SQL statement. The database's unique constraint on `emailid` prevents duplicate email addresses.

### 4. Password handling

When creating a user or changing a password, the backend generates a random salt and derives a PBKDF2-HMAC-SHA256 hash:

```python
salt = secrets.token_bytes(16)
password_hash = hashlib.pbkdf2_hmac(
    "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
)
```

The stored value includes the algorithm, iteration count, salt, and derived hash. The original password is never stored or returned.

### 5. Request flow

```text
Browser form/action
        ↓ fetch()
FastAPI route → Pydantic validation
        ↓
Parameterized MySQL query → commit (for writes)
        ↓
JSON response → update table/status in browser
```

## API examples

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/{id}` | Get one user |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{id}` | Update name, email, and optionally password |
| `DELETE` | `/api/users/{id}` | Delete a user |

Use the following examples in PowerShell while the server is running:

### Create a user

```powershell
$newUser = @{
    firstname = "Ada"
    lastname  = "Lovelace"
    emailid   = "ada@example.com"
    password  = "example-password-8"
} | ConvertTo-Json

$created = Invoke-RestMethod `
    -Method Post `
    -Uri "http://127.0.0.1:8000/api/users" `
    -ContentType "application/json" `
    -Body $newUser

$created
```

### List users and get one user

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users"
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users/$($created.id)"
```

### Update a user

Omit `password` to keep the current password, or include a new password to change it:

```powershell
$updatedUser = @{
    firstname = "Ada"
    lastname  = "Byron"
    emailid   = "ada@example.com"
} | ConvertTo-Json

Invoke-RestMethod `
    -Method Put `
    -Uri "http://127.0.0.1:8000/api/users/$($created.id)" `
    -ContentType "application/json" `
    -Body $updatedUser
```

### Delete a user

```powershell
Invoke-RestMethod `
    -Method Delete `
    -Uri "http://127.0.0.1:8000/api/users/$($created.id)"
```

## Common responses and errors

- `200 OK`: a read or update succeeded.
- `201 Created`: a user was created.
- `204 No Content`: a user was deleted.
- `404 Not Found`: the requested user ID does not exist.
- `409 Conflict`: the email address is already in use.
- `422 Unprocessable Entity`: request data failed validation.
- `503 Service Unavailable`: MySQL could not complete the request; check the MySQL service and connection settings.

## Troubleshooting

- **MySQL access denied:** Check `MYSQL_USER` and `MYSQL_PASSWORD`.
- **Unknown database:** Run `database.sql` in MySQL Workbench.
- **Cannot connect to MySQL:** Confirm that the MySQL service is running and verify `MYSQL_HOST` and `MYSQL_PORT`.
- **PowerShell activation is blocked:** Use `.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.venv\Scripts\python.exe -m uvicorn main:app --reload`.
- **Page or static files do not load:** Start Uvicorn from the project directory and open `http://127.0.0.1:8000/`.

## Interview preparation

See [interview-questions.md](./interview-questions.md) for questions and sample answers about this project and commonly asked Python full-stack topics.
