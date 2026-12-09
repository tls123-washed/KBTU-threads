"""Админ-панель модератора сайта: CRUD мероприятий и выдача ролей."""
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, NaiveDatetime, StringConstraints

from .auth import User
from .db import Db
from .images import prepare_photo
from .social import Id

router = APIRouter(prefix="/api/admin", tags=["Админ-панель"])


class EventUpdate(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, max_length=600)] = ""
    venue: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    starts_at: NaiveDatetime
    capacity: int = Field(ge=1, le=2147483647)
    cover: str | None = Field(None, max_length=280_000)


class RoleChange(BaseModel):
    username: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=3, max_length=31)]
    role: Literal["moderator", "organizer"]
    enabled: bool


def require_moderator(user):
    if not user["site_moderator"]:
        raise HTTPException(403, "Админ-панель доступна модераторам сайта.")


@router.get("/events")
def admin_events(db: Db, user: User):
    require_moderator(user)
    return db.execute("SELECT * FROM campus_api.admin_events(%s)", (user["user_id"],)).fetchall()


@router.put("/events/{event_id}", status_code=204)
def update_event(event_id: Id, body: EventUpdate, db: Db, user: User):
    require_moderator(user)
    cover = prepare_photo(body.cover, "Не удалось обработать фото мероприятия.") if body.cover is not None else None
    with db.transaction():
        outcome = db.execute(
            "SELECT campus_api.update_event(%s, %s, %s, %s, %s, %s, %s) AS outcome",
            (user["user_id"], event_id, body.title, body.description, body.venue, body.starts_at, body.capacity),
        ).fetchone()["outcome"]
        if outcome == "ok" and cover is not None:
            db.execute("UPDATE public.events SET cover_jpeg = %s WHERE event_id = %s", (cover, event_id))
    if outcome == "forbidden":
        raise HTTPException(403, "Админ-панель доступна модераторам сайта.")
    if outcome == "missing":
        raise HTTPException(404, "Мероприятие не найдено.")
    if outcome == "past":
        raise HTTPException(422, "Выберите дату и время в будущем.")
    if outcome == "capacity":
        raise HTTPException(409, "Вместимость не может быть меньше числа выданных пропусков.")


@router.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: Id, db: Db, user: User):
    require_moderator(user)
    outcome = db.execute("SELECT campus_api.delete_event(%s, %s) AS outcome",
                         (user["user_id"], event_id)).fetchone()["outcome"]
    if outcome == "forbidden":
        raise HTTPException(403, "Админ-панель доступна модераторам сайта.")
    if outcome == "missing":
        raise HTTPException(404, "Мероприятие не найдено.")


@router.get("/roles")
def roles(db: Db, user: User):
    require_moderator(user)
    return db.execute("SELECT * FROM campus_api.admin_roles(%s)", (user["user_id"],)).fetchall()


@router.put("/roles", status_code=204)
def change_role(body: RoleChange, db: Db, user: User):
    require_moderator(user)
    username = body.username.removeprefix("@")
    outcome = db.execute("SELECT campus_api.set_site_role(%s, %s, %s, %s) AS outcome",
                         (user["user_id"], username, body.role, body.enabled)).fetchone()["outcome"]
    if outcome == "forbidden":
        raise HTTPException(403, "Админ-панель доступна модераторам сайта.")
    if outcome == "user_missing":
        raise HTTPException(404, "Пользователь не найден.")
    if outcome == "self":
        raise HTTPException(409, "Нельзя снять роль модератора с самого себя.")
