from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Show(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    cover = db.Column(db.String(255))
    category = db.Column(db.String(50))
    area = db.Column(db.String(20))
    year = db.Column(db.Integer)
    score = db.Column(db.Numeric(3,1))
    descr = db.Column(db.Text)
    play_url = db.Column(db.String(255))

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    show_id = db.Column(db.Integer)
    username = db.Column(db.String(50))
    content = db.Column(db.Text)
    create_time = db.Column(db.DateTime, default=db.func.now())