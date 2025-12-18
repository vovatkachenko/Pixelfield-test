# Library Management System

REST API for library management built with Django and Django REST Framework.

## Features

- JWT Authentication
- User roles (User, Admin)
- Book management with filtering and pagination
- Loan system for borrowing/returning books
- Swagger/ReDoc API documentation
- Docker support
- Heroku deployment ready

## Tech Stack

- Python 3.11
- Django 4.2
- Django REST Framework
- PostgreSQL
- Docker

## Quick Start

### Using Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### Local Development

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set environment variables:
```bash
cp .env.example .env
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Run server:
```bash
python manage.py runserver
```

## API Documentation

- Swagger UI: `http://localhost:8000/swagger/`
- ReDoc: `http://localhost:8000/redoc/`

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/token/` | Obtain JWT token |
| POST | `/api/v1/auth/token/refresh/` | Refresh JWT token |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/users/` | Register new user |
| GET | `/api/v1/users/me/` | Get current user |
| PATCH | `/api/v1/users/me/` | Update current user |
| POST | `/api/v1/users/change_password/` | Change password |
| GET | `/api/v1/users/` | List users (admin) |

### Books
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/books/` | List books |
| GET | `/api/v1/books/{id}/` | Get book details |
| POST | `/api/v1/books/` | Create book (admin) |
| PUT | `/api/v1/books/{id}/` | Update book (admin) |
| DELETE | `/api/v1/books/{id}/` | Delete book (admin) |

### Loans
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/loans/` | List loans |
| POST | `/api/v1/loans/borrow/` | Borrow a book |
| POST | `/api/v1/loans/return/` | Return a book |
| GET | `/api/v1/loans/my_loans/` | Get user's loans |
| GET | `/api/v1/loans/active/` | Get active loans |
| GET | `/api/v1/loans/overdue/` | Get overdue loans (admin) |

## Filtering & Search

Books can be filtered by:
- `title` - partial match
- `author` - partial match
- `genre` - exact match
- `isbn` - exact match
- `is_available` - boolean
- `min_pages`, `max_pages` - page count range
- `published_after`, `published_before` - date range

Search: `?search=query` searches in title, author, ISBN, description

Ordering: `?ordering=title,-created_at`

## Testing

```bash
pytest
```

With coverage:
```bash
pytest --cov=apps --cov-report=html
```

## Deployment

### Heroku

1. Create Heroku app:
```bash
heroku create your-app-name
```

2. Add PostgreSQL:
```bash
heroku addons:create heroku-postgresql:mini
```

3. Set environment variables:
```bash
heroku config:set SECRET_KEY=your-secret-key
heroku config:set DEBUG=False
heroku config:set ALLOWED_HOSTS=your-app-name.herokuapp.com
```

4. Deploy:
```bash
git push heroku main
```

5. Run migrations:
```bash
heroku run python manage.py migrate
```

6. Create superuser:
```bash
heroku run python manage.py createsuperuser
```

## Security

- JWT token authentication
- Password validation
- XSS protection headers
- CSRF protection
- SQL injection prevention via ORM
- HTTPS enforcement in production
- HSTS enabled in production
