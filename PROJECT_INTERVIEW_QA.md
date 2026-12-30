# Full-Stack Project Interview Questions and Answers

These questions explain this specific FastAPI, HTML, CSS, JavaScript, and MySQL project.

## 1. What does this project do?

It is a full-stack user directory. Users can create, view, search, edit, and delete records. FastAPI provides REST endpoints, MySQL stores records, and the browser uses HTML, CSS, and JavaScript.

## 2. Explain the request flow.

1. JavaScript sends an HTTP request using `fetch`.
2. FastAPI receives the route and calls its matching Python function.
3. Pydantic validates the request body.
4. FastAPI obtains a database connection.
5. The route uses parameterized SQL.
6. MySQL reads or changes data.
7. FastAPI returns a JSON response or HTTP error.
8. JavaScript updates the page.

## 3. Why is FastAPI suitable for this project?

FastAPI is fast, supports Python type hints, validates requests, generates interactive API documentation, and makes JSON API development concise.

## 4. What is Uvicorn?

Uvicorn is an ASGI web server that runs the FastAPI application. ASGI is the asynchronous server interface used by modern Python web frameworks.

Example:

```powershell
python -m uvicorn app.main:app --reload
```

## 5. What is the function of `app.main:app`?

- `app` is the package directory.
- `main` is `app/main.py`.
- `app` is the FastAPI application instance inside `main.py`.

## 6. What is REST?

REST is an architectural style for resources and HTTP operations. In this project, users are the resource and HTTP methods define operations:

- `POST`: create
- `GET`: read
- `PATCH`: update
- `DELETE`: delete

## 7. Why does the project use POST and PATCH instead of only POST?

POST creates a new resource. PATCH updates only the fields supplied by the client. This follows HTTP semantics and avoids overwriting unchanged fields.

Example:

```json
{
  "lastname": "Byron"
}
```

Only `lastname` changes.

## 8. What Pydantic models are used?

The project uses `UserCreate`, `UserUpdate`, and `UserResponse`.

- `UserCreate` validates required fields for creation.
- `UserUpdate` makes fields optional.
- `UserResponse` prevents password values from being returned.

## 9. What happens if a client sends an invalid email?

Pydantic's `EmailStr` validation raises a validation error. FastAPI returns HTTP `422 Unprocessable Entity` with field details.

## 10. What happens if extra JSON fields are sent?

The models have `extra="forbid"`, so unknown fields are rejected. This prevents unexpected or misspelled fields from entering the application silently.

## 11. How does the project create the MySQL table?

The FastAPI lifespan handler creates the table when the server starts:

```python
@asynccontextmanager
async def lifespan(_: FastAPI):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS `user` (
            id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            firstname VARCHAR(100) NOT NULL,
            lastname VARCHAR(100) NOT NULL,
            emailID VARCHAR(254) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL
        )
        """
    )
    connection.commit()
    yield
```

## 12. How are database credentials loaded?

The project loads environment variables with `python-dotenv`:

```python
load_dotenv(PROJECT_ROOT / ".env")
```

The `MYSQL_*` values are read with `os.getenv`. Sensitive credentials should not be placed directly in source code.

## 13. How are database connections managed?

FastAPI's dependency system invokes `database_connection`, creates a connection, gives it to the route, and closes it afterward:

```python
def database_connection():
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()
```

## 14. Why are SQL placeholders used?

Placeholders separate SQL syntax from data:

```python
cursor.execute(
    "SELECT * FROM `user` WHERE id = %s",
    (user_id,),
)
```

This prevents SQL injection. A username or search text should not be inserted directly into a SQL string.

## 15. How is password hashing implemented?

The project creates a random salt and uses PBKDF2-SHA256 for 600,000 iterations:

```python
password_hash = hashlib.pbkdf2_hmac(
    "sha256",
    password.encode("utf-8"),
    salt,
    600_000,
)
```

The salt is stored with the hash. Plain-text passwords are not returned or selected in API responses.

## 16. What are the password security limitations?

PBKDF2 is more secure than plain-text storage or fast hashes such as MD5, but Argon2 or bcrypt is commonly preferred for new applications. This project also lacks login or authentication.

## 17. Why can an update leave the password unchanged?

`password` is optional in `UserUpdate`. The frontend removes it from the JSON body if the edit field is blank:

```javascript
if (!data.password) delete data.password;
```

The backend hashes a password only when a password field is present.

## 18. How does duplicate-email handling work?

MySQL's `emailID` column has `UNIQUE`. If MySQL returns integrity error number `1062`, FastAPI converts it to HTTP `409 Conflict`:

```python
raise HTTPException(
    status_code=409,
    detail="A user with this email already exists.",
)
```

## 19. Why does the project use HTTP `204` for delete?

HTTP `204 No Content` means the operation succeeded but no response body is required:

```python
return Response(status_code=204)
```

The frontend reloads the user list after deletion.

## 20. How does the frontend call the API?

It uses the browser `fetch` API:

```javascript
const response = await fetch("/api/users", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(data)
});
```

## 21. What does `async` mean in JavaScript?

`async` declares that a function may wait for asynchronous work. `await` pauses until a promise resolves, making the code easier to read than nested callbacks.

## 22. How does live search work?

The JavaScript reads the search input and filters the local `users` array by first name, last name, or email:

```javascript
const filteredUsers = users.filter((user) =>
  [user.firstname, user.lastname, user.emailID]
    .some((value) => value.toLowerCase().includes(query))
);
```

## 23. How would you test this project?

Test levels include:

- Pydantic model validation
- FastAPI endpoint tests with an in-memory or test database
- Duplicate-email tests
- Missing and invalid user tests
- Password storage checks
- Browser form tests
- SQL constraint tests

Use FastAPI's `TestClient` or an async HTTP test client and never test against a developer's production database.

## 24. Which HTTP codes does the project use?

- `200`: successful read or update
- `201`: resource created
- `204`: deleted successfully
- `400`: no update field supplied
- `404`: user not found
- `409`: duplicate email
- `422`: request validation failed

## 25. How would you improve this project for production?

Add authentication and authorization, HTTPS, Argon2 or bcrypt, Alembic migrations, CORS configuration, connection pooling, comprehensive tests, structured logging, pagination, environment-specific settings, rate limiting, and deployment automation.

