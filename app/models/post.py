import re
from datetime import datetime
from ..extensions import db


class Post(db.Model):
    __tablename__ = 'posts'

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    content     = db.Column(db.Text, nullable=False)
    excerpt     = db.Column(db.String(500), nullable=True)
    slug        = db.Column(db.String(220), unique=True, nullable=False, index=True)
    author_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True, index=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    author   = db.relationship('User',     back_populates='posts')
    category = db.relationship('Category', back_populates='posts')
    comments = db.relationship('Comment',  back_populates='post', lazy=True, cascade='all, delete-orphan')

    @staticmethod
    def make_slug(title: str) -> str:
        return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')

    @staticmethod
    def unique_slug(title: str) -> str:
        """Generate a slug that is guaranteed unique in the DB."""
        from . import Post as _Post  # local import to avoid circular at module load
        base = Post.make_slug(title)
        slug = base
        counter = 1
        while _Post.query.filter_by(slug=slug).first():
            slug = f'{base}-{counter}'
            counter += 1
        return slug

    def __repr__(self) -> str:
        return f'<Post {self.slug}>'
