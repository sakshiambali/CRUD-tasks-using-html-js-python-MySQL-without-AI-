# User CRUD with FastAPI and MySQL

A beginner-friendly, single-page CRUD app. The page uses HTML, CSS, and JavaScript; FastAPI provides the REST API; MySQL stores users.

## Requirements

- Python 3.10 or newer
- MySQL Server 8 or newer

## 1. Create the database

Run this in MySQL Workbench or the MySQL command line:

```sql
CREATE DATABASE IF NOT EXISTS `crud python`;
```

The app creates a `user` table on startup with the requested `firstname`, `lastname`, `emailID`, and `password` columns, plus an auto-increment `id` for CRUD operations. Email addresses must be unique.

## 2. Configure the connection

Copy `.env.example` to `.env` in the project folder, then enter your MySQL username and password:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud python
```

Keep `.env` private; it is excluded from Git.

## 3. Install and run (Windows PowerShell)

Open PowerShell in the folder containing this README and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

If PowerShell blocks virtual-environment activation, use its interpreter directly:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000/**. The single page lets you add, view, search, edit, and delete users. API docs are at **http://127.0.0.1:8000/docs**.

## API endpoints

Use the listed paths without a trailing slash. The app also accepts trailing-slash variants without redirecting.

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `POST` | `/api/users` | Create a user |
| `GET` | `/api/users/{id}` | Get one user |
| `PATCH` | `/api/users/{id}` | Update supplied fields |
| `DELETE` | `/api/users/{id}` | Delete a user |
| `GET` | `/health` | Check API availability |

Example JSON for creating a user:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailID": "ada@example.com",
  "password": "at-least-8-characters"
}
```

## Simple SQL examples

Run these in MySQL Workbench, selecting the `crud python` database first:

```sql
SELECT * FROM `user`;

INSERT INTO `user` (firstname, lastname, emailID, password)
VALUES ('Ada', 'Lovelace', 'ada@example.com', 'replace-with-a-hash');

UPDATE `user` SET lastname = 'Byron' WHERE id = 1;

DELETE FROM `user` WHERE id = 1;
```

The application hashes passwords before saving them. The insert above is only an example of SQL syntax; never save a plain-text password. API responses do not include passwords.

## Troubleshooting

- **MySQL connection error:** Make sure MySQL is running and `.env` has the correct host, port, username, and password.
- **Unknown database:** Create the database using the SQL statement in step 1. Keep the backticks around `crud python`.
- **Port 8000 is busy:** Run `python -m uvicorn app.main:app --reload --port 8001` and open `http://127.0.0.1:8001/`.
- **A URL returns not found:** Start the server and open `/` for the page. Use the API paths listed above; the page and API are served by the same FastAPI server.
