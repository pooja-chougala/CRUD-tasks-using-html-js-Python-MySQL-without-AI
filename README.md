# User Management CRUD

A beginner-friendly, single-page user manager. It uses HTML, CSS, and JavaScript in the browser, a small FastAPI REST API in Python, and MySQL for storage. Add, list, edit, and delete users without leaving or reloading the page. Passwords are stored as salted PBKDF2 hashes; neither passwords nor hashes are returned by the API or shown in the table.

## Technologies

- HTML, CSS, and browser JavaScript (`fetch`)
- Python 3.10+
- FastAPI and Uvicorn
- MySQL with `mysql-connector-python`

## Project structure

```text
CRUD-PROJECT/
├── main.py
├── database.sql
├── requirements.txt
├── README.md
└── static/
    ├── index.html
    ├── style.css
    └── script.js
```

## 1. Install and start MySQL

Install MySQL Server and make sure its service is running. You will need a MySQL username and password with permission to create/use the `crud python` database.

## 2. Create the database and table

Run the included `database.sql` in MySQL Workbench, or from a terminal:

```powershell
mysql -u root -p < database.sql
```

Enter the MySQL password when prompted. The SQL creates the `crud python` database and `users` table:

```sql
CREATE DATABASE IF NOT EXISTS `crud python`;
USE `crud python`;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100),
    lastname VARCHAR(100),
    emailid VARCHAR(255) UNIQUE,
    password VARCHAR(255)
);
```

`id` is the record key and `emailid` must be unique. The `password` column contains a salted password hash, not the original password.

## 3. Create and activate a Python environment

Open PowerShell in the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents environment activation, run commands using `.venv\Scripts\python.exe` directly instead.

## 4. Install packages

```powershell
python -m pip install -r requirements.txt
```

## 5. Configure the MySQL connection

Set these variables in the same PowerShell window that will run the app. Change the username/password to match your MySQL account:

```powershell
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "your-mysql-password"
$env:MYSQL_DATABASE = "crud python"
```

The app uses those environment variables. Defaults are `127.0.0.1`, port `3306`, user `root`, an empty password, and database `crud python`.

## 6. Start FastAPI

From the project folder, with MySQL running and the environment activated:

```powershell
python -m uvicorn main:app --reload
```

Open the application at **http://127.0.0.1:8000/**. The API's interactive documentation is at **http://127.0.0.1:8000/docs**. Do not open `static/index.html` directly or use a Live Server extension; the page's styles, scripts, and API calls are served by FastAPI.

## Run from Git Bash

Open Git Bash in the project folder (the folder containing `main.py`), then run these commands. Change the MySQL password to your own:

```bash
py -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt

export MYSQL_HOST="127.0.0.1"
export MYSQL_PORT="3306"
export MYSQL_USER="root"
export MYSQL_PASSWORD="your-mysql-password"
export MYSQL_DATABASE="crud python"

python -m uvicorn main:app --reload
```

If the database and table are not set up yet, create them first in Git Bash:

```bash
mysql -u root -p < database.sql
```

Keep the Git Bash window open while running the app; the MySQL environment variables are set only in that window. Visit **http://127.0.0.1:8000/**. Press `Ctrl+C` in Git Bash to stop the server.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/users` | Create a user |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/{id}` | Read one user |
| `PUT` | `/api/users/{id}` | Update name, email, and optionally password |
| `DELETE` | `/api/users/{id}` | Delete one user |

Example create request:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailid": "ada@example.com",
  "password": "at-least-8-characters"
}
```

## Using the single-page interface

1. Fill in the form and choose **Add user**. The user is saved and the table refreshes.
2. Choose **Edit** beside a row to load its name and email into the form. Enter a new password only if it should change; leaving it blank keeps the current password.
3. Choose **Save changes** to update the selected record, or **Cancel editing** to leave edit mode.
4. Choose **Delete** and confirm to remove a record.
5. Choose the refresh button above the table to reload the displayed records.

The browser sends API requests with `fetch`; these actions don't navigate away from the page. The home route serves `static/index.html`; assets are loaded from `/static/style.css` and `/static/script.js`.

## Common errors

- **MySQL access denied:** Check `MYSQL_USER` and `MYSQL_PASSWORD`; verify that the account is allowed to connect from this computer.
- **Unknown database `crud python`:** Run `database.sql` in MySQL Workbench or with `mysql -u root -p < database.sql`.
- **Can't connect to MySQL:** Start the MySQL service and check `MYSQL_HOST` and `MYSQL_PORT`.
- **Duplicate email (`409`):** Each user must have a different email address.
- **User not found (`404`):** Refresh the list; the record may already have been deleted.
- **Validation error (`422`):** Check that required values are present, the email is valid, and the password has at least 8 characters when creating or changing it.
- **Page or static asset not found:** Start Uvicorn from the project folder with `python -m uvicorn main:app --reload`; check that the `static` directory and its three files exist.
- **PowerShell activation is blocked:** Use `.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.venv\Scripts\python.exe -m uvicorn main:app --reload` instead of activating the environment.
