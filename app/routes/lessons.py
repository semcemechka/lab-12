from datetime import date, datetime, time
from flask import Blueprint, jsonify, request
from psycopg2 import IntegrityError

from app.db.database import get_db
from app.services.validation import validate_lesson

lessons_bp = Blueprint("lessons", __name__)

SELECT = """
SELECT l.id, l.lesson_date, l.start_time, l.end_time, l.room, l.notes,
       s.id AS subject_id, s.name AS subject_name,
       s.description AS subject_description,
       t.id AS teacher_id, t.full_name AS teacher_name
FROM lessons l
JOIN subjects s ON s.id = l.subject_id
JOIN teachers t ON t.id = l.teacher_id
"""

FIELDS = {
    "subject_id", "teacher_id", "lesson_date",
    "start_time", "end_time", "room", "notes"
}


def _serialize(value):
    """Преобразует даты и время PostgreSQL в строки для JSON."""
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize(item) for item in value]
    return value


def _error(message, status):
    return jsonify({"error": message}), status


@lessons_bp.get("")
def get_lessons():
    db = get_db()
    clauses, params = [], []
    day = request.args.get("date")
    weekday = request.args.get("weekday")

    if day:
        try:
            date.fromisoformat(day)
        except ValueError:
            return _error("Параметр date должен иметь формат ГГГГ-ММ-ДД", 400)
        clauses.append("l.lesson_date = %s")
        params.append(day)

    if weekday:
        allowed = {
            "monday", "tuesday", "wednesday", "thursday",
            "friday", "saturday", "sunday"
        }
        if weekday.lower() not in allowed:
            return _error("Некорректный weekday. Используйте monday–sunday", 400)
        clauses.append("LOWER(TO_CHAR(l.lesson_date, 'FMDay')) = %s")
        params.append(weekday.lower())

    sql = SELECT
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY l.lesson_date, l.start_time"

    with db.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchall()

    data = _serialize(rows)
    return jsonify({"data": data, "count": len(data)})


@lessons_bp.get("/<int:lesson_id>")
def get_lesson(lesson_id):
    with get_db().cursor() as cur:
        cur.execute(SELECT + " WHERE l.id = %s", (lesson_id,))
        row = cur.fetchone()

    if not row:
        return _error("Занятие не найдено", 404)
    return jsonify({"data": _serialize(row)})


@lessons_bp.post("")
def create_lesson():
    data = request.get_json(silent=True)
    error = validate_lesson(data)
    if error:
        return _error(error, 400)

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO lessons
                    (subject_id, teacher_id, lesson_date, start_time,
                     end_time, room, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                tuple(data.get(key) for key in (
                    "subject_id", "teacher_id", "lesson_date",
                    "start_time", "end_time", "room", "notes"
                ))
            )
            new_id = cur.fetchone()["id"]

        db.commit()

        with db.cursor() as cur:
            cur.execute(SELECT + " WHERE l.id = %s", (new_id,))
            created = cur.fetchone()

        return jsonify({"data": _serialize(created)}), 201

    except IntegrityError:
        db.rollback()
        return _error(
            "Указанный предмет или преподаватель не существует либо нарушено ограничение базы данных",
            400
        )
    except Exception:
        db.rollback()
        raise


@lessons_bp.put("/<int:lesson_id>")
def update_lesson(lesson_id):
    data = request.get_json(silent=True)
    error = validate_lesson(data, partial=True)
    if error:
        return _error(error, 400)

    updates = {key: value for key, value in data.items() if key in FIELDS}
    if not updates:
        return _error("Нет полей для изменения", 400)

    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM lessons WHERE id = %s", (lesson_id,))
            existing = cur.fetchone()

            if not existing:
                return _error("Занятие не найдено", 404)

            merged = {**dict(existing), **updates}
            error = validate_lesson({key: merged[key] for key in FIELDS})
            if error:
                return _error(error, 400)

            assignments = ", ".join(f"{key} = %s" for key in updates)
            cur.execute(
                f"UPDATE lessons SET {assignments} WHERE id = %s",
                list(updates.values()) + [lesson_id]
            )
            cur.execute(SELECT + " WHERE l.id = %s", (lesson_id,))
            updated = cur.fetchone()

        db.commit()
        return jsonify({"data": _serialize(updated)})

    except IntegrityError:
        db.rollback()
        return _error("Указанный предмет или преподаватель не существует", 400)
    except Exception:
        db.rollback()
        raise


@lessons_bp.delete("/<int:lesson_id>")
def delete_lesson(lesson_id):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "DELETE FROM lessons WHERE id = %s RETURNING id",
            (lesson_id,)
        )
        deleted = cur.fetchone()

    db.commit()
    if not deleted:
        return _error("Занятие не найдено", 404)

    return jsonify({"message": "Занятие удалено", "id": lesson_id})
