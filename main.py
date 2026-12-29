import hashlib
import logging
import os
import secrets
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import mysql.connector
from fastapi import FastAPI, HTTPException, Path as PathParameter
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.requests import Request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"
PASSWORD_HASH_ITERATIONS = 310_000

app = FastAPI(title="CRUD Users", redirect_slashes=False)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: str = Field(
        min_length=3,
        max_length=255,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: str = Field(
        min_length=3,
        max_length=255,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    firstname: str
    lastname: str
    emailid: str


def get_connection() -> mysql.connector.MySQLConnection:
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "crud python"),
    )


@contextmanager
def database_cursor() -> Iterator[tuple[Any, Any]]:
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            yield connection, cursor
        finally:
            cursor.close()
    finally:
        connection.close()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${salt.hex()}${password_hash.hex()}"


def user_from_row(row: dict[str, Any]) -> UserResponse:
    return UserResponse(
        id=row["id"],
        firstname=row["firstname"],
        lastname=row["lastname"],
        emailid=row["emailid"],
    )


async def database_error_handler(
    request: Request, exc: mysql.connector.Error
) -> JSONResponse:
    logger.error(
        "MySQL request failed: %s",
        exc,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return JSONResponse(
        status_code=503,
        content={"detail": "The database is unavailable. Check the MySQL settings."},
    )


app.add_exception_handler(mysql.connector.Error, database_error_handler)


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/users", response_model=list[UserResponse])
def list_users() -> list[UserResponse]:
    with database_cursor() as (_, cursor):
        cursor.execute(
            "SELECT id, firstname, lastname, emailid FROM users ORDER BY id DESC"
        )
        return [user_from_row(row) for row in cursor.fetchall()]


@app.get("/api/users/{id}", response_model=UserResponse)
def get_user(id: int = PathParameter(gt=0)) -> UserResponse:
    with database_cursor() as (_, cursor):
        cursor.execute(
            "SELECT id, firstname, lastname, emailid FROM users WHERE id = %s",
            (id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return user_from_row(row)


@app.post("/api/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate) -> UserResponse:
    try:
        with database_cursor() as (connection, cursor):
            cursor.execute(
                """
                INSERT INTO users (firstname, lastname, emailid, password)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    user.firstname.strip(),
                    user.lastname.strip(),
                    user.emailid.strip().lower(),
                    hash_password(user.password),
                ),
            )
            connection.commit()
            return UserResponse(
                id=cursor.lastrowid,
                firstname=user.firstname.strip(),
                lastname=user.lastname.strip(),
                emailid=user.emailid.strip().lower(),
            )
    except mysql.connector.IntegrityError as exc:
        raise HTTPException(
            status_code=409, detail="A user with this email address already exists."
        ) from exc


@app.put("/api/users/{id}", response_model=UserResponse)
def update_user(
    user: UserUpdate, id: int = PathParameter(gt=0)
) -> UserResponse:
    password_hash = hash_password(user.password) if user.password else None
    try:
        with database_cursor() as (connection, cursor):
            cursor.execute(
                """
                UPDATE users
                SET firstname = %s,
                    lastname = %s,
                    emailid = %s,
                    password = COALESCE(%s, password)
                WHERE id = %s
                """,
                (
                    user.firstname.strip(),
                    user.lastname.strip(),
                    user.emailid.strip().lower(),
                    password_hash,
                    id,
                ),
            )
            if cursor.rowcount == 0:
                cursor.execute("SELECT id FROM users WHERE id = %s", (id,))
                if cursor.fetchone() is None:
                    raise HTTPException(status_code=404, detail="User not found.")
            connection.commit()
            return UserResponse(
                id=id,
                firstname=user.firstname.strip(),
                lastname=user.lastname.strip(),
                emailid=user.emailid.strip().lower(),
            )
    except mysql.connector.IntegrityError as exc:
        raise HTTPException(
            status_code=409, detail="A user with this email address already exists."
        ) from exc


@app.delete("/api/users/{id}", status_code=204)
def delete_user(id: int = PathParameter(gt=0)) -> None:
    with database_cursor() as (connection, cursor):
        cursor.execute("DELETE FROM users WHERE id = %s", (id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found.")
        connection.commit()
