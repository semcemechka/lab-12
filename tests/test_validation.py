from app.services.validation import validate_lesson, validate_named


def test_lesson_requires_fields():
    assert "Отсутствуют обязательные поля" in validate_lesson({})


def test_lesson_rejects_wrong_time_order():
    data = {"subject_id": 1, "teacher_id": 1, "lesson_date": "2026-12-15", "start_time": "12:00", "end_time": "10:00"}
    assert "позже времени начала" in validate_lesson(data)


def test_valid_lesson():
    data = {"subject_id": 1, "teacher_id": 1, "lesson_date": "2026-12-15", "start_time": "09:00", "end_time": "10:30"}
    assert validate_lesson(data) is None


def test_empty_subject_name():
    assert validate_named({"name": "  "}, "name") is not None
