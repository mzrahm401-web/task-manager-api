import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from teams.models import Team
from .models import Task, Comment

@pytest.mark.django_db
class TestTaskAPI:
    def setup_method(self):
        self.client = APIClient()
        
        # ۱. ساخت کاربر و گرفتن توکن
        self.user = User.objects.create_user(username='taskuser', password='TaskPass123')
        login_url = reverse('token_obtain_pair')
        response = self.client.post(login_url, {"username": "taskuser", "password": "TaskPass123"}, format='json')
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        # ۲. ساخت یک تیم و اضافه کردن کاربر به آن
        self.team = Team.objects.create(name="Task Team", created_by=self.user)
        self.team.members.add(self.user)

    def test_create_task(self):
        """تست ساخت تسک جدید در تیمی که کاربر عضو آن است."""
        url = reverse('task-list')
        data = {
            "title": "Test Task",
            "description": "This is a test task",
            "team": self.team.id,
            "priority": "high",
            "status": "todo"
        }
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Task.objects.count() == 1
        task = Task.objects.get()
        # بررسی اینکه created_by به طور خودکار کاربر فعلی است
        assert task.created_by == self.user

    def test_create_task_in_other_team(self):
        """تست اینکه کاربر نمی‌تواند در تیمی که عضو آن نیست تسک بسازد."""
        # ساخت یک تیم دیگر با یک کاربر دیگر
        other_user = User.objects.create_user(username='otheruser', password='OtherPass123')
        other_team = Team.objects.create(name="Other Team", created_by=other_user)
        other_team.members.add(other_user)
        
        url = reverse('task-list')
        data = {
            "title": "Unauthorized Task",
            "team": other_team.id
        }
        response = self.client.post(url, data, format='json')
        
        # کاربر فعلی عضو تیم دیگر نیست، پس نباید بتواند تسک بسازد
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert Task.objects.count() == 0

    def test_list_tasks_requires_auth(self):
        """تست اینکه لیست تسک‌ها بدون لاگین قابل مشاهده نیست."""
        anonymous_client = APIClient()
        url = reverse('task-list')
        response = anonymous_client.get(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_only_sees_own_tasks(self):
        """تست اینکه کاربر فقط تسک‌های تیم‌های خودش را می‌بیند."""
        # تسک اول در تیم خودش
        Task.objects.create(title="My Task", team=self.team, created_by=self.user)
        
        # تسک دوم در تیم دیگر
        other_user = User.objects.create_user(username='other', password='OtherPass123')
        other_team = Team.objects.create(name="Other Team", created_by=other_user)
        other_team.members.add(other_user)
        Task.objects.create(title="Other Task", team=other_team, created_by=other_user)
        
        url = reverse('task-list')
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['title'] == "My Task"