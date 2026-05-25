from flask import Blueprint, request, jsonify, current_app
from ..models.post import Post
from ..schemas.post import posts_schema

search_bp = Blueprint('search', __name__)


@search_bp.get('/')
def search_posts():
    """Search posts by keyword in title and content.
    ---
    tags:
      - Search
    parameters:
      - in: query
        name: q
        required: true
        schema:
          type: string
        description: Search keyword
        example: flask
      - in: query
        name: page
        schema:
          type: integer
          default: 1
      - in: query
        name: per_page
        schema:
          type: integer
          default: 20
    responses:
      200:
        description: Matching posts
      400:
        description: Missing search query parameter
    """
    query_str = request.args.get('q', '').strip()
    if not query_str:
        return jsonify(error='Bad request', message='Search query parameter "q" is required'), 400

    page     = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', current_app.config['POSTS_PER_PAGE'], type=int), 100)

    like_pattern = f'%{query_str}%'
    results = (
        Post.query
        .filter(
            Post.title.ilike(like_pattern) |
            Post.content.ilike(like_pattern) |
            Post.excerpt.ilike(like_pattern)
        )
        .order_by(Post.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    return jsonify(
        query=query_str,
        posts=posts_schema.dump(results.items),
        pagination=dict(
            total=results.total,
            pages=results.pages,
            page=results.page,
            per_page=results.per_page,
            has_next=results.has_next,
            has_prev=results.has_prev,
        ),
    )
