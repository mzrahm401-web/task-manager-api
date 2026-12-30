# Task Manager API

A professional RESTful API for team task management, built with Django REST Framework. This project demonstrates best practices for building scalable, secure, and testable backend applications.

## 🚀 Features

- **Authentication**: JWT-based authentication with access and refresh tokens.
- **Team Management**: Create teams, invite members, and manage team roles.
- **Task Management**: Full CRUD operations for tasks with status, priority, and       deadline tracking.
- **Comments**: Add comments to tasks for team collaboration.
- **Permissions**: Only team creators can modify or delete their teams.
- **API Documentation**: Auto-generated Swagger UI for easy testing.
- **Caching**: Redis caching for improved performance.
- **Background Tasks**: Celery for asynchronous tasks (e.g., email reminders).
- **Testing**: Comprehensive unit tests with pytest.
- **Dockerized**: Fully containerized with Docker and Docker Compose.
- **PostgreSQL**: Production-grade database for reliable data storage.
- **Healthchecks**: All services have healthchecks for reliability.
- **Custom Networks**: Separate backend and frontend networks.
- **Non-root User**: Containers run as a non-root user for security.
- **Throttling**: Built-in rate limiting (`AnonRateThrottle` and `UserRateThrottle`).
- **Database Indexing**: Optimized queries with database indexes.   


## 🛠️ Tech Stack

- **Backend**: Python 3.12, Django 6.1, Django REST Framework
- **Database**: PostgreSQL 16
- **Cache & Message Broker**: Redis 7
- **Background Tasks**: Celery
- **Authentication**: Simple JWT
- **Documentation**: drf-spectacular (Swagger)
- **Testing**: pytest, pytest-django
- **DevOps**: Docker, Docker Compose

## 🐳 Docker

The project uses Docker and Docker Compose with the following features:
- **Multi-stage Build**: Optimized image size.
- **Healthchecks**: `db`, `redis`, `web`, and `celery` are monitored.
- **Custom Networks**: `backend` and `frontend` networks for isolation.
- **Volumes**: `postgres_data` and `redis_data` for persistent data.
- **Non-root User**: Runs as `appuser` for security.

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

## 🧪 Running Tests

To run the test suite:
```bash
docker-compose exec web pytest
```

## 🔒 Security

- **JWT Authentication**: Secure token-based authentication.
- **Permissions**: Custom permissions for team creators.
- **Throttling**: Rate limiting to prevent API abuse.
- **Non-root User**: Containers run as a non-root user.
- **CSRF Protection**: Django's built-in CSRF protection.


## 📸 Screenshots



## 🤝 Contributing

This project is for portfolio purposes. Feel free to fork and use it as a reference.

## 📄 License

This project is open-source and available under the MIT License.
