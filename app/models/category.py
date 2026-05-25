import re
from ..extensions import db


class Category(db.Model):
    __tablename__ = 'categories'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)
    slug        = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)

    posts = db.relationship('Post', back_populates='category', lazy=True)

    @staticmethod
    def make_slug(name: str) -> str:
        return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

    def __repr__(self) -> str:
        return f'<Category {self.name}>'
