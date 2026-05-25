from flask import Flask, jsonify
from .config import Config
from .extensions import db, jwt, ma, swagger
from .errors import register_error_handlers


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Extensions
    db.init_app(app)
    jwt.init_app(app)
    ma.init_app(app)
    swagger.init_app(app)

    # JWT error callbacks
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        return jsonify(error='Token expired', message='The access token has expired'), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify(error='Invalid token', message=error), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify(error='Unauthorized', message='Authorization token is required'), 401

    # Blueprints
    from .routes.auth import auth_bp
    from .routes.posts import posts_bp
    from .routes.comments import comments_bp
    from .routes.categories import categories_bp
    from .routes.search import search_bp

    app.register_blueprint(auth_bp,       url_prefix='/api/auth')
    app.register_blueprint(posts_bp,      url_prefix='/api/posts')
    app.register_blueprint(comments_bp,   url_prefix='/api/posts')
    app.register_blueprint(categories_bp, url_prefix='/api/categories')
    app.register_blueprint(search_bp,     url_prefix='/api/search')

    # Health check
    @app.route('/api/health')
    def health():
        """Health check endpoint.
        ---
        tags: [Health]
        responses:
          200:
            description: API is running
        """
        return jsonify(status='ok', version='1.0.0')

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
