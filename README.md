# FastAPI + MySQL Full-Stack User CRUD Application

A complete single-page CRUD application built with:

- **Frontend:** HTML5, CSS3, and vanilla JavaScript
- **Backend:** Python, FastAPI, Pydantic
- **Database:** MySQL
- **Server:** Uvicorn
- **Features:** Create, read, update, delete, search, validation, and password hashing

Interview resources:

- [Project interview questions and answers](PROJECT_INTERVIEW_QA.md)
- [Python full-stack interview questions and answers](PYTHON_FULLSTACK_INTERVIEW_QA.md)

## 1. Project overview

The browser sends JSON requests to the FastAPI REST API. FastAPI validates the request with Pydantic models, connects to MySQL, executes parameterized SQL, and returns JSON responses. The frontend updates the page without reloading.

```text
Browser
  |
  | HTML, CSS, JavaScript + Fetch API
  v
FastAPI REST API
  |
  | mysql-connector-python
  v
MySQL database
```

## 2. Project structure

```text
.
|-- .env.example
|-- README.md
|-- PROJECT_INTERVIEW_QA.md
|-- PYTHON_FULLSTACK_INTERVIEW_QA.md
|-- requirements.txt
|-- app/
|   |-- __init__.py
|   |-- main.py
|   `-- static/
|       `-- index.html
`-- .venv/
```

## 3. Prerequisites

Install these before starting:

| Tool | Recommended version | Purpose |
|---|---|---|
| Python | 3.10+ | Runs FastAPI and application code |
| MySQL Server | 8+ | Stores user records |
| pip | Latest | Installs Python packages |
| Windows PowerShell or Terminal | Current | Runs commands |

Check installed versions:

```powershell
py -3 --version
python --version
mysql --version
pip --version
```

## 4. Database setup

Open MySQL Workbench or the MySQL command-line client and run:

```sql
CREATE DATABASE IF NOT EXISTS `crud python`;
USE `crud python`;
```

The database name contains a space, so SQL and environment configuration must use it exactly and keep it quoted or unquoted as shown.

The application creates this table automatically during startup:

```sql
CREATE TABLE IF NOT EXISTS `user` (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailID VARCHAR(254) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
```

## 5. Environment configuration

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your MySQL credentials:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud python
```

Never commit `.env`. `.gitignore` is intended to exclude local secrets and the virtual environment.

## 6. Installation

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You can avoid activation entirely:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## 7. Run and open the application

| Resource | URL |
|---|---|
| Web application | http://127.0.0.1:8000/ |
| Swagger API documentation | http://127.0.0.1:8000/docs |
| ReDoc documentation | http://127.0.0.1:8000/redoc |
| Health check | http://127.0.0.1:8000/health |

Stop the server with `Ctrl+C`.

## 8. API reference

Trailing-slash variants are also accepted.

| Method | Endpoint | Purpose | Success status |
|---|---|---|---|
| `GET` | `/health` | Check server availability | `200` |
| `GET` | `/api/users` | List all users | `200` |
| `POST` | `/api/users` | Create a user | `201` |
| `GET` | `/api/users/{id}` | Get one user | `200` |
| `PATCH` | `/api/users/{id}` | Update selected fields | `200` |
| `DELETE` | `/api/users/{id}` | Delete a user | `204` |

### Create user JSON

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailID": "ada@example.com",
  "password": "AtLeast8Characters"
}
```

Passwords must contain at least 8 characters and no more than 128 characters.

### Example `POST` request

Using PowerShell:

```powershell
$body = @{
  firstname = "Ada"
  lastname = "Lovelace"
  emailID = "ada@example.com"
  password = "AtLeast8Characters"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Using curl:

```bash
curl -X POST "http://127.0.0.1:8000/api/users" \
  -H "Content-Type: application/json" \
  -d '{
    "firstname": "Ada",
    "lastname": "Lovelace",
    "emailID": "ada@example.com",
    "password": "AtLeast8Characters"
  }'
```

Example response:

```json
{
  "id": 1,
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailID": "ada@example.com"
}
```

Passwords are never returned by API responses.

### Example `GET` requests

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/api/users"
Invoke-RestMethod "http://127.0.0.1:8000/api/users/1"
```

### Example `PATCH` request

```powershell
$body = @{
  lastname = "Byron"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users/1" `
  -Method Patch `
  -ContentType "application/json" `
  -Body $body
```

Password updates are optional. If `password` is omitted, the existing hashed password remains unchanged.

### Example `DELETE` request

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users/1" `
  -Method Delete
```

## 9. Backend implementation

### Pydantic validation models

```python
class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailID: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)
```

Pydantic validates types and field constraints before the API route executes. `EmailStr` validates email syntax.

### Dependency-injected database connection

```python
def database_connection() -> Iterator[MySQLConnection]:
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()


@app.get("/api/users")
def list_users(
    connection: MySQLConnection = Depends(database_connection),
):
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, firstname, lastname, emailID FROM `user`"
    )
    return cursor.fetchall()
```

FastAPI's `Depends` closes each database connection after the request finishes.

### Parameterized SQL

Use placeholders instead of string interpolation:

```python
cursor.execute(
    "SELECT id, firstname, lastname, emailID FROM `user` WHERE id = %s",
    (user_id,),
)
```

This prevents user values from being interpreted as SQL code.

### Password hashing

The application uses PBKDF2-SHA256 with a random 16-byte salt and 600,000 iterations.

```python
def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600_000,
    )
    return f"pbkdf2_sha256$600000${salt.hex()}${password_hash.hex()}"
```

The stored format contains the algorithm, iteration count, salt, and password hash.

## 10. Frontend implementation

### Fetch API wrapper

```javascript
async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers }
  });

  if (!response.ok) {
    const result = await response.json().catch(() => ({}));
    throw new Error(result.detail || `Request failed (${response.status})`);
  }

  return response.status === 204 ? null : response.json();
}
```

### Create a user

```javascript
const data = {
  firstname: "Ada",
  lastname: "Lovelace",
  emailID: "ada@example.com",
  password: "AtLeast8Characters"
};

await request("/api/users", {
  method: "POST",
  body: JSON.stringify(data)
});
```

### Update a user

```javascript
await request("/api/users/1", {
  method: "PATCH",
  body: JSON.stringify({ lastname: "Byron" })
});
```

### Delete a user

```javascript
await request("/api/users/1", {
  method: "DELETE"
});
```

### Search users

The frontend filters the already loaded array on the browser:

```javascript
const query = searchInput.value.trim().toLowerCase();
const filteredUsers = users.filter((user) =>
  [user.firstname, user.lastname, user.emailID]
    .some((value) => value.toLowerCase().includes(query))
);
```

## 11. MySQL SQL examples

Select the database before running these examples:

```sql
USE `crud python`;

SELECT id, firstname, lastname, emailID
FROM `user`
ORDER BY id DESC;

UPDATE `user`
SET lastname = 'Byron'
WHERE id = 1;

DELETE FROM `user`
WHERE id = 1;
```

Never insert a plain-text password through manual SQL in a production system. The application normally generates a hash.

## 12. Manual testing checklist

1. Start MySQL.
2. Run the FastAPI server.
3. Open http://127.0.0.1:8000/health.
4. Open the web application.
5. Create a user with a valid email and an 8-character password.
6. Verify the new row appears in the table.
7. Search for the first name, last name, or email.
8. Edit the user's details.
9. Confirm the password can remain unchanged during an edit.
10. Delete the user and confirm the row disappears.
11. Open `/docs` and test all endpoints manually.

## 13. HTTP status behavior

| Status | Meaning |
|---|---|
| `200` | Request succeeded |
| `201` | User was created |
| `204` | User was deleted; no response body |
| `400` | No update fields were supplied |
| `404` | User ID was not found |
| `409` | Email already exists |
| `422` | Pydantic validation failed |

## 14. Troubleshooting

### Module not found

Run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Unknown database

Create it and confirm the `.env` database name:

```sql
CREATE DATABASE IF NOT EXISTS `crud python`;
```

### Access denied for MySQL

Check `.env`:

- Username
- Password
- Host
- Port

Do not commit a real password.

### Port 8000 is busy

Start the server on another port:

```powershell
python -m uvicorn app.main:app --reload --port 8001
```

Open http://127.0.0.1:8001/.

### URL is not found

Open `/` for the frontend and use `/api/users` for CRUD operations.

### Duplicate email

The `emailID` column has a unique constraint. An existing email causes HTTP `409`.

### Virtual environment activation is blocked

Use the virtual environment interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## 15. Security notes

This project is suitable for learning and local development. Before production use, add:

- Authentication and authorization
- HTTPS
- CORS configuration
- A migration tool such as Alembic
- Rate limiting
- A modern password library such as Argon2
- Centralized logging
- Automated tests
- Secure MySQL account permissions
- Environment-specific configuration

