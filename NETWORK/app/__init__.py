import os
from flask import Flask
from .models import db, create_root_user, create_room_table
from .auth import auth_bp
from .views import views_bp


def create_app():
    # تعیین مسیر مطلق templates
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
    app = Flask(__name__, template_folder=template_dir)
    app.config.from_pyfile('../config.py', silent=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///../network_app.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    create_root_user(app)
    create_room_table(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)

    return app



