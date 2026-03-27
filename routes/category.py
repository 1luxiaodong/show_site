from flask import Blueprint, jsonify
from models import Category

category_bp = Blueprint('category', __name__)

@category_bp.route('/list')
def get_category_list():
    categories = Category.query.all()
    data = [{"id": c.id, "name": c.name} for c in categories]
    return jsonify({"code": 200, "data": data})