import os
from datetime import timedelta
from pathlib import Path
from flask import Flask
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

db = SQLAlchemy()
bcrypt = Bcrypt()
csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "warning"

def create_app():
    load_dotenv()
    root = Path(__file__).resolve().parent.parent
    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "change-this-before-production"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "mysql+pymysql://resq_user:resq_password@127.0.0.1:3306/resq_command"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=str(root / os.getenv("UPLOAD_FOLDER", "uploads")),
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=int(os.getenv("SESSION_MINUTES", "30"))),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=False,
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,
    )
    Path(app.config["UPLOAD_FOLDER"]).mkdir(exist_ok=True)
    db.init_app(app); bcrypt.init_app(app); csrf.init_app(app); login_manager.init_app(app)
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id): return db.session.get(User, int(user_id))
    from app.routes.auth import auth
    from app.routes.main import main
    from app.routes.operations import operations
    app.register_blueprint(auth); app.register_blueprint(main); app.register_blueprint(operations, url_prefix="/operations")
    return app
