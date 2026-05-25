from flask import jsonify
from flask_jwt_extended.exceptions import NoAuthorizationError
from marshmallow import ValidationError


def register_error_handlers(app):

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify(error='Bad request', message=str(e)), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify(error='Unauthorized', message='Authentication required'), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify(error='Forbidden', message='You do not have permission to perform this action'), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify(error='Not found', message=str(e)), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify(error='Method not allowed'), 405

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify(error='Unprocessable entity', message=str(e)), 422

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify(error='Internal server error'), 500

    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        return jsonify(error='Validation failed', messages=e.messages), 422

    @app.errorhandler(NoAuthorizationError)
    def handle_no_auth(e):
        return jsonify(error='Unauthorized', message=str(e)), 401
