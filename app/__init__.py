import os
from flask import Flask, jsonify
from dotenv import load_dotenv
from app.db.database import close_db
from app.routes.lessons import lessons_bp
from app.routes.subjects import subjects_bp
from app.routes.teachers import teachers_bp


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE_URL=os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/study_planner"),
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)
    app.register_blueprint(lessons_bp, url_prefix="/api/lessons")
    app.register_blueprint(subjects_bp, url_prefix="/api/subjects")
    app.register_blueprint(teachers_bp, url_prefix="/api/teachers")

    @app.get("/")
    def index():
        return jsonify({"message": "API планировщика учебного дня работает", "version": "1.0", "endpoints": ["/api/lessons", "/api/subjects", "/api/teachers"]})

    @app.get("/api/health")
    def health():
        from app.db.database import get_db
        try:
            with get_db().cursor() as cur:
                cur.execute("SELECT 1")
            return jsonify({"status": "ok", "database": "connected"})
        except Exception:
            app.logger.exception("Database health check failed")
            return jsonify({"error": "Не удалось подключиться к базе данных"}), 503

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Маршрут не найден"}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({"error": "HTTP-метод не поддерживается для этого маршрута"}), 405

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

    return app
