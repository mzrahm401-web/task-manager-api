# Task Manager API

[![Test](https://github.com/mzrahm401-web/task-manager-api/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/mzrahm401-web/task-manager-api/actions/workflows/test.yml)

A professional RESTful API for team task management, built with Django REST Framework. This project demonstrates best practices for building scalable, secure, and testable backend applications.

## 🚀 Features

- **Authentication**: JWT-based authentication with access and refresh tokens.
- **Team Management**: Create teams, invite members, and manage team roles.
- **Task Management**: Full CRUD operations for tasks with status, priority, and deadline tracking.
- **Comments**: Add comments to tasks for team collaboration.
- **Permissions**: Only team creators can modify or delete their teams.
- **API Documentation**: Auto-generated Swagger UI for easy testing.
- **Caching**: Redis caching for improved performance.
- **Background Tasks**: Celery for asynchronous tasks (e.g., email reminders).
- **Rate Limiting**: Throttling to prevent API abuse.
- **Database Indexing**: Optimized queries with database indexes.
- **Healthchecks**: All services have healthchecks for reliability.
- **Custom Networks**: Separate backend and frontend networks.
- **Non-root User**: Containers run as a non-root user for security.
- **Testing**: 25 automated tests with 90% coverage.

## 🛠️ Tech Stack

- **Backend**: Python 3.12, Django 6.1, Django REST Framework
- **Database**: PostgreSQL 16
- **Cache & Message Broker**: Redis 7
- **Background Tasks**: Celery
- **Authentication**: Simple JWT
- **Documentation**: drf-spectacular (Swagger)
- **Testing**: pytest, pytest-django, pytest-cov
- **DevOps**: Docker, Docker Compose

## 📦 Installation & Setup

### Prerequisites
- Docker and Docker Compose installed.

### Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mzrahm401-web/task-manager-api.git
   cd task-manager-api
   ```

2. **Build and run the containers:**
   ```bash
   docker-compose up --build
   ```

3. **Apply migrations:**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

4. **Create a superuser (optional):**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

5. **Access the application:**
   - API: http://127.0.0.1:8000/
   - Swagger UI: http://127.0.0.1:8000/api/schema/swagger/
   - Admin Panel: http://127.0.0.1:8000/admin/

## 🧪 Testing

The project includes **25 automated tests** with **90% code coverage**.

### Running Tests

```bash
docker-compose exec web pytest
```

### Coverage Report

```bash
docker-compose exec web pytest --cov=. --cov-omit="*/migrations/*,*/tests/*"
```

### Test Structure

- **`tasks/test_tasks.py`**: Tests for task CRUD, filtering, pagination, permissions, and Celery tasks.
- **`teams/test_team.py`**: Tests for team CRUD, permissions, and member management.
- **`users/test_users.py`**: Tests for user registration and authentication.

### Test Technologies

- **pytest**: Test framework.
- **pytest-django**: Django integration.
- **pytest-cov**: Coverage reporting.
- **APIClient**: DRF test client.
- **unittest.mock**: Mocking external services (e.g., email).

## 🐳 Docker

The project uses Docker and Docker Compose with the following features:
- **Multi-stage Build**: Optimized image size.
- **Healthchecks**: `db`, `redis`, `web`, and `celery` are monitored.
- **Custom Networks**: `backend` and `frontend` networks for isolation.
- **Volumes**: `postgres_data` and `redis_data` for persistent data.
- **Non-root User**: Runs as `appuser` for security.

## 📸 Screenshots



## 🤝 Contributing

This project is for portfolio purposes. Feel free to fork and use it as a reference.

## 📄 License

This project is open-source and available under the MIT License.
