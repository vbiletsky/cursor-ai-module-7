from marshmallow import fields, validate
from ..extensions import ma
from ..models.comment import Comment


class CommentSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Comment
        load_instance = True
        include_fk = True
        dump_only = ('id', 'author_id', 'post_id', 'created_at')

    content = fields.Str(required=True, validate=validate.Length(min=1, max=2000))
    author  = fields.Nested('UserSchema', only=('id', 'username'), dump_only=True)


comment_schema  = CommentSchema()
comments_schema = CommentSchema(many=True)
