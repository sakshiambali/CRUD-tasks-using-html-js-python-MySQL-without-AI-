import hashlib
import os
import secrets
from collections.abc import Iterator
from contextlib import asynccontextmanager
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from mysql.connector import MySQLConnection
from mysql.connector.errors import IntegrityError
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

INDEX_FILE = Path(__file__).resolve().parent / "static" / "index.html"
PASSWORD_ITERATIONS = 600_000


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailID: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("firstname", "lastname")
    @classmethod
    def trim_names(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank.")
        return value


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    firstname: str | None = Field(default=None, min_length=1, max_length=100)
    lastname: str | None = Field(default=None, min_length=1, max_length=100)
    emailID: EmailStr | None = Field(default=None, max_length=254)
    password: str | None = Field(default=None, min_length=8, max_length=128)

    @field_validator("firstname", "lastname")
    @classmethod
    def trim_names(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank.")
        return value


class UserResponse(BaseModel):
    id: int
    firstname: str
    lastname: str
    emailID: str


def get_connection() -> MySQLConnection:
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "crud python"),
    )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${password_hash.hex()}"


@asynccontextmanager
async def lifespan(_: FastAPI):
    connection = get_connection()
    cursor = connection.cursor()
    try:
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
    finally:
        cursor.close()
        connection.close()
    yield


app = FastAPI(title="User CRUD API", lifespan=lifespan, redirect_slashes=False)


def database_connection() -> Iterator[MySQLConnection]:
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()


Connection = Iterator[MySQLConnection]


def public_user(row: dict) -> UserResponse:
    return UserResponse(
        id=row["id"],
        firstname=row["firstname"],
        lastname=row["lastname"],
        emailID=row["emailID"],
    )


@app.get("/", include_in_schema=False)
@app.get("/index.html", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(INDEX_FILE)


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)


@app.get("/health")
@app.get("/health/", include_in_schema=False)
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/users", response_model=list[UserResponse])
@app.get("/api/users/", response_model=list[UserResponse], include_in_schema=False)
def list_users(
    connection: Connection = Depends(database_connection),
) -> list[UserResponse]:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, firstname, lastname, emailID FROM `user` ORDER BY id DESC"
        )
        return [public_user(row) for row in cursor.fetchall()]
    finally:
        cursor.close()


@app.post("/api/users", response_model=UserResponse, status_code=201)
@app.post(
    "/api/users/", response_model=UserResponse, status_code=201, include_in_schema=False
)
def create_user(
    user: UserCreate, connection: Connection = Depends(database_connection)
) -> UserResponse:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            INSERT INTO `user` (firstname, lastname, emailID, password)
            VALUES (%s, %s, %s, %s)
            """,
            (
                user.firstname,
                user.lastname,
                str(user.emailID),
                hash_password(user.password),
            ),
        )
        connection.commit()
        cursor.execute(
            "SELECT id, firstname, lastname, emailID FROM `user` WHERE id = %s",
            (cursor.lastrowid,),
        )
        return public_user(cursor.fetchone())
    except IntegrityError as error:
        connection.rollback()
        if error.errno == 1062:
            raise HTTPException(
                status_code=409, detail="A user with this email already exists."
            ) from error
        raise
    finally:
        cursor.close()


@app.get("/api/users/{user_id}", response_model=UserResponse)
@app.get(
    "/api/users/{user_id}/",
    response_model=UserResponse,
    include_in_schema=False,
)
def get_user(
    user_id: int, connection: Connection = Depends(database_connection)
) -> UserResponse:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, firstname, lastname, emailID FROM `user` WHERE id = %s",
            (user_id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return public_user(row)
    finally:
        cursor.close()


@app.patch("/api/users/{user_id}", response_model=UserResponse)
@app.patch(
    "/api/users/{user_id}/",
    response_model=UserResponse,
    include_in_schema=False,
)
def update_user(
    user_id: int,
    user: UserUpdate,
    connection: Connection = Depends(database_connection),
) -> UserResponse:
    fields = user.model_dump(exclude_unset=True, exclude_none=True)
    if not fields:
        raise HTTPException(status_code=400, detail="Provide at least one field.")

    if "emailID" in fields:
        fields["emailID"] = str(fields["emailID"])
    if "password" in fields:
        fields["password"] = hash_password(fields["password"])

    cursor = connection.cursor(dictionary=True)
    try:
        assignments = ", ".join(f"`{name}` = %s" for name in fields)
        cursor.execute(
            f"UPDATE `user` SET {assignments} WHERE id = %s",
            (*fields.values(), user_id),
        )
        if cursor.rowcount == 0:
            cursor.execute("SELECT id FROM `user` WHERE id = %s", (user_id,))
            if cursor.fetchone() is None:
                raise HTTPException(status_code=404, detail="User not found.")

        connection.commit()
        cursor.execute(
            "SELECT id, firstname, lastname, emailID FROM `user` WHERE id = %s",
            (user_id,),
        )
        return public_user(cursor.fetchone())
    except IntegrityError as error:
        connection.rollback()
        if error.errno == 1062:
            raise HTTPException(
                status_code=409, detail="A user with this email already exists."
            ) from error
        raise
    finally:
        cursor.close()


@app.delete("/api/users/{user_id}", status_code=204)
@app.delete("/api/users/{user_id}/", status_code=204, include_in_schema=False)
def delete_user(
    user_id: int, connection: Connection = Depends(database_connection)
) -> Response:
    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM `user` WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found.")
        connection.commit()
        return Response(status_code=204)
    finally:
        cursor.close()
