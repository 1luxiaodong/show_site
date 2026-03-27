from flask import Blueprint, jsonify
from models import Show

show_bp = Blueprint('show', __name__)

@show_bp.route('/list')
def get_show_list():
    shows = Show.query.all()
    data = []
    for s in shows:
        data.append({
            "id": s.id,
            "title": s.title,
            "cover": s.cover,
            "category": s.category,
            "area": s.area,
            "year": s.year,
            "score": float(s.score),
            "descr": s.descr,
            "play_url": s.play_url
        })
    return jsonify({"code": 200, "data": data})

@show_bp.route('/detail/<int:id>')
def get_show_detail(id):
    show = Show.query.get(id)
    if not show:
        return jsonify({"code": 404, "msg": "不存在"}), 404
    return jsonify({
        "code": 200,
        "data": {
            "id": show.id,
            "title": show.title,
            "cover": show.cover,
            "category": show.category,
            "area": show.area,
            "year": show.year,
            "score": float(show.score),
            "descr": show.descr,
            "play_url": show.play_url
        }
    })