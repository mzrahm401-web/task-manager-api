# Task Manager API

A professional RESTful API for team task management, built with Django REST Framework.

## 🚀 Features

- **Authentication**: JWT-based authentication.
- **Team Management**: Create teams and invite members.
- **Task Management**: Full CRUD operations for tasks.
- **Comments**: Add comments to tasks.
- **Permissions**: Only team creators can modify or delete their teams.
- **API Documentation**: Auto-generated Swagger UI.
- **Testing**: Comprehensive unit tests with pytest.
- **Dockerized**: Fully containerized with Docker.
- **PostgreSQL**: Production-grade database.

## 🛠️ Tech Stack

- **Backend**: Python 3.12, Django 6.1, Django REST Framework
- **Database**: PostgreSQL 16
- **Authentication**: Simple JWT
- **Documentation**: drf-spectacular (Swagger)
- **Testing**: pytest, pytest-django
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

## 🧪 Running Tests

To run the test suite:
```bash
docker-compose exec web pytest
```

## 📸 Screenshots

(Here you can add screenshots of your Swagger UI and Admin Panel)

## 🤝 Contributing

This project is for portfolio purposes. Feel free to fork and use it as a reference.

## 📄 License

This project is open-source and available under the MIT License.
