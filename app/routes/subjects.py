from flask import Blueprint, jsonify, request
from app.db.database import get_db
from app.services.validation import validate_named
subjects_bp = Blueprint("subjects", __name__)

@subjects_bp.get("")
def get_subjects():
    with get_db().cursor() as cur: cur.execute("SELECT id,name,description FROM subjects ORDER BY name"); rows=cur.fetchall()
    return jsonify({"data": rows, "count": len(rows)})

@subjects_bp.get("/<int:item_id>")
def get_subject(item_id):
    with get_db().cursor() as cur: cur.execute("SELECT id,name,description FROM subjects WHERE id=%s",(item_id,)); row=cur.fetchone()
    if not row: return jsonify({"error":"Предмет не найден"}),404
    return jsonify({"data":row})

@subjects_bp.post("")
def create_subject():
    data=request.get_json(silent=True); err=validate_named(data,"name")
    if err: return jsonify({"error":err}),400
    with get_db().cursor() as cur:
        cur.execute("INSERT INTO subjects(name,description) VALUES (%s,%s) RETURNING id,name,description",(data["name"].strip(),data.get("description")))
        row=cur.fetchone()
    get_db().commit(); return jsonify({"data":row}),201
