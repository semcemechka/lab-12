INSERT INTO subjects(name, description) VALUES
('Основы программирования', 'Изучение базовых принципов программирования'),
('Базы данных', 'Проектирование и использование баз данных'),
('Веб-разработка', 'Создание клиентских и серверных веб-приложений')
ON CONFLICT (name) DO NOTHING;

INSERT INTO teachers(full_name, email) VALUES
('Иванова Анна Сергеевна', 'ivanova@example.com'),
('Петров Дмитрий Олегович', 'petrov@example.com')
ON CONFLICT (email) DO NOTHING;

INSERT INTO lessons(subject_id, teacher_id, lesson_date, start_time, end_time, room, notes)
SELECT s.id, t.id, CURRENT_DATE, '09:00', '10:30', 'Аудитория 205', 'Лекционное занятие'
FROM subjects s CROSS JOIN teachers t
WHERE s.name='Основы программирования' AND t.email='ivanova@example.com'
AND NOT EXISTS (SELECT 1 FROM lessons l WHERE l.subject_id=s.id AND l.teacher_id=t.id AND l.lesson_date=CURRENT_DATE AND l.start_time='09:00');
