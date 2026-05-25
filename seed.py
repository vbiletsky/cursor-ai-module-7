"""
Seed script — populates the database with sample data.
Run: python seed.py
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.category import Category
from app.models.post import Post
from app.models.comment import Comment

app = create_app()

CATEGORIES = [
    ('Technology',  'Everything about software, hardware, and the web'),
    ('Design',      'UI/UX, visual design, and creative tools'),
    ('Productivity','Tips and tools to get more done'),
    ('Career',      'Advice on growing as a developer'),
    ('Tutorial',    'Step-by-step guides and how-tos'),
]

USERS = [
    ('alice',   'alice@example.com',   'password123'),
    ('bob',     'bob@example.com',     'password123'),
    ('charlie', 'charlie@example.com', 'password123'),
]

POSTS = [
    {
        'title':   'Getting Started with Flask and SQLAlchemy',
        'content': (
            'Flask is a lightweight WSGI web application framework in Python. '
            'Combined with SQLAlchemy, the Python SQL toolkit, you can build '
            'powerful database-backed APIs quickly.\n\n'
            '## Installation\n\n```bash\npip install Flask Flask-SQLAlchemy\n```\n\n'
            '## Setting up your first model\n\nDefine a model class that maps to a database table...'
        ),
        'category': 'Tutorial',
        'author':   'alice',
    },
    {
        'title':   'JWT Authentication Best Practices',
        'content': (
            'JSON Web Tokens (JWT) are an open standard for securely transmitting '
            'information between parties as a JSON object.\n\n'
            '## Key takeaways\n\n'
            '- Always use HTTPS in production\n'
            '- Keep access tokens short-lived (1 hour)\n'
            '- Store refresh tokens securely\n'
            '- Never store sensitive data in the token payload'
        ),
        'category': 'Technology',
        'author':   'bob',
    },
    {
        'title':   'Designing a RESTful API — Principles and Patterns',
        'content': (
            'REST (Representational State Transfer) is an architectural style for '
            'building scalable web services. Here are the core principles every '
            'API developer should know.\n\n'
            '1. **Statelessness** — each request contains all necessary information\n'
            '2. **Uniform interface** — consistent URL patterns and HTTP verbs\n'
            '3. **Resource-based URLs** — nouns, not verbs\n'
            '4. **Proper HTTP status codes** — 200, 201, 400, 401, 403, 404, 422...'
        ),
        'category': 'Design',
        'author':   'charlie',
    },
    {
        'title':   'How I Doubled My Productivity with These 5 Habits',
        'content': (
            'After years of trial and error, I found five habits that dramatically '
            'improved my daily output as a software developer.\n\n'
            '1. Time-blocking — schedule deep work in 90-minute blocks\n'
            '2. Inbox zero — process email twice a day, not constantly\n'
            '3. Daily standup with yourself — 10 minutes every morning\n'
            '4. Weekly review — assess what worked and what didn\'t\n'
            '5. Single-tasking — close all tabs except what you\'re working on'
        ),
        'category': 'Productivity',
        'author':   'alice',
    },
    {
        'title':   'From Junior to Senior: Lessons Learned',
        'content': (
            'The jump from junior to senior developer is not just about writing '
            'better code — it\'s about thinking differently about problems, '
            'communication, and ownership.\n\n'
            'Senior engineers:\n'
            '- Ask "why" before "how"\n'
            '- Write code for the next developer, not just the compiler\n'
            '- Own problems end-to-end\n'
            '- Know when NOT to write code'
        ),
        'category': 'Career',
        'author':   'bob',
    },
]

COMMENTS = [
    {'post_title': 'Getting Started with Flask and SQLAlchemy', 'author': 'bob',     'content': 'Great intro! I\'d also recommend Flask-Migrate for database migrations.'},
    {'post_title': 'Getting Started with Flask and SQLAlchemy', 'author': 'charlie', 'content': 'Does this work with PostgreSQL as well as SQLite?'},
    {'post_title': 'JWT Authentication Best Practices',         'author': 'alice',   'content': 'Excellent points. One addition — use short-lived access tokens and rotate refresh tokens on use.'},
    {'post_title': 'Designing a RESTful API — Principles and Patterns', 'author': 'alice', 'content': 'Versioning should also be on this list! /api/v1/... saves a lot of headaches.'},
    {'post_title': 'How I Doubled My Productivity with These 5 Habits', 'author': 'charlie', 'content': 'Time-blocking changed my life. Combined with Pomodoro it\'s incredibly effective.'},
]


def seed():
    with app.app_context():
        print('Dropping existing tables...')
        db.drop_all()
        db.create_all()

        print('Seeding categories...')
        cats = {}
        for name, desc in CATEGORIES:
            slug = Category.make_slug(name)
            c = Category(name=name, slug=slug, description=desc)
            db.session.add(c)
            cats[name] = c
        db.session.flush()

        print('Seeding users...')
        users = {}
        for username, email, password in USERS:
            u = User(username=username, email=email)
            u.set_password(password)
            db.session.add(u)
            users[username] = u
        db.session.flush()

        print('Seeding posts...')
        posts_map = {}
        for p in POSTS:
            slug = Post.make_slug(p['title'])
            post = Post(
                title=p['title'],
                content=p['content'],
                excerpt=p['content'][:250].rsplit(' ', 1)[0] + '…',
                slug=slug,
                author_id=users[p['author']].id,
                category_id=cats[p['category']].id,
            )
            db.session.add(post)
            posts_map[p['title']] = post
        db.session.flush()

        print('Seeding comments...')
        for c in COMMENTS:
            comment = Comment(
                content=c['content'],
                author_id=users[c['author']].id,
                post_id=posts_map[c['post_title']].id,
            )
            db.session.add(comment)

        db.session.commit()
        print('\nDone! Seeded:')
        print(f'  {len(CATEGORIES)} categories')
        print(f'  {len(USERS)} users  (password: password123)')
        print(f'  {len(POSTS)} posts')
        print(f'  {len(COMMENTS)} comments')
        print('\nSwagger UI → http://localhost:5000/api/docs/')


if __name__ == '__main__':
    seed()
