from flask import Blueprint, jsonify, request
from app.db.database import get_db
from app.services.validation import validate_named
teachers_bp = Blueprint("teachers", __name__)

@teachers_bp.get("")
def get_teachers():
    with get_db().cursor() as cur: cur.execute("SELECT id,full_name,email FROM teachers ORDER BY full_name"); rows=cur.fetchall()
    return jsonify({"data":rows,"count":len(rows)})

@teachers_bp.get("/<int:item_id>")
def get_teacher(item_id):
    with get_db().cursor() as cur: cur.execute("SELECT id,full_name,email FROM teachers WHERE id=%s",(item_id,)); row=cur.fetchone()
    if not row: return jsonify({"error":"Преподаватель не найден"}),404
    return jsonify({"data":row})

@teachers_bp.post("")
def create_teacher():
    data=request.get_json(silent=True); err=validate_named(data,"full_name")
    if err: return jsonify({"error":err}),400
    with get_db().cursor() as cur:
        cur.execute("INSERT INTO teachers(full_name,email) VALUES (%s,%s) RETURNING id,full_name,email",(data["full_name"].strip(),data.get("email")))
        row=cur.fetchone()
    get_db().commit(); return jsonify({"data":row}),201
