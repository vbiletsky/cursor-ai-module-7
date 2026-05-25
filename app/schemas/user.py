from marshmallow import fields, validate, validates, ValidationError
from ..extensions import ma
from ..models.user import User


class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True
        exclude = ('password_hash',)

    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email    = fields.Email(required=True)

    @validates('username')
    def validate_username(self, value):
        if not value.replace('_', '').replace('-', '').isalnum():
            raise ValidationError('Username may only contain letters, numbers, hyphens and underscores.')


class RegisterSchema(ma.Schema):
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email    = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6), load_only=True)

    @validates('username')
    def validate_username(self, value):
        if not value.replace('_', '').replace('-', '').isalnum():
            raise ValidationError('Username may only contain letters, numbers, hyphens and underscores.')


class LoginSchema(ma.Schema):
    email    = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)


user_schema    = UserSchema()
users_schema   = UserSchema(many=True)
register_schema = RegisterSchema()
login_schema   = LoginSchema()
