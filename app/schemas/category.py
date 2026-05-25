from marshmallow import fields, validate
from ..extensions import ma
from ..models.category import Category


class CategorySchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Category
        load_instance = True
        dump_only = ('id', 'slug')

    name        = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(load_default=None)
    post_count  = fields.Method('get_post_count', dump_only=True)

    def get_post_count(self, obj):
        return len(obj.posts)


category_schema  = CategorySchema()
categories_schema = CategorySchema(many=True)
