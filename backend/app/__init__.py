import os
from flask import Flask
from flask_cors import CORS
from .models import db
from .routes import bp


def create_app(config_name=None):
    """Application factory."""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    
    from config import config
    app.config.from_object(config.get(config_name, config['development']))
    
    db.init_app(app)
    CORS(app)
    
    app.register_blueprint(bp)
    
    with app.app_context():
        db.create_all()
    
    return app
