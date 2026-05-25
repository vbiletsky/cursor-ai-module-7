import os
from datetime import timedelta

# Absolute path to the project root (one level up from this file's directory)
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_DB = f"sqlite:///{os.path.join(_BASE_DIR, 'instance', 'blog.db')}"


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-flask-secret-key-replace-before-deploying!!')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', _DEFAULT_DB)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Must be ≥32 bytes for HMAC-SHA256 (RFC 7518 §3.2)
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'dev-jwt-secret-key-replace-before-deploying!!')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    POSTS_PER_PAGE = 20

    SWAGGER = {
        'title': 'Blog Platform API',
        'uiversion': 3,
        'openapi': '3.0.3',
        'version': '1.0.0',
        'description': (
            'A fully-featured REST API for a blogging platform. '
            'Supports user authentication via JWT, blog post CRUD, '
            'comments, categories, and full-text search.\n\n'
            '**Authentication:** Use `POST /api/auth/login` to obtain a Bearer token, '
            'then click **Authorize** and enter `Bearer <token>`.'
        ),
        'termsOfService': '',
        'contact': {
            'name': 'Cursor AI Module 7',
        },
        'specs_route': '/api/docs/',
    }
