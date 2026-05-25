from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
from ..extensions import db
from ..models.post import Post
from ..models.category import Category
from ..schemas.post import post_schema, posts_schema, post_update_schema

posts_bp = Blueprint('posts', __name__)


@posts_bp.get('/')
def list_posts():
    """List all posts with pagination.
    ---
    tags:
      - Posts
    parameters:
      - in: query
        name: page
        schema:
          type: integer
          default: 1
        description: Page number
      - in: query
        name: per_page
        schema:
          type: integer
          default: 20
        description: Items per page (max 100)
      - in: query
        name: category
        schema:
          type: string
        description: Filter by category slug
      - in: query
        name: author
        schema:
          type: string
        description: Filter by author username
    responses:
      200:
        description: Paginated list of posts
    """
    page     = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', current_app.config['POSTS_PER_PAGE'], type=int), 100)
    category_slug = request.args.get('category')
    author_username = request.args.get('author')

    query = Post.query.order_by(Post.created_at.desc())

    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if not category:
            return jsonify(error='Not found', message='Category not found'), 404
        query = query.filter_by(category_id=category.id)

    if author_username:
        from ..models.user import User
        user = User.query.filter_by(username=author_username).first()
        if not user:
            return jsonify(error='Not found', message='Author not found'), 404
        query = query.filter_by(author_id=user.id)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify(
        posts=posts_schema.dump(pagination.items),
        pagination=dict(
            total=pagination.total,
            pages=pagination.pages,
            page=pagination.page,
            per_page=pagination.per_page,
            has_next=pagination.has_next,
            has_prev=pagination.has_prev,
        ),
    )


@posts_bp.post('/')
@jwt_required()
def create_post():
    """Create a new blog post.
    ---
    tags:
      - Posts
    security:
      - BearerAuth: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [title, content]
            properties:
              title:
                type: string
                example: My First Blog Post
              content:
                type: string
                example: This is the full content of the blog post.
              excerpt:
                type: string
                example: A short summary of the post.
              category_id:
                type: integer
                example: 1
    responses:
      201:
        description: Post created
      401:
        description: Not authenticated
      422:
        description: Validation error
    """
    data = request.get_json(silent=True) or {}

    try:
        validated = post_schema.load(data)
    except ValidationError as e:
        return jsonify(error='Validation failed', messages=e.messages), 422

    user_id = int(get_jwt_identity())
    slug    = Post.unique_slug(validated.title)

    if validated.category_id and not Category.query.get(validated.category_id):
        return jsonify(error='Not found', message='Category not found'), 404

    validated.author_id = user_id
    validated.slug      = slug

    db.session.add(validated)
    db.session.commit()

    return jsonify(message='Post created', post=post_schema.dump(validated)), 201


@posts_bp.get('/<int:post_id>')
def get_post(post_id):
    """Get a single post by ID.
    ---
    tags:
      - Posts
    parameters:
      - in: path
        name: post_id
        required: true
        schema:
          type: integer
    responses:
      200:
        description: Post details
      404:
        description: Post not found
    """
    post = Post.query.get_or_404(post_id, description='Post not found')
    return jsonify(post=post_schema.dump(post))


@posts_bp.put('/<int:post_id>')
@jwt_required()
def update_post(post_id):
    """Update a blog post (author only).
    ---
    tags:
      - Posts
    security:
      - BearerAuth: []
    parameters:
      - in: path
        name: post_id
        required: true
        schema:
          type: integer
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              title:
                type: string
              content:
                type: string
              excerpt:
                type: string
              category_id:
                type: integer
    responses:
      200:
        description: Post updated
      403:
        description: Not the post author
      404:
        description: Post not found
    """
    post = Post.query.get_or_404(post_id, description='Post not found')

    if post.author_id != int(get_jwt_identity()):
        return jsonify(error='Forbidden', message='You can only edit your own posts'), 403

    data = request.get_json(silent=True) or {}

    try:
        validated = post_update_schema.load(data)
    except ValidationError as e:
        return jsonify(error='Validation failed', messages=e.messages), 422

    if 'title' in validated:
        post.title = validated['title']
        post.slug  = Post.unique_slug(validated['title'])

    if 'content' in validated:
        post.content = validated['content']

    if 'excerpt' in validated:
        post.excerpt = validated['excerpt']

    if 'category_id' in validated:
        if validated['category_id'] and not Category.query.get(validated['category_id']):
            return jsonify(error='Not found', message='Category not found'), 404
        post.category_id = validated['category_id']

    db.session.commit()
    return jsonify(message='Post updated', post=post_schema.dump(post))


@posts_bp.delete('/<int:post_id>')
@jwt_required()
def delete_post(post_id):
    """Delete a blog post (author only).
    ---
    tags:
      - Posts
    security:
      - BearerAuth: []
    parameters:
      - in: path
        name: post_id
        required: true
        schema:
          type: integer
    responses:
      200:
        description: Post deleted
      403:
        description: Not the post author
      404:
        description: Post not found
    """
    post = Post.query.get_or_404(post_id, description='Post not found')

    if post.author_id != int(get_jwt_identity()):
        return jsonify(error='Forbidden', message='You can only delete your own posts'), 403

    db.session.delete(post)
    db.session.commit()
    return jsonify(message='Post deleted successfully')
