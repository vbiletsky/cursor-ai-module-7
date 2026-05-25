# Module 7 — Exercise 1: Blog Platform REST API

A production-quality REST API for a blogging platform built with **Flask**, **SQLAlchemy**, **Marshmallow**, **JWT**, and **Swagger UI**.

## Features

- **JWT Authentication** — register, login, refresh tokens, protected routes
- **Post CRUD** — create, read, update, delete blog posts (author-only mutations)
- **Comment System** — create, list, and delete comments per post
- **Category Management** — organize posts by category
- **Full-text Search** — search posts by title, content, and excerpt
- **Pagination** — 20 posts per page (configurable)
- **Swagger UI** — interactive API docs at `/api/docs/`
- **Input Validation** — Marshmallow schemas with helpful error messages
- **Error Handling** — consistent JSON error responses

## Stack

| Layer       | Library                  |
|-------------|--------------------------|
| Web         | Flask 3.0                |
| ORM         | Flask-SQLAlchemy 3.1     |
| Auth        | Flask-JWT-Extended 4.6   |
| Serialization | flask-marshmallow 1.2  |
| API Docs    | Flasgger (Swagger UI 3)  |
| Database    | SQLite (dev) / PostgreSQL (prod) |

## Quick Start

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment config
cp .env.example .env

# 4. Seed the database with sample data
python seed.py

# 5. Start the development server
python run.py
```

The API will be available at **http://localhost:5000**  
Swagger UI: **http://localhost:5000/api/docs/**

## API Endpoints

### Auth
| Method | Endpoint             | Auth | Description              |
|--------|----------------------|------|--------------------------|
| POST   | /api/auth/register   | —    | Register a new user      |
| POST   | /api/auth/login      | —    | Login, receive JWT tokens|
| POST   | /api/auth/refresh    | JWT  | Refresh access token     |
| GET    | /api/auth/me         | JWT  | Get current user profile |

### Posts
| Method | Endpoint            | Auth     | Description           |
|--------|---------------------|----------|-----------------------|
| GET    | /api/posts/         | —        | List posts (paginated)|
| POST   | /api/posts/         | Required | Create a post         |
| GET    | /api/posts/\<id\>   | —        | Get a single post     |
| PUT    | /api/posts/\<id\>   | Author   | Update a post         |
| DELETE | /api/posts/\<id\>   | Author   | Delete a post         |

### Comments
| Method | Endpoint                            | Auth     | Description        |
|--------|-------------------------------------|----------|--------------------|
| GET    | /api/posts/\<id\>/comments          | —        | List comments      |
| POST   | /api/posts/\<id\>/comments          | Required | Add a comment      |
| DELETE | /api/posts/\<id\>/comments/\<cid\>  | Author   | Delete a comment   |

### Categories
| Method | Endpoint                   | Auth     | Description          |
|--------|----------------------------|----------|----------------------|
| GET    | /api/categories/           | —        | List all categories  |
| POST   | /api/categories/           | Required | Create a category    |
| GET    | /api/categories/\<id\>     | —        | Get single category  |
| DELETE | /api/categories/\<id\>     | Required | Delete a category    |

### Search & Health
| Method | Endpoint           | Description                          |
|--------|--------------------|--------------------------------------|
| GET    | /api/search/?q=... | Search posts by keyword              |
| GET    | /api/health        | Health check                         |

## Using the API

### 1. Register
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"secret123"}'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"secret123"}'
```
Copy the `access_token` from the response.

### 3. Create a post
```bash
curl -X POST http://localhost:5000/api/posts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"title":"My First Post","content":"Hello world, this is my first blog post!"}'
```

### 4. Search
```bash
curl "http://localhost:5000/api/search/?q=flask&page=1"
```

## Project Structure

```
Cursor AI - Module 7/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── config.py            # Configuration
│   ├── extensions.py        # db, jwt, ma, swagger instances
│   ├── errors.py            # Global error handlers
│   ├── models/
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── comment.py
│   │   └── category.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── comment.py
│   │   └── category.py
│   └── routes/
│       ├── auth.py
│       ├── posts.py
│       ├── comments.py
│       ├── categories.py
│       └── search.py
├── seed.py                  # Database seeder
├── run.py                   # Entry point
├── requirements.txt
└── .env.example
```

## Environment Variables

| Variable      | Default                           | Description              |
|---------------|-----------------------------------|--------------------------|
| SECRET_KEY    | dev-secret-change-in-production   | Flask secret key         |
| JWT_SECRET_KEY| jwt-secret-change-in-production   | JWT signing key          |
| DATABASE_URL  | sqlite:///blog.db                 | SQLAlchemy DB URI        |
| FLASK_ENV     | development                       | Environment mode         |
| PORT          | 5000                              | Server port              |
