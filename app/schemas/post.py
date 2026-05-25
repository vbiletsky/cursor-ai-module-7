from marshmallow import fields, validate, pre_load
from ..extensions import ma
from ..models.post import Post


class PostSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Post
        load_instance = True
        include_fk = True
        # author_id and slug are set server-side, not by the client
        dump_only = ('id', 'slug', 'author_id', 'created_at', 'updated_at')

    title       = fields.Str(required=True, validate=validate.Length(min=3, max=200))
    content     = fields.Str(required=True, validate=validate.Length(min=10))
    excerpt     = fields.Str(load_default=None, validate=validate.Length(max=500))
    category_id = fields.Int(load_default=None, allow_none=True)

    # Nested read-only fields
    author        = fields.Nested('UserSchema', only=('id', 'username'), dump_only=True)
    category      = fields.Nested('CategorySchema', only=('id', 'name', 'slug'), dump_only=True)
    comment_count = fields.Method('get_comment_count', dump_only=True)

    def get_comment_count(self, obj):
        return len(obj.comments)

    @pre_load
    def auto_excerpt(self, data, **kwargs):
        # Auto-generate excerpt from content if not provided
        if not data.get('excerpt') and data.get('content'):
            data['excerpt'] = data['content'][:300].rsplit(' ', 1)[0] + '…'
        return data


class PostUpdateSchema(ma.Schema):
    title       = fields.Str(validate=validate.Length(min=3, max=200))
    content     = fields.Str(validate=validate.Length(min=10))
    excerpt     = fields.Str(validate=validate.Length(max=500))
    category_id = fields.Int(load_default=None)


post_schema    = PostSchema()
posts_schema   = PostSchema(many=True)
post_update_schema = PostUpdateSchema()
