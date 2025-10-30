# app package initializer
from flask import Flask, app
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from .config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # Register blueprints here later
    from app.routes import main_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.equipment_routes import equipment_bp
    from app.routes.loan_routes import loan_bp
    from app.routes.dashboard_routes import dashboard_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(equipment_bp, url_prefix="/api/equipment")
    app.register_blueprint(loan_bp, url_prefix="/api/loans")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")


    return app
