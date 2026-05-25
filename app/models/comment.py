from datetime import datetime
from ..extensions import db


class Comment(db.Model):
    __tablename__ = 'comments'

    id         = db.Column(db.Integer, primary_key=True)
    content    = db.Column(db.Text, nullable=False)
    author_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    post_id    = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    author = db.relationship('User', back_populates='comments')
    post   = db.relationship('Post', back_populates='comments')

    def __repr__(self) -> str:
        return f'<Comment {self.id} on Post {self.post_id}>'
