from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(16), default='guest')  # guest, admin, root
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def __init__(self, username, role='guest', is_active=True):
        self.username = username
        self.role = role
        self.is_active = is_active
        self.created_at = datetime.utcnow()

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def set_last_login(self):
        self.last_login = datetime.utcnow()


def create_root_user(app):
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='root').first():
            root = User(username='root', role='root', is_active=True)
            root.set_password('root1234')  # رمز اولیه، بعداً باید تغییر کند
            db.session.add(root)
            db.session.commit()


class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(16), unique=True, nullable=False)
    switch_number = db.Column(db.String(32), nullable=False)
    port_number = db.Column(db.Integer, nullable=False)
    data_center_number = db.Column(db.String(16))
    corridor = db.Column(db.Integer, nullable=False)
    floor = db.Column(db.Integer, nullable=False)
    photo_path = db.Column(db.String(256))
    patch_panel = db.Column(db.String(64))
    __table_args__ = (db.UniqueConstraint('switch_number', 'port_number', name='uix_switch_port'),)

    def __init__(self, room_number, switch_number, port_number, data_center_number, corridor, floor, photo_path=None, patch_panel=None):
        self.room_number = room_number
        self.switch_number = switch_number
        self.port_number = port_number
        self.data_center_number = data_center_number
        self.corridor = corridor
        self.floor = floor
        self.photo_path = photo_path
        self.patch_panel = patch_panel


def create_room_table(app):
    with app.app_context():
        db.create_all()



