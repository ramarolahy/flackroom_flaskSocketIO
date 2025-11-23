import os
from flask_bootstrap import Bootstrap
from flask import Flask
from flask_jsglue import JSGlue


# local imports
from config import app_config


def create_app(config_name):
    # Create and initialize Flask app
    # config.py is locate with instance_relative_config
    app = Flask(__name__, instance_relative_config=True)

    # Load secret key from environment variable
    # In production, SECRET_KEY must be set as an environment variable
    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        # Only use default in development - log warning
        import secrets
        secret_key = secrets.token_hex(32)
        if config_name == 'production':
            raise ValueError("SECRET_KEY environment variable must be set in production!")
        print("WARNING: Using auto-generated SECRET_KEY. Set SECRET_KEY environment variable for production.")

    app.config["SECRET_KEY"] = secret_key
    app.config.from_object(app_config[config_name])
    app.config.from_pyfile('config.py')
    Bootstrap(app)
    jsglue = JSGlue(app)

    from .home import home as home_blueprint
    app.register_blueprint(home_blueprint)

    return app


