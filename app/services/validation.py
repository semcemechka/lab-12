from datetime import date, time


def validate_lesson(data, partial=False):
    if not isinstance(data, dict):
        return "Тело запроса должно быть JSON-объектом"
    required = ["subject_id", "teacher_id", "lesson_date", "start_time", "end_time"]
    if not partial:
        missing = [key for key in required if key not in data]
        if missing:
            return "Отсутствуют обязательные поля: " + ", ".join(missing)
    if "subject_id" in data and (not isinstance(data["subject_id"], int) or data["subject_id"] <= 0):
        return "subject_id должен быть положительным целым числом"
    if "teacher_id" in data and (not isinstance(data["teacher_id"], int) or data["teacher_id"] <= 0):
        return "teacher_id должен быть положительным целым числом"
    if "lesson_date" in data:
        value = data["lesson_date"]
        if not isinstance(value, date):
            try: date.fromisoformat(value)
            except (TypeError, ValueError): return "lesson_date должен иметь формат ГГГГ-ММ-ДД"
    for key in ("start_time", "end_time"):
        if key in data:
            value = data[key]
            if not isinstance(value, time):
                try: time.fromisoformat(value)
                except (TypeError, ValueError): return f"{key} должен иметь формат ЧЧ:ММ"
    if "start_time" in data and "end_time" in data:
        start = data["start_time"] if isinstance(data["start_time"], time) else time.fromisoformat(data["start_time"])
        end = data["end_time"] if isinstance(data["end_time"], time) else time.fromisoformat(data["end_time"])
        if start >= end:
            return "Время окончания должно быть позже времени начала"
    if "room" in data and data["room"] is not None and not isinstance(data["room"], str):
        return "room должен быть строкой"
    if "notes" in data and data["notes"] is not None and not isinstance(data["notes"], str):
        return "notes должен быть строкой"
    return None


def validate_named(data, field, partial=False):
    if not isinstance(data, dict): return "Тело запроса должно быть JSON-объектом"
    if field not in data:
        return None if partial else f"Поле {field} обязательно"
    if not isinstance(data[field], str) or not data[field].strip():
        return f"Поле {field} не должно быть пустым и должно быть строкой"
    return None
