from flask import Flask
from .extensions import db, migrate, login_manager
from .config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    login_manager.login_view = "main.login"

    # Register routes
    from .routes import main
    app.register_blueprint(main)

    return app