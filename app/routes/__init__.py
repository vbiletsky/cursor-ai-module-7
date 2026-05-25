from .auth import auth_bp
from .posts import posts_bp
from .comments import comments_bp
from .categories import categories_bp
from .search import search_bp

__all__ = ['auth_bp', 'posts_bp', 'comments_bp', 'categories_bp', 'search_bp']
