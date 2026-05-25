from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from marshmallow import ValidationError
from ..extensions import db
from ..models.user import User
from ..schemas.user import register_schema, login_schema, user_schema

auth_bp = Blueprint('auth', __name__)


@auth_bp.post('/register')
def register():
    """Register a new user.
    ---
    tags:
      - Auth
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [username, email, password]
            properties:
              username:
                type: string
                example: johndoe
              email:
                type: string
                format: email
                example: john@example.com
              password:
                type: string
                minLength: 6
                example: secret123
    responses:
      201:
        description: User registered successfully
      409:
        description: Username or email already in use
      422:
        description: Validation error
    """
    data = request.get_json(silent=True) or {}

    try:
        validated = register_schema.load(data)
    except ValidationError as e:
        return jsonify(error='Validation failed', messages=e.messages), 422

    if User.query.filter_by(username=validated['username']).first():
        return jsonify(error='Conflict', message='Username already taken'), 409

    if User.query.filter_by(email=validated['email']).first():
        return jsonify(error='Conflict', message='Email already registered'), 409

    user = User(username=validated['username'], email=validated['email'])
    user.set_password(validated['password'])

    db.session.add(user)
    db.session.commit()

    access_token  = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify(
        message='User registered successfully',
        user=user_schema.dump(user),
        access_token=access_token,
        refresh_token=refresh_token,
    ), 201


@auth_bp.post('/login')
def login():
    """Log in and receive JWT tokens.
    ---
    tags:
      - Auth
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [email, password]
            properties:
              email:
                type: string
                format: email
                example: john@example.com
              password:
                type: string
                example: secret123
    responses:
      200:
        description: Login successful — returns access and refresh tokens
      401:
        description: Invalid credentials
      422:
        description: Validation error
    """
    data = request.get_json(silent=True) or {}

    try:
        validated = login_schema.load(data)
    except ValidationError as e:
        return jsonify(error='Validation failed', messages=e.messages), 422

    user = User.query.filter_by(email=validated['email']).first()
    if not user or not user.check_password(validated['password']):
        return jsonify(error='Unauthorized', message='Invalid email or password'), 401

    access_token  = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify(
        message='Login successful',
        user=user_schema.dump(user),
        access_token=access_token,
        refresh_token=refresh_token,
    )


@auth_bp.post('/refresh')
@jwt_required(refresh=True)
def refresh():
    """Refresh access token.
    ---
    tags:
      - Auth
    security:
      - BearerAuth: []
    responses:
      200:
        description: New access token
      401:
        description: Invalid or expired refresh token
    """
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify(access_token=access_token)


@auth_bp.get('/me')
@jwt_required()
def me():
    """Get current authenticated user profile.
    ---
    tags:
      - Auth
    security:
      - BearerAuth: []
    responses:
      200:
        description: Current user info
      401:
        description: Not authenticated
    """
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return jsonify(error='Not found', message='User not found'), 404
    return jsonify(user=user_schema.dump(user))
