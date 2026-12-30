# Python Full-Stack Interview Questions and Answers

## 1. What is Python?

Python is an interpreted, dynamically typed, high-level programming language. It supports procedural, object-oriented, functional, and asynchronous programming styles.

## 2. What is a virtual environment?

A virtual environment creates an isolated Python package directory. It prevents project dependencies from conflicting:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 3. What is pip?

pip is Python's package installer. It installs packages listed in `requirements.txt` or named directly on the command line.

```powershell
python -m pip install fastapi
python -m pip freeze
```

## 4. What is the difference between list and tuple?

A list is mutable, while a tuple is immutable:

```python
items = ["one", "two"]  # mutable
coordinates = (10, 20)  # immutable
items.append("three")
```

## 5. What is a dictionary?

A dictionary stores key-value pairs:

```python
user = {
    "id": 1,
    "firstname": "Ada",
    "emailID": "ada@example.com",
}
print(user["firstname"])
```

## 6. What are `*args` and `**kwargs`?

`*args` collects positional arguments, and `**kwargs` collects named arguments:

```python
def example(*args, **kwargs):
    print(args)
    print(kwargs)

example(1, 2, name="Ada")
```

## 7. What are list comprehensions?

A list comprehension creates a list in a readable expression:

```python
squares = [number * number for number in range(1, 6)]
# [1, 4, 9, 16, 25]
```

## 8. What is the difference between `==` and `is`?

`==` compares values. `is` compares object identity:

```python
a = [1, 2]
b = [1, 2]
print(a == b)  # True
print(a is b)  # False
```

## 9. What are generators?

A generator produces values lazily and is useful for large or streaming data:

```python
def numbers():
    for number in range(5):
        yield number

for number in numbers():
    print(number)
```

## 10. What are decorators?

A decorator wraps another function and extends its behavior:

```python
from functools import wraps

def log_call(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print("Calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper

@log_call
def greeting(name):
    return f"Hello, {name}"
```

## 11. What is the GIL?

The Global Interpreter Lock permits only one Python thread to execute Python bytecode at a time. Threaded I/O can still overlap, while CPU-heavy parallelism often uses processes or other runtimes.

## 12. What is the difference between a process and a thread?

A process has isolated memory and can run in parallel. A thread shares a process's memory and is lighter but is affected by thread coordination and GIL behavior.

## 13. What is `async` and `await`?

`async` defines an asynchronous function. `await` waits for an asynchronous operation without blocking the whole event loop:

```python
import asyncio

async def main():
    await asyncio.sleep(1)
    print("Done")

asyncio.run(main())
```

## 14. What is ASGI?

ASGI is an asynchronous Python web interface. FastAPI and Uvicorn use ASGI features for HTTP and asynchronous request handling.

## 15. What is WSGI?

WSGI is a synchronous Python web interface. Flask and Django traditionally support WSGI, although modern Django and many Flask deployments can also support ASGI.

## 16. What is FastAPI?

FastAPI is a modern Python web framework for building APIs. It uses type hints for validation and documentation and is built on ASGI.

Example:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}
```

## 17. What is Pydantic?

Pydantic is a data validation and serialization library. FastAPI uses Pydantic models for request bodies and responses:

```python
from pydantic import BaseModel, EmailStr

class User(BaseModel):
    firstname: str
    emailID: EmailStr
```

## 18. What is dependency injection?

Dependency injection provides an object a function needs from outside it. In FastAPI, database connections and authentication can be dependencies:

```python
def get_database():
    connection = create_connection()
    try:
        yield connection
    finally:
        connection.close()

@app.get("/users")
def users(connection=Depends(get_database)):
    return connection
```

## 19. What is an HTTP status code?

It is a three-digit response code describing outcome:

- `200`: success
- `201`: resource created
- `400`: bad request
- `404`: resource not found
- `422`: validation failure
- `500`: server error

## 20. What is SQL injection?

SQL injection occurs when untrusted input changes SQL structure. Prevent it by using database placeholders and a database library:

```python
cursor.execute(
    "SELECT * FROM `user` WHERE id = %s",
    (user_id,),
)
```

## 21. What is ACID?

ACID describes database transaction guarantees:

- **Atomicity:** all operations complete or none complete.
- **Consistency:** valid rules remain satisfied.
- **Isolation:** concurrent transactions do not cause incorrect results.
- **Durability:** committed changes survive failures.

## 22. What is primary key?

A primary key uniquely identifies a row. In this project, `id` is an auto-incrementing integer primary key.

## 23. What is a foreign key?

A foreign key links one table to a primary or unique key in another table. It helps enforce relationships and referential integrity.

## 24. What is the difference between `SELECT`, `INSERT`, `UPDATE`, and `DELETE`?

```sql
SELECT * FROM `user`;
INSERT INTO `user` (firstname, lastname) VALUES ('Ada', 'Lovelace');
UPDATE `user` SET lastname = 'Byron' WHERE id = 1;
DELETE FROM `user` WHERE id = 1;
```

They read, create, modify, and remove rows.

## 25. What is an index?

An index creates a data structure that makes searches and filtering faster. It can improve reads but adds storage and write cost.

## 26. What is CORS?

CORS controls whether a browser page on one origin may call a server on another origin. Configure trusted origins when frontend and API use separate domains or ports.

## 27. What is an ORM?

An object-relational mapper maps Python classes to database tables and objects to rows. SQLAlchemy is a common Python ORM. This project uses SQL directly through `mysql-connector-python`.

## 28. What is the difference between SQLAlchemy and raw SQL?

Raw SQL is explicit and simple for focused operations. SQLAlchemy provides reusable models, portable query expressions, and migrations can integrate with Alembic. Raw SQL may be easier to inspect but requires careful parameterization and query maintenance.

## 29. What is authentication?

Authentication verifies identity. For example, a user supplies credentials and receives a session or access token.

## 30. What is authorization?

Authorization determines what an authenticated identity is allowed to do. A normal user may edit only their profile, while an administrator may manage all users.

## 31. What is hashing versus encryption?

Hashing is one-way and is used for passwords. Encryption is designed to protect reversible data and requires a key. Password verification should use a password-specific hash and salt, not reversible encryption.

## 32. What is environment configuration?

Environment variables keep deployment-specific values outside source code:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=crud python
```

Use secrets from a secure secret manager in production.

## 33. What is unit testing?

A unit test verifies a small, isolated unit such as a Pydantic model or helper function:

```python
def test_name_validation():
    user = UserCreate(
        firstname="Ada",
        lastname="Lovelace",
        emailID="ada@example.com",
        password="AtLeast8Characters",
    )
    assert user.firstname == "Ada"
```

## 34. What is integration testing?

Integration testing verifies that components work together, such as FastAPI and MySQL. Use a test database and cleanup fixtures.

## 35. What is the difference between PUT and PATCH?

PUT normally replaces a complete resource, while PATCH applies partial modifications. This project uses PATCH for partial updates.

## 36. What is JSON?

JSON is a text format for structured data:

```json
{
  "id": 1,
  "firstname": "Ada",
  "active": true
}
```

## 37. What is the Fetch API?

The Fetch API sends network requests from JavaScript:

```javascript
const response = await fetch("/api/users");
const users = await response.json();
```

## 38. What is DOM manipulation?

The DOM is the browser's object representation of HTML. JavaScript can change elements, create rows, handle events, and update text:

```javascript
document.querySelector("#saveButton").textContent = "Save changes";
```

## 39. What is a primary key versus unique constraint?

A primary key uniquely identifies each row and cannot be null. A unique constraint prevents duplicate values in a column but can differ from the primary key. This project uses `id` as primary key and `emailID` as unique.

## 40. How would you scale this application?

Use separate application and database servers, connection pooling, indexes, pagination, caching, stateless API instances, load balancing, background jobs, database replicas or sharding when justified, monitoring, and container or cloud deployment.
