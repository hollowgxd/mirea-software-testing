"""Локальное учебное API, не сервис для публикации. Вариант 1."""
from collections.abc import Callable
from typing import Annotated, Literal
from secrets import token_urlsafe
import os

from fastapi import FastAPI, HTTPException, Depends, Query, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sqlalchemy import create_engine, select, update, func, CheckConstraint
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (CheckConstraint("price > 0"),
                      CheckConstraint("copies BETWEEN 0 AND 50"),
                      {"sqlite_autoincrement": True})
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    price: Mapped[float]
    copies: Mapped[int]

    def data(self):
        return {"id": self.id, "name": self.name, "price": self.price, "copies": self.copies}


def new_db():
    engine = create_engine("sqlite://", poolclass=StaticPool,
                           connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    return engine


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, strict=True)


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Price = Annotated[float, Field(gt=0)]
Copies = Annotated[int, Field(ge=0, le=50)]


class Replace(Input):
    name: Name
    price: Price
    copies: Copies


class Create(Replace):
    copies: Copies = 0


class Patch(Input):
    name: Name | None = None
    price: Price | None = None
    copies: Copies | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(getattr(self, k) is None for k in self.model_fields_set):
            raise ValueError("Укажите хотя бы одно непустое поле")
        return self


class Change(Input):
    delta: Annotated[int, Field(ge=-9223372036854775807, le=9223372036854775807)]


class Login(Input):
    username: Name
    password: str = Field(min_length=1)


engine = new_db()
app = FastAPI(title="Books · учебный пример")
sessions = {}
bearer = HTTPBearer(auto_error=False)


def get_db():
    with Session(engine) as db:
        yield db


def role(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    result = sessions.get(creds.credentials) if creds else None
    if not result:
        raise HTTPException(401, "Нужен вход")
    return result


def admin(user=Depends(role)):
    if user != 'admin':
        raise HTTPException(403, "Только администратор")


def external_rate(currency: str) -> float:
    """Адаптер к сервису, возвращающему JSON с ключом rate. Без URL недоступен."""
    import httpx
    url = os.getenv("BOOK_RATES_URL")
    if not url:
        raise RuntimeError("Адрес сервиса не настроен")
    try:
        res = httpx.get(url, params={"currency": currency}, timeout=2.0)
        res.raise_for_status()
        value = float(res.json()["rate"])
        if not 0 < value < float("inf"):
            raise ValueError("Курс вне диапазона")
        return value
    except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("Ошибка курса") from exc


def rates():
    return external_rate


def record(db, key):
    book = db.get(Book, key)
    if book is None:
        raise HTTPException(404, "Книга не найдена")
    return book


def save(db, obj):
    db.add(obj)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Имя занято")
    return obj.data()


@app.get('/health')
def health():
    return {"status": "ok"}


@app.post('/auth/login')
def login(body: Login):
    # Пароли двух учебных пользователей задаются в окружении, а в тестах — фикстурой.
    if body.username not in ("admin", "viewer") or body.password != os.getenv(
            "BOOK_" + body.username.upper() + "_PASSWORD"):
        raise HTTPException(401, "Неверные данные")
    token = token_urlsafe(24)
    sessions[token] = body.username
    return {"access_token": token, "token_type": "bearer"}


DB = Annotated[Session, Depends(get_db)]
write = [Depends(admin)]
read = [Depends(role)]


@app.post('/books', dependencies=write, status_code=201)
def create(body: Create, db: DB):
    return save(db, Book(**body.model_dump()))


@app.get('/books', dependencies=read)
def books(db: DB, q: str = "", min_price: float | None = Query(None, ge=0),
          max_price: float | None = Query(None, ge=0), limit: int = Query(10, ge=1, le=100),
          offset: int = Query(0, ge=0)):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(422, "Пустой интервал цен")
    statement = select(Book).order_by(Book.id)
    if min_price is not None:
        statement = statement.where(Book.price >= min_price)
    if max_price is not None:
        statement = statement.where(Book.price <= max_price)
    # casefold работает и с кириллицей, в отличие от штатного lower SQLite.
    rows = (b.data() for b in db.scalars(statement) if q.casefold() in b.name.casefold())
    from itertools import islice
    return list(islice(rows, offset, offset + limit))


@app.get('/books/{book_id}', dependencies=read)
def get(book_id: int, db: DB):
    return record(db, book_id).data()


@app.put('/books/{book_id}', dependencies=write)
def replace(book_id: int, body: Replace, db: DB):
    book = record(db, book_id)
    for k, v in body.model_dump().items():
        setattr(book, k, v)
    return save(db, book)


@app.patch('/books/{book_id}', dependencies=write)
def patch(book_id: int, body: Patch, db: DB):
    book = record(db, book_id)
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(book, k, v)
    return save(db, book)


@app.delete('/books/{book_id}', dependencies=write, status_code=204)
def delete(book_id: int, db: DB):
    db.delete(record(db, book_id))
    db.commit()
    return Response(status_code=204)


@app.post('/books/{book_id}/copies', dependencies=write)
def change(book_id: int, body: Change, db: DB):
    if body.delta == 0:
        raise HTTPException(422, "Нулевое изменение")
    new_count = Book.copies + body.delta
    result = db.execute(update(Book).where(Book.id == book_id, new_count.between(0, 50))
                        .values(copies=new_count).execution_options(synchronize_session=False))
    if not result.rowcount:
        db.rollback()
        record(db, book_id)
        raise HTTPException(409, "Допустимый остаток: 0–50")
    db.commit()
    return record(db, book_id).data()


@app.get('/books/{book_id}/price', dependencies=read)
def price(book_id: int, currency: Literal['USD', 'EUR'], db: DB, get_rate: Callable = Depends(rates)):
    book = record(db, book_id)
    try:
        value = get_rate(currency)
    except (RuntimeError, TimeoutError):
        raise HTTPException(502, "Сервис недоступен")
    return {"currency": currency, "price": round(book.price * value, 2)}

