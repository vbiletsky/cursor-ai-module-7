from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
from ..extensions import db
from ..models.post import Post
from ..models.comment import Comment
from ..schemas.comment import comment_schema, comments_schema

comments_bp = Blueprint('comments', __name__)


@comments_bp.get('/<int:post_id>/comments')
def list_comments(post_id):
    """List all comments for a post.
    ---
    tags:
      - Comments
    parameters:
      - in: path
        name: post_id
        required: true
        schema:
          type: integer
      - in: query
        name: page
        schema:
          type: integer
          default: 1
      - in: query
        name: per_page
        schema:
          type: integer
          default: 50
    responses:
      200:
        description: List of comments
      404:
        description: Post not found
    """
    Post.query.get_or_404(post_id, description='Post not found')

    page     = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 50, type=int), 100)

    pagination = (
        Comment.query
        .filter_by(post_id=post_id)
        .order_by(Comment.created_at.asc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    return jsonify(
        comments=comments_schema.dump(pagination.items),
        pagination=dict(
            total=pagination.total,
            pages=pagination.pages,
            page=pagination.page,
            per_page=pagination.per_page,
        ),
    )


@comments_bp.post('/<int:post_id>/comments')
@jwt_required()
def create_comment(post_id):
    """Add a comment to a post.
    ---
    tags:
      - Comments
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
            required: [content]
            properties:
              content:
                type: string
                example: Great post, thanks for sharing!
    responses:
      201:
        description: Comment created
      401:
        description: Not authenticated
      404:
        description: Post not found
      422:
        description: Validation error
    """
    Post.query.get_or_404(post_id, description='Post not found')

    data = request.get_json(silent=True) or {}

    try:
        validated = comment_schema.load(data)
    except ValidationError as e:
        return jsonify(error='Validation failed', messages=e.messages), 422

    validated.author_id = int(get_jwt_identity())
    validated.post_id   = post_id

    db.session.add(validated)
    db.session.commit()

    return jsonify(message='Comment added', comment=comment_schema.dump(validated)), 201


@comments_bp.delete('/<int:post_id>/comments/<int:comment_id>')
@jwt_required()
def delete_comment(post_id, comment_id):
    """Delete a comment (comment author only).
    ---
    tags:
      - Comments
    security:
      - BearerAuth: []
    parameters:
      - in: path
        name: post_id
        required: true
        schema:
          type: integer
      - in: path
        name: comment_id
        required: true
        schema:
          type: integer
    responses:
      200:
        description: Comment deleted
      403:
        description: Not the comment author
      404:
        description: Post or comment not found
    """
    Post.query.get_or_404(post_id, description='Post not found')
    comment = Comment.query.filter_by(id=comment_id, post_id=post_id).first_or_404(
        description='Comment not found'
    )

    if comment.author_id != int(get_jwt_identity()):
        return jsonify(error='Forbidden', message='You can only delete your own comments'), 403

    db.session.delete(comment)
    db.session.commit()
    return jsonify(message='Comment deleted')
