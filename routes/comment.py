from flask import Blueprint, jsonify, request
from models import db, Comment

comment_bp = Blueprint('comment', __name__)

@comment_bp.route('/list/<int:show_id>')
def get_comment_list(show_id):
    comments = Comment.query.filter_by(show_id=show_id).all()
    data = []
    for c in comments:
        data.append({
            "id": c.id,
            "username": c.username,
            "content": c.content,
            "create_time": c.create_time.strftime("%Y-%m-%d %H:%M:%S")
        })
    return jsonify({"code": 200, "data": data})

@comment_bp.route('/add', methods=['POST'])
def add_comment():
    data = request.get_json()
    new_comment = Comment(
        show_id=data['show_id'],
        username=data['username'],
        content=data['content']
    )
    db.session.add(new_comment)
    db.session.commit()
    return jsonify({"code": 200, "msg": "评论成功"})