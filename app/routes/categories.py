from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError
from ..extensions import db
from ..models.category import Category
from ..schemas.category import category_schema, categories_schema

categories_bp = Blueprint('categories', __name__)


@categories_bp.get('/')
def list_categories():
    """List all categories.
    ---
    tags:
      - Categories
    responses:
      200:
        description: List of categories
    """
    categories = Category.query.order_by(Category.name.asc()).all()
    return jsonify(categories=categories_schema.dump(categories))


@categories_bp.post('/')
@jwt_required()
def create_category():
    """Create a new category (requires authentication).
    ---
    tags:
      - Categories
    security:
      - BearerAuth: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [name]
            properties:
              name:
                type: string
                example: Technology
              description:
                type: string
                example: Posts about technology trends.
    responses:
      201:
        description: Category created
      409:
        description: Category name already exists
      422:
        description: Validation error
    """
    data = request.get_json(silent=True) or {}

    try:
        validated = category_schema.load(data)
    except ValidationError as e:
        return jsonify(error='Validation failed', messages=e.messages), 422

    slug = Category.make_slug(validated.name)

    if Category.query.filter_by(slug=slug).first():
        return jsonify(error='Conflict', message='A category with this name already exists'), 409

    validated.slug = slug
    db.session.add(validated)
    db.session.commit()

    return jsonify(message='Category created', category=category_schema.dump(validated)), 201


@categories_bp.get('/<int:category_id>')
def get_category(category_id):
    """Get a single category with its posts.
    ---
    tags:
      - Categories
    parameters:
      - in: path
        name: category_id
        required: true
        schema:
          type: integer
    responses:
      200:
        description: Category details
      404:
        description: Category not found
    """
    category = Category.query.get_or_404(category_id, description='Category not found')
    return jsonify(category=category_schema.dump(category))


@categories_bp.delete('/<int:category_id>')
@jwt_required()
def delete_category(category_id):
    """Delete a category (requires authentication).
    ---
    tags:
      - Categories
    security:
      - BearerAuth: []
    parameters:
      - in: path
        name: category_id
        required: true
        schema:
          type: integer
    responses:
      200:
        description: Category deleted
      404:
        description: Category not found
    """
    category = Category.query.get_or_404(category_id, description='Category not found')
    db.session.delete(category)
    db.session.commit()
    return jsonify(message='Category deleted')
